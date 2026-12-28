#include "task.hpp"
#include <algorithm>
#include <unordered_map>
Report confirm(int generation,int window,std::int64_t now_ms,std::int64_t timeout_ms,
               const std::vector<Mark>& events) {
    // Nonnegative value: first submission. -1: already acknowledged.
    std::unordered_map<int,std::int64_t> submitted;
    std::int64_t last=-1;
    Report r{0,0,0,0,0,-1,-1,-1};
    for(const auto& e:events) {
        if(e.generation!=generation || e.window!=window){++r.ignored;continue;}
        if(!e.presented) {
            if(!submitted.emplace(e.id,e.at_ms).second)++r.ignored;
            continue;
        }
        auto found=submitted.find(e.id);
        if(found==submitted.end() || found->second<0){++r.ignored;continue;}
        auto lag=e.at_ms-found->second;
        found->second=-1;
        ++r.confirmed;
        if(lag>timeout_ms)++r.slow;
        r.max_wait_ms=std::max(r.max_wait_ms,lag);
        if(last<0)r.first_ms=e.at_ms;
        else r.max_gap_ms=std::max(r.max_gap_ms,e.at_ms-last);
        last=e.at_ms;
    }
    for(const auto& [id,when]:submitted){
        if(when<0)continue;
        if(now_ms-when>=timeout_ms)++r.expired;
        else ++r.waiting;
    }
    return r;
}
