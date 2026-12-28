#include "task.hpp"

Decision choose(int session, int window, std::int64_t last90, int sample_rate,
                std::int64_t played, int max_late_ms, const std::vector<Frame>& frames) {
    Decision result;
    std::int64_t best=-1;
    int candidates=0;
    for(const auto& f:frames){
        if(f.session!=session || f.window!=window || f.pts90<=last90){
            ++result.stale;
            continue;
        }
        if(played<0){
            ++result.kept;
            continue;
        }
        const std::int64_t behind=played*90000-f.pts90*sample_rate;
        if(behind<0){
            ++result.kept;
        }else if(behind>std::int64_t(max_late_ms)*90*sample_rate){
            ++result.late;
        }else{
            ++candidates;
            if(f.pts90>best || (f.pts90==best && f.id<result.selected)){
                result.selected=f.id;
                best=f.pts90;
            }
        }
    }
    result.replaced=candidates-(result.selected!=-1);
    return result;
}
