// A one-byte, one-connection experiment in a single thread. No external client needed.
#include "platform.hpp"
#include <iostream>

int main() {
    try {
        [[maybe_unused]] net::Runtime sockets;
        unsigned short port=0;
        auto listener=net::listen_local(port);
        net::Owned caller(::socket(AF_INET,SOCK_STREAM,IPPROTO_TCP));
        sockaddr_in to{};
        to.sin_family=AF_INET;
        to.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
        to.sin_port=htons(port);
        // The caller uses a blocking connect to our already-listening loopback socket.
        if(::connect(caller.fd,reinterpret_cast<sockaddr*>(&to),sizeof(to))!=0)
            throw std::runtime_error("connect");
        net::Poller events;
        events.set(1,listener.fd,false,true);
        auto wait_for=[&](std::uint64_t id) {
            for(int tick=0;tick<60;tick++)
                for(auto event:events.wait())
                    if(event.id==id && event.input) return;
            throw std::runtime_error("no readable socket");
        };
        wait_for(1);
        net::Owned client(::accept(listener.fd,nullptr,nullptr));
        net::nonblock(client.fd);
        events.remove(1,listener.fd);
        events.set(2,client.fd,false,true);

        char byte=0;
        auto read_one=[&]{return ::recv(client.fd,&byte,1,0);};
        if(read_one()>=0 || !net::temporary(net::error()))
            throw std::runtime_error("expected a temporary read error");
        std::cout<<"before: would block\n";
        if(net::output(caller.fd,"A",1)!=1) throw std::runtime_error("send");
        wait_for(2);
        if(read_one()!=1 || byte!='A') throw std::runtime_error("missing A");
        std::cout<<"read: "<<byte<<"\n";
#ifdef _WIN32
        constexpr int send_side=SD_SEND;
#else
        constexpr int send_side=SHUT_WR;
#endif
        if(::shutdown(caller.fd,send_side)!=0) throw std::runtime_error("shutdown");
        wait_for(2);
        if(read_one()!=0) throw std::runtime_error("missing end");
        std::cout<<"after: eof\n";
        events.remove(2,client.fd);
    }catch(const std::exception& e){
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
