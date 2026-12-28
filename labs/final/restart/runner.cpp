#include "task.hpp"
#include <iostream>
int main(){
    int n;
    std::int64_t cap,sent,minimum;
    while(std::cin>>n>>cap>>sent>>minimum){
        if(n<0 || n>50000)return 2;
        std::vector<Entry> q(n);
        for(auto& e:q)if(!(std::cin>>e.pts_ms>>e.bytes>>e.restartable))return 2;
        auto p=restart(cap,sent,minimum,q);
        std::cout<<p.code<<' '<<p.first<<' '<<p.removed<<' '<<p.held<<' '<<p.pending<<'\n';
    }
}
