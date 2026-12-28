#include "task.hpp"
#include <algorithm>

Plan schedule(std::size_t cursor, Bytes quantum, Bytes budget,
              const std::vector<Bytes>& waiting, const std::vector<Bytes>& allowance) {
    const auto n=waiting.size();
    Plan out{cursor,budget,0,std::vector<Bytes>(n,0),waiting};
    // Disconnections are observed before dispatch, even on a zero-budget turn.
    for(std::size_t i=0;i<n;++i){
        if(allowance[i]<0){
            out.discarded+=out.remaining[i];
            out.remaining[i]=0;
        }
    }
    for(std::size_t k=0;k<n && out.unused>0;++k){
        const std::size_t i=(cursor+k)%n;
        if(allowance[i]<=0 || !out.remaining[i])continue;
        const auto take=std::min({out.remaining[i],allowance[i],quantum,out.unused});
        out.sent[i]=take;
        out.remaining[i]-=take;
        out.unused-=take;
        out.cursor=(i+1)%n;
    }
    return out;
}
