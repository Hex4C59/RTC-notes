#include "platform.hpp"
#include "turn.hpp"
#ifdef PRACTICE
#include "student.hpp"
#else
#include "reference.hpp"
#endif
#include <array>
#include <chrono>
#include <iostream>
#include <map>
using namespace lesson;

namespace {
using Clock=std::chrono::steady_clock;
using Id=std::uint64_t;
struct Settings {
    Policy mode=Policy::cut;
    std::size_t cap=196608;
    int piece=65540,read=32768,snd=8192;
    int turn=65536,trace_turn=0;
    int lifetime_ms=20000,drain_ms=6000;
};
int number(const std::string& s,int low,int high){
    std::size_t end=0;
    int n=std::stoi(s,&end);
    if(end!=s.size()||n<low||n>high) throw std::runtime_error("number outside exercise limits");
    return n;
}
Settings parse(int argc,char** argv) {
    Settings s;
    for(int i=1;i<argc;i+=2){
        if(i+1>=argc) throw std::runtime_error("missing option value");
        std::string key=argv[i],v=argv[i+1];
        if(key=="--policy"){
            if(v=="hold")s.mode=Policy::hold;
            else if(v=="cut")s.mode=Policy::cut;
            else if(v=="latest")s.mode=Policy::latest;
            else throw std::runtime_error("policy: hold, cut or latest");
        }
        else if(key=="--cap")s.cap=number(v,8,static_cast<int>(safety));
        else if(key=="--turn")s.turn=number(v,1,65536);
        else if(key=="--trace-turn")s.trace_turn=number(v,0,1);
        else if(key=="--piece")s.piece=number(v,1,65540);
        else if(key=="--read")s.read=number(v,1,32768);
        else if(key=="--snd")s.snd=number(v,512,1048576);
        else if(key=="--drain")s.drain_ms=number(v,50,12000);
        else if(key=="--lifetime")s.lifetime_ms=number(v,500,60000);
        else throw std::runtime_error("unknown option "+key);
    }
    return s;
}
struct Peer {
    net::Owned socket;
    char role='?';
    bool writes=false;
    Outbox out;
    std::size_t peak=0,backlog=0,complete=0,forced=0,shorts=0,blocked=0,sent_bytes=0;
    int send_buffer=0;
    explicit Peer(net::Owned s) : socket(std::move(s)){}
};

class Server {
    const Settings config_;
    unsigned short port_=0;
    net::Owned listener_;
    net::Poller wait_;
    std::map<Id,Peer> peers_;
    Decoder decoder_;
    Id last_=0,publisher_=0,event_=0;
    std::size_t frames_=0,closed_=0,reads_=0;
    bool done_=false;
    std::string result_="idle";
    Clock::time_point deadline_,drain_{};
    static constexpr std::size_t max_peers=32;

