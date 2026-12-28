#include "task.hpp"
#include <iostream>
int main() {
    int n,g,w;
    std::int64_t now,timeout;
    while(std::cin>>n>>g>>w>>now>>timeout){
        if(n<0 || n>50000)return 2;
        std::vector<Mark> events(n);
        for(auto& e:events)
            if(!(std::cin>>e.at_ms>>e.generation>>e.window>>e.id>>e.presented))return 2;
        auto r=confirm(g,w,now,timeout,events);
        std::cout<<r.confirmed<<' '<<r.slow<<' '<<r.waiting<<' '<<r.expired<<' '<<r.ignored<<' '
                 <<r.first_ms<<' '<<r.max_gap_ms<<' '<<r.max_wait_ms<<'\n';
    }
}
