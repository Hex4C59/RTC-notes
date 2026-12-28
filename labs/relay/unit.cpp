#ifdef PRACTICE
#include "student.hpp"
#else
#include "reference.hpp"
#endif
#include "turn.hpp"
#include <iostream>
#include <stdexcept>

using namespace lesson;
static void check(bool ok,const char* problem){
    if(!ok) throw std::runtime_error(problem);
}
static Frame packet(char c){
    return std::make_shared<const std::string>(std::string("\0\0\0\4",4)+std::string(4,c));
}
static void split_test(){
    auto a=packet('a'),b=packet('b');
    std::string stream=*a+*b;
    for(std::size_t first=0;first<=stream.size();first++){
        for(std::size_t second=first;second<=stream.size();second++){
            Decoder d;
            Frames out;
            std::size_t offset=0;
            for(auto end:{first,second,stream.size()}){
                check(d.feed(std::string_view(stream).substr(offset,end-offset),out),"valid length rejected");
                check(out.size()==end/8,"wrong complete frame count");
                check(d.partial()==end%8,"preserve incomplete input");
                offset=end;
            }
            check(*out[0]==*a && *out[1]==*b,"payload changed");
        }
    }
    for(auto bad:{std::string("\0\0\0\3",4),std::string("\0\1\0\1",4),std::string(4,'\xff')}){
        Decoder d;
        Frames list;
        check(!d.feed(bad,list)&&list.empty(),"reject bad length before its body");
    }
    std::cout<<"split cases=153 invalid=3\n";
}
static void progress(){
    auto a=packet('a'),b=packet('b'),c=packet('c');
    for(std::size_t k=0;k<8;k++){
        Outbox out;
        check(out.push(a,Policy::latest,16)&&out.push(b,Policy::latest,16),"two frames fit");
        if(k) out.sent(k);
        check(out.held()==16 && out.waiting()==16-k,"separate retained from pending");
        check(out.push(c,Policy::latest,16),"new frame must fit after dropping untouched ones");
        std::string bytes;
        for(int attempt=0;attempt<16 && !out.next().empty();attempt++){
            bytes.push_back(out.next().front());
            out.sent(1);
        }
        check(bytes==(k?a->substr(k)+*c:*c),"partial head lost or stale complete frame retained");
        check(out.skipped()==(k?1u:2u)&&out.held()==0&&out.waiting()==0,"wrong skip counter");
    }
    Outbox cut;
    check(cut.push(a,Policy::cut,8),"cap equality is allowed");
    cut.sent(7);
    check(!cut.push(b,Policy::cut,8),"cut before crossing bound");
    Outbox tiny;
    check(tiny.push(a,Policy::latest,8),"one fits");
    tiny.sent(1);
    check(!tiny.push(b,Policy::latest,8),"must close if partial head prevents a fit");
    std::cout<<"partial offsets=8 exact_cap=ok oversize=ok\n";
}
static void fairness(){
    Turn normal(65536),limited(32768);
    check(normal.request(49152,65540)==49152,"original quantum");
    check(limited.request(49152,65540)==32768,"new quantum");
    limited.wrote(4096);
    check(limited.request(45056,65540)==28672,"decrement by return, not requested bytes");
    limited.wrote(28672);
    check(!limited && limited.request(16384,65540)==0,"turn ended");
    Turn next(32768);
    check(next.request(16384,65540)==16384,"new turn preserves remaining frame");
    for(int i=0;i<64;i++){
        check(next.request(16384-i,1)==1,"piece budget");
        next.wrote(1);
    }
    check(!next,"call cap");
    std::cout<<"turn 49152=32768+16384 short=4096+28672 max_calls=64\n";
}
int main(){
    try{split_test();progress();fairness();}
    catch(const std::exception& e){std::cerr<<"FAIL "<<e.what()<<"\n";return 1;}
}
