#pragma once
#include "contract.hpp"
#include <deque>

namespace playout {
class Player {
    struct Picture { int number; Time ms; };
    Config cfg_;
    std::deque<Picture> queue_;
    int generation_=0;
    Time last_pts_=-1,last_played_=-1;
    bool open_=false,video_only_=false;
    Time start_wall_=0,anchor_=0;
public:
    explicit Player(Config c) : cfg_(c) {}
    Result apply(const Event& e) {
        Result out{"invalid"};
        auto done=[&](const char* status) {
            out.code=status;
            out.depth=static_cast<int>(queue_.size());
            return out;
        };
        if(e.kind=="open"){
            if(e.generation<=generation_)return done("stale");
            out.cleared=static_cast<int>(queue_.size());
            queue_.clear();
            open_=true;
            video_only_=false;
            generation_=e.generation;
            last_pts_=last_played_=-1;
            return done("opened");
        }
        if(e.generation!=generation_)return done("stale");
        if(!open_)return done("closed");
        if(e.kind=="stop"){
            open_=false;
            out.cleared=static_cast<int>(queue_.size());
            queue_.clear();
            return done("stopped");
        }
        if(e.kind=="frame"){
            // Decoded pictures have already been reordered to presentation time.
            if(e.value<=last_pts_)return done("order");
            last_pts_=e.value;
            if(static_cast<int>(queue_.size())==cfg_.capacity){
                queue_.pop_front();
                out.full++;
            }
            queue_.push_back({e.id,e.value});
            return done("queued");
        }
        if(e.kind=="video"){
            if(video_only_)return done("unchanged");
            video_only_=true;
            start_wall_=e.wall_ms;
            anchor_=last_played_>=0?last_played_:0;
            return done("switched");
        }
        Time now=0;
        if(e.kind=="tick"){
            if(video_only_)return done("ignored");
            if(e.value<last_played_)return done("clock");
            now=e.value;
        }else if(e.kind=="wall"){
            if(!video_only_)return done("ignored");
            now=anchor_+(e.wall_ms-start_wall_)*48;
        }else return done("invalid");
        last_played_=now;
        while(!queue_.empty()){
            const auto& head=queue_.front();
            const Time ahead=head.ms*48-now;
            if(ahead>cfg_.early_ms*48)return done("wait");
            if(ahead < -cfg_.late_ms*48){
                queue_.pop_front();
                out.late++;
                continue;
            }
            out.id=head.number;
            out.pts_ms=head.ms;
            queue_.pop_front();
            return done("submit");
        }
        return done("empty");
    }
};
} // namespace playout