    void interest(Id id,Peer& peer,bool out){
        if(peer.writes!=out){
            wait_.set(id,peer.socket.fd,out,false);
            peer.writes=out;
        }
    }
    void accept_new() {
        // Limit work per turn even when connections keep arriving.
        for(int count=0;count<8;count++){
            auto fd=::accept(listener_.fd,nullptr,nullptr);
            if(fd==net::invalid){
                if(net::temporary(net::error())) return;
                throw std::runtime_error("accept");
            }
            net::Owned incoming(fd);
            if(done_ || peers_.size()>=max_peers) continue;
            net::nonblock(fd);
            net::option(fd,IPPROTO_TCP,TCP_NODELAY,1);
            net::option(fd,SOL_SOCKET,SO_SNDBUF,config_.snd);
            ++last_;
            peers_.try_emplace(last_,std::move(incoming));
            wait_.set(last_,fd,false,true);
        }
    }
    void remove(Id id,const char* why){
        auto it=peers_.find(id);
        if(it==peers_.end()) return;
        Peer& p=it->second;
        wait_.remove(id,p.socket.fd);
        std::cout<<"{\"peer\":"<<id<<",\"role\":\""<<p.role<<"\",\"reason\":\""<<why
                 <<"\",\"peak\":"<<p.peak<<",\"backlog_peak\":"<<p.backlog
                 <<",\"sent_bytes\":"<<p.sent_bytes<<",\"complete\":"<<p.complete
                 <<",\"remaining\":"<<p.out.waiting()<<",\"skipped\":"<<p.out.skipped()
                 <<",\"forced\":"<<p.forced<<",\"short\":"<<p.shorts
                 <<",\"blocked\":"<<p.blocked<<",\"sndbuf\":"<<p.send_buffer<<"}\n"<<std::flush;
        peers_.erase(it);
        ++closed_;
        if(id==publisher_){
            publisher_=0;
            done_=true;
            drain_=Clock::now()+std::chrono::milliseconds(config_.drain_ms);
            result_=why;
        }
    }
    void distribute(const Frame& frame) {
        ++frames_;
        std::vector<Id> full;
        for(auto& entry:peers_){
            auto& p=entry.second;
            if(p.role!='N' && p.role!='S') continue;
            if(!p.out.push(frame,config_.mode,config_.cap)){
                full.push_back(entry.first);
                continue;
            }
            p.peak=std::max(p.peak,p.out.held());
            p.backlog=std::max(p.backlog,p.out.waiting());
            interest(entry.first,p,true);
        }
        for(auto id:full) remove(id,"limit");
    }
    void receive(Id id,Peer& p){
        // The first octet chooses one role. Read no user data into the handshake.
        std::array<char,32768> buf;
        auto fd=p.socket.fd;
        const int size=p.role=='?'?1:config_.read;
        int n=static_cast<int>(::recv(fd,buf.data(),size,0));
        if(n<0) {
            if(!net::temporary(net::error())) remove(id,"read_error");
            return;
        }
        if(n==0){
            if(p.role=='P') remove(id,decoder_.partial()?"truncated":"eof");
            else remove(id,"peer_end");
            return;
        }
        if(p.role=='?'){
            char role=buf[0];
            if((role!='P' && role!='N' && role!='S') ||
               (role=='P' && publisher_) || done_){
                remove(id,"bad_role");
                return;
            }
            // This tiny private handshake fails closed if the single-byte reply cannot be written.
            if(net::output(fd,"+",1)!=1){remove(id,"handshake_error");return;}
            p.role=role;
            p.send_buffer=net::send_buffer(fd);
            if(role=='P') publisher_=id;
            return;
        }
        if(p.role!='P'){remove(id,"unexpected_input");return;}
        ++reads_;
        Frames frames;
        const bool ok=decoder_.feed(std::string_view(buf.data(),static_cast<std::size_t>(n)),frames);
        for(const auto& frame:frames) distribute(frame);
        if(!ok) remove(id,"invalid_length");
    }
    void send_some(Id id,Peer& p){
        Turn budget(config_.turn);
        ++event_;
        // Per-turn byte and syscall budgets protect other sockets.
        while(budget){
            auto view=p.out.next();
            if(view.empty()){interest(id,p,false);return;}
            const int available=static_cast<int>(view.size());
            const int ask=budget.request(available,config_.piece);
            if(ask<available) ++p.forced;
            const int n=net::output(p.socket.fd,view.data(),ask);
            const bool retry=n<0 && net::temporary(net::error());
            if(config_.trace_turn){
                std::cout<<"{\"turn\":"<<event_<<",\"connection\":"<<id
                         <<",\"ask\":"<<ask<<",\"wrote\":"<<n<<"}\n";
            }
            if(retry){++p.blocked;return;}
            if(n<=0){remove(id,"write_error");return;}
            if(n<ask) ++p.shorts;
            if(n==available) ++p.complete;
            p.sent_bytes+=static_cast<std::size_t>(n);
            p.out.sent(static_cast<std::size_t>(n));
            budget.wrote(n);
        }
        interest(id,p,!p.out.next().empty());
    }
    void retire(){
        const auto now=Clock::now();
        std::vector<Id> ids;
        for(const auto& e:peers_) ids.push_back(e.first);
        for(Id id:ids){
            auto it=peers_.find(id);
            if(it==peers_.end()) continue;
            if(now>=deadline_) remove(id,"lifetime");
            else if(done_ && it->second.out.next().empty()) remove(id,"drained");
            else if(done_ && now>=drain_) remove(id,"drain_timeout");
        }
        if(now>=deadline_ && !done_){done_=true;result_="lifetime";}
    }
public:
    explicit Server(Settings s) : config_(s),listener_(net::listen_local(port_)) {
        wait_.set(0,listener_.fd,false,true);
    }
    void run(){
        deadline_=Clock::now()+std::chrono::milliseconds(config_.lifetime_ms);
        std::cout<<"{\"port\":"<<port_<<"}\n"<<std::flush;
        while(!done_ || !peers_.empty()){
            auto ready=wait_.wait();
            for(const auto& ev:ready) {
                if(ev.id==0){if(ev.input)accept_new();continue;}
                // A different event may already have disconnected this peer. IDs never repeat.
                auto it=peers_.find(ev.id);
                if(it==peers_.end()) continue;
                if(ev.input) receive(ev.id,it->second);
                it=peers_.find(ev.id);
                if(it==peers_.end()) continue;
                if(ev.error && !ev.input){remove(ev.id,"socket_error");continue;}
                if(ev.output && it->second.writes) send_some(ev.id,it->second);
            }
            retire();
        }
        wait_.remove(0,listener_.fd);
        std::cout<<"{\"end\":\""<<result_<<"\",\"frames\":"<<frames_<<",\"reads\":"<<reads_
                 <<",\"opened\":"<<last_<<",\"closed\":"<<closed_<<",\"active\":"<<peers_.size()
                 <<",\"peak_kib\":"<<net::high_memory_kib()<<",\"cpu_us\":"<<net::cpu_us()<<"}\n"<<std::flush;
    }
};
}
int main(int argc,char** argv){
    try {
        [[maybe_unused]] net::Runtime runtime;
        Server app(parse(argc,argv));
        app.run();
    }catch(const std::exception& e){
        std::cerr<<"server: "<<e.what()<<'\n';
        return 2;
    }
}
