#include "task.hpp"
#include <iostream>

int main(){
    int n,session,window,rate,limit;
    std::int64_t last,played;
    while(std::cin>>n>>session>>window>>last>>rate>>played>>limit){
        if(n<0 || n>50000 || rate<1 || played<-1 || last<-1 || limit<0)return 2;
        std::vector<Frame> frames(n);
        for(auto& f:frames)
            if(!(std::cin>>f.id>>f.session>>f.window>>f.pts90) || f.id<0 || f.pts90<0)return 2;
        auto r=choose(session,window,last,rate,played,limit,frames);
        std::cout<<r.selected<<' '<<r.stale<<' '<<r.late<<' '<<r.replaced<<' '<<r.kept<<'\n';
    }
    return std::cin.eof()?0:2;
}
