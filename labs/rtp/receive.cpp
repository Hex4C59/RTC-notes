#ifdef PRACTICE
#include "student.hpp"
#else
#include "reference.hpp"
#endif
#include <iostream>

using namespace rx;
static int number(const std::string& s,int lo,int hi){
    std::size_t used=0;
    int n=std::stoi(s,&used);
    if(used!=s.size() || n<lo || n>hi)throw std::invalid_argument("outside exercise limits");
    return n;
}

int main(int argc,char** argv){
    try{
        Config c;
        for(int i=1;i<argc;i+=2){
            if(i+1>=argc) throw std::invalid_argument("missing flag value");
            std::string key=argv[i];
            if(key=="--frames") c.count=number(argv[i+1],1,300);
            else if(key=="--first") c.first_seq=number(argv[i+1],0,65535);
            else if(key=="--budget") c.budget=number(argv[i+1],1,240);
            else if(key=="--grace") c.grace=number(argv[i+1],0,100);
            else if(key=="--repair") c.repair=number(argv[i+1],0,500);
            else throw std::invalid_argument("unexpected flag");
        }
        Receiver receiver(c);
        std::string line;
        int last=-1;
        while(std::getline(std::cin,line)){
            if(line.empty()||line.front()=='#')continue;
            std::istringstream input(line);
            int at;
            std::string kind,body,other;
            if(!(input>>at>>kind)|| at<0 || at<last || at>30000)
                throw std::invalid_argument("expected nondecreasing arrival milliseconds");
            last=at;
            Log log;
            if(kind=="P" && input>>body) receiver.packet(at,bytes(body),log);
            else if(kind=="T")receiver.tick(at,log);
            else throw std::invalid_argument("expected P followed by hex or T");
            if(input>>other)throw std::invalid_argument("extra fields");
            for(const auto& item:log)std::cout<<item<<'\n';
        }
    }catch(const std::exception& e){
        std::cerr<<"input: "<<e.what()<<'\n';return 2;
    }
}
