#ifdef PRACTICE
#include "student.hpp"
#else
#include "reference.hpp"
#endif
#include <iostream>
#include <sstream>
#include <stdexcept>

using namespace playout;
static int limit(const std::string& value,int lo,int hi){
    std::size_t used=0;
    int n=std::stoi(value,&used);
    if(used!=value.size() || n<lo || n>hi)throw std::invalid_argument("out of range");
    return n;
}
int main(int argc,char** argv){
    try {
        Config cfg;
        for(int i=1;i<argc;i+=2){
            if(i+1>=argc)throw std::invalid_argument("need value");
            std::string key=argv[i];
            if(key=="--cap")cfg.capacity=limit(argv[i+1],1,128);
            else if(key=="--early")cfg.early_ms=limit(argv[i+1],0,500);
            else if(key=="--late")cfg.late_ms=limit(argv[i+1],0,1000);
            else throw std::invalid_argument("unknown flag");
        }
        Player player(cfg);
        Time last=-1;
        std::string line;
        int index=0;
        while(std::getline(std::cin,line)){
            index++;
            if(line.empty()||line.front()=='#')continue;
            std::istringstream input(line);
            Event e{};
            std::string rest;
            if(!(input>>e.wall_ms>>e.generation>>e.kind>>e.id>>e.value) || input>>rest ||
               e.wall_ms<0 || e.wall_ms>1000000000000LL || e.wall_ms<last || e.generation<1 || e.id<0 ||
               e.value<0 || e.value>1000000000000LL ||
               (e.kind!="open" && e.kind!="frame" && e.kind!="tick" && e.kind!="stop" &&
                e.kind!="video" && e.kind!="wall"))
                throw std::invalid_argument("bad input line "+std::to_string(index));
            last=e.wall_ms;
            Result r=player.apply(e);
            std::cout<<"{\"at\":"<<e.wall_ms<<",\"gen\":"<<e.generation
                     <<",\"event\":\""<<e.kind<<"\",\"result\":\""<<r.code<<"\",\"id\":"<<r.id
                     <<",\"pts\":"<<r.pts_ms<<",\"depth\":"<<r.depth<<",\"late\":"<<r.late
                     <<",\"full\":"<<r.full<<",\"cleared\":"<<r.cleared<<"}\n";
        }
    }catch(const std::exception& e){
        std::cerr<<e.what()<<'\n';
        return 2;
    }
}
