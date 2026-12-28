#pragma once
// Small, nonblocking IPv4 loopback transport. One thread owns all sockets.
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <psapi.h>
#else
#include <arpa/inet.h>
#include <cerrno>
#include <fstream>
#include <fcntl.h>
#include <netinet/tcp.h>
#include <sys/epoll.h>
#include <sys/resource.h>
#include <sys/socket.h>
#include <unistd.h>
#endif

namespace net {
#ifdef _WIN32
using Socket = SOCKET;
constexpr auto invalid = INVALID_SOCKET;
inline int error() { return WSAGetLastError(); }
inline bool temporary(int e) { return e==WSAEWOULDBLOCK || e==WSAEINTR; }
inline void close_one(Socket s) { closesocket(s); }
inline void nonblock(Socket s) {
    u_long on = 1;
    if (ioctlsocket(s,FIONBIO,&on) != 0) throw std::runtime_error("ioctlsocket");
}
struct Runtime {
    Runtime() {
        WSADATA data{};
        if (WSAStartup(MAKEWORD(2,2), &data)!=0) throw std::runtime_error("WSAStartup");
    }
    ~Runtime() { WSACleanup(); }
};
inline int output(Socket fd,const char* p,int n) { return ::send(fd,p,n,0); }
inline std::uint64_t cpu_us(){
    FILETIME since{},end{},kernel{},user{};
    if(!GetProcessTimes(GetCurrentProcess(),&since,&end,&kernel,&user)) return 0;
    auto ticks=[](FILETIME value){
        return (std::uint64_t(value.dwHighDateTime)<<32)|value.dwLowDateTime;
    };
    return (ticks(kernel)+ticks(user))/10;
}
inline std::size_t high_memory_kib() {
    PROCESS_MEMORY_COUNTERS m{};
    return GetProcessMemoryInfo(GetCurrentProcess(), &m, sizeof(m))
           ? m.PeakWorkingSetSize / 1024 : 0;
}
#else
using Socket = int;
constexpr auto invalid = -1;
inline int error() { return errno; }
inline bool temporary(int e) { return e==EWOULDBLOCK || e==EAGAIN || e==EINTR; }
inline void close_one(Socket s) { ::close(s); }
inline void nonblock(Socket s) {
    const int flags = fcntl(s,F_GETFL,0);
    if (flags<0 || fcntl(s,F_SETFL,flags|O_NONBLOCK)<0) throw std::runtime_error("fcntl");
}
struct Runtime {};
inline int output(Socket fd,const char* p,int n) {
    return static_cast<int>(::send(fd,p,n,MSG_NOSIGNAL));
}
inline std::uint64_t cpu_us(){
    rusage usage{};
    if(getrusage(RUSAGE_SELF,&usage)!=0) return 0;
    auto us=[](const timeval& t){return std::uint64_t(t.tv_sec)*1000000+t.tv_usec;};
    return us(usage.ru_utime)+us(usage.ru_stime);
}
inline std::size_t high_memory_kib() {
    // Query the current executable's address space, not the peak before exec.
    std::ifstream status("/proc/self/status");
    std::string key;
    while(status>>key) {
        if(key=="VmHWM:"){
            std::size_t peak=0;
            status>>peak;
            return peak;
        }
        std::getline(status,key);
    }
    return 0;  // measurement unavailable
}
#endif

struct Owned {
    Socket fd;
    explicit Owned(Socket s) : fd(s) {
        if (fd==invalid) throw std::runtime_error("socket creation failed");
    }
    Owned(const Owned&) = delete;
    Owned& operator=(const Owned&) = delete;
    Owned(Owned&& o) noexcept : fd(o.fd) { o.fd=invalid; }
    ~Owned() { if (fd!=invalid) close_one(fd); }
};

inline void option(Socket s,int level,int key,int val) {
    if (setsockopt(s, level, key, reinterpret_cast<const char*>(&val),sizeof(val))!=0)
        throw std::runtime_error("setsockopt");
}
inline int send_buffer(Socket s) {
    int bytes=0;
#ifdef _WIN32
    int len=sizeof(bytes);
#else
    socklen_t len=sizeof(bytes);
#endif
    if (getsockopt(s,SOL_SOCKET,SO_SNDBUF,reinterpret_cast<char*>(&bytes),&len)!=0)
        throw std::runtime_error("getsockopt");
    return bytes;
}

inline Owned listen_local(unsigned short& port) {
    Owned server(::socket(AF_INET,SOCK_STREAM,IPPROTO_TCP));
    nonblock(server.fd);
    sockaddr_in address{};
    address.sin_family=AF_INET;
    address.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
    address.sin_port=htons(0);
    if (::bind(server.fd,reinterpret_cast<sockaddr*>(&address),sizeof(address))!=0 ||
        ::listen(server.fd,32)!=0) throw std::runtime_error("loopback listen");
#ifdef _WIN32
    int len=sizeof(address);
#else
    socklen_t len=sizeof(address);
#endif
    if (getsockname(server.fd,reinterpret_cast<sockaddr*>(&address),&len)!=0)
        throw std::runtime_error("getsockname");
    port=ntohs(address.sin_port);
    return server;
}

struct Event {
    std::uint64_t id;
    bool input,output,error;
};
#ifdef _WIN32
// The Windows exercise uses select. It never assumes a SOCKET is a small integer.
class Poller {
    struct Entry { Socket fd; bool writes; };
    std::unordered_map<std::uint64_t,Entry> entries_;
public:
    void set(std::uint64_t id, Socket fd, bool out, bool add) {
        if (add && entries_.size()>=FD_SETSIZE) throw std::runtime_error("select limit");
        entries_[id]={fd,out};
    }
    void remove(std::uint64_t id,Socket) { entries_.erase(id); }
    std::vector<Event> wait() {
        fd_set reads,writes,errors;
        FD_ZERO(&reads); FD_ZERO(&writes); FD_ZERO(&errors);
        for (auto& entry : entries_) {
            const auto fd=entry.second.fd;
            FD_SET(fd,&reads); FD_SET(fd,&errors);
            if (entry.second.writes) FD_SET(fd,&writes);
        }
        timeval delay{0,50000};
        if (::select(0,&reads,&writes,&errors,&delay)<0){
            if (temporary(error())) return {};
            throw std::runtime_error("select");
        }
        std::vector<Event> ready;
        for (auto& entry : entries_){
            auto fd=entry.second.fd;
            bool rd=FD_ISSET(fd,&reads),wr=FD_ISSET(fd,&writes),err=FD_ISSET(fd,&errors);
            if (rd||wr||err) ready.push_back({entry.first,rd,wr,err});
        }
        return ready;
    }
};
#else
class Poller {
    Owned ep_{epoll_create1(EPOLL_CLOEXEC)};
public:
    // Level triggered: a descriptor still ready can be handled again on the next tick.
    void set(std::uint64_t id,Socket fd,bool out,bool add) {
        epoll_event event{};
        event.events=EPOLLIN | EPOLLRDHUP;
        if(out) event.events|=EPOLLOUT;
        event.data.u64=id;
        if(epoll_ctl(ep_.fd,add?EPOLL_CTL_ADD:EPOLL_CTL_MOD,fd,&event)!=0)
            throw std::runtime_error("epoll_ctl");
    }
    void remove(std::uint64_t,Socket fd) {
        if(epoll_ctl(ep_.fd,EPOLL_CTL_DEL,fd,nullptr)!=0)
            throw std::runtime_error("epoll remove");
    }
    std::vector<Event> wait() {
        epoll_event events[64];
        int n=epoll_wait(ep_.fd,events,64,50);
        if(n<0 && errno==EINTR) return {};
        if(n<0) throw std::runtime_error("epoll_wait");
        std::vector<Event> ready;
        for(int i=0;i<n;i++){
            const auto mask=events[i].events;
            ready.push_back({events[i].data.u64, (mask&(EPOLLIN|EPOLLHUP|EPOLLRDHUP))!=0,
                             (mask&EPOLLOUT)!=0,(mask&EPOLLERR)!=0});
        }
        return ready;
    }
};
#endif
} // namespace net
