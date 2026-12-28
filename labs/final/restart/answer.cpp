#include "task.hpp"
Pick restart(std::int64_t cap, std::int64_t sent, std::int64_t min_pts_ms,
             const std::vector<Entry>& entries) {
    const int n=static_cast<int>(entries.size()),locked=sent?1:0;
    const std::int64_t reserved=locked?entries.front().bytes:0;
    if(reserved>cap)return {"close",-1,n,0,0};
    Pick best{"wait",-1,n-locked,reserved,reserved-sent};
    auto total=reserved;
    for(int i=n-1;i>=locked;--i) {
        const auto& item=entries[i];
        total+=item.bytes;
        if(total>cap || item.pts_ms<min_pts_ms)break;
        if(item.restartable)best={"resume",i,i-locked,total,total-sent};
    }
    return best;
}
