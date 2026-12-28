#include "task.hpp"
#include <iostream>

int main(){
    std::size_t n,cursor;
    Bytes quantum,budget;
    while(std::cin>>n>>cursor>>quantum>>budget){
        if(n>50000 || cursor>=(n?n:1) || quantum<1 || budget<0) return 2;
        std::vector<Bytes> waiting(n),allowance(n);
        for(auto& x:waiting)if(!(std::cin>>x) || x<0)return 2;
        for(auto& x:allowance)if(!(std::cin>>x) || x<-1)return 2;
        auto r=schedule(cursor,quantum,budget,waiting,allowance);
        if(r.sent.size()!=n || r.remaining.size()!=n)return 3;
        std::cout<<r.cursor<<' '<<r.unused<<' '<<r.discarded;
        for(auto x:r.sent)std::cout<<' '<<x;
        for(auto x:r.remaining)std::cout<<' '<<x;
        std::cout<<'\n';
    }
    return std::cin.eof()?0:2;
}
