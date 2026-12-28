#pragma once
#include "contract.hpp"
#include <algorithm>
#include <map>
#include <set>
#include <utility>

namespace rx {
struct Part {
    int sequence=0,index=0;
    std::uint8_t nal=0;
    bool first=false,last=false;
    Bytes data;
};
inline std::uint32_t big(const Bytes& b,int first,int n){
    std::uint32_t value=0;
    for(int i=0;i<n;i++) value=(value<<8)|b[first+i];
    return value;
}
inline bool parse(const Bytes& b,Part& p) {
    // Only a fixed 12-byte RTP header, PT 96, one slice per picture, no aggregation.
    if(b.size()<14 || b[0]!=0x80 || (b[1]&127)!=payload_type || big(b,8,4)!=source) return false;
    const auto diff=big(b,4,4)-start_timestamp; // unsigned arithmetic handles 32-bit wrap
    if(diff%3600!=0 || diff/3600>=300) return false;
    p.index=static_cast<int>(diff/3600);
    p.sequence=static_cast<int>(big(b,2,2));
    const bool marker=(b[1]&128)!=0;
    const std::uint8_t h=b[12];
    if(h&128)return false;
    if((h&31)==28){
        if(b.size()<15)return false;
        p.first=(b[13]&128)!=0;
        p.last=(b[13]&64)!=0;
        if((p.first && p.last) || p.last!=marker)return false;
        p.nal=(h&0xe0)|(b[13]&31);
        p.data.assign(b.begin()+14,b.end());
    }else{
        if(!marker)return false;
        p.first=p.last=true;
        p.nal=h;
        p.data.assign(b.begin()+13,b.end());
    }
    return (p.nal&31)==1 || (p.nal&31)==5;
}

struct Picture {
    std::map<int,Part> parts;
    int first=-1,last=-1,gap_since=-1;
    bool conflict=false;
    std::set<int> requested;
    bool bounded() const {return first>=0 && last>=first && last-first<max_parts;}
    void add(int extended,Part p,int now) {
        if(parts.size()>=max_parts){conflict=true;return;}
        if(!parts.empty() && parts.begin()->second.nal!=p.nal)conflict=true;
        if(p.first){if(first>=0) conflict=true; first=extended;}
        if(p.last){if(last>=0) conflict=true; last=extended;}
        parts.emplace(extended,std::move(p));
        if(first>=0 && parts.begin()->first<first)conflict=true;
        if(last>=0 && parts.rbegin()->first>last)conflict=true;
        if(first>=0 && last>=0 && !bounded())conflict=true;
        if(bounded() && gap_since<0 && static_cast<int>(parts.size())<last-first+1)gap_since=now;
    }
    bool complete() const {
        return !conflict && bounded() && static_cast<int>(parts.size())==last-first+1;
    }
    Bytes materialize() const {
        Bytes unit{parts.begin()->second.nal};
        for(const auto& item:parts)
            unit.insert(unit.end(),item.second.data.begin(),item.second.data.end());
        return unit;
    }
};

class Receiver {
    Config c_;
    int highest_,retired_,next_=0;
    bool synced_=false,refresh_requested_=false;
    std::map<int,Picture> frames_;
    std::map<int,std::pair<int,Bytes>> seen_;
    int due(int i)const{return i*period+c_.budget;}
    static std::string row(const char* kind,int at,int index,const std::string& detail){
        return std::string(kind)+" "+std::to_string(at)+" "+std::to_string(index)+" "+detail;
    }
    void feedback(int at,Log& log){
        for(auto& entry:frames_){
            auto& picture=entry.second;
            if(picture.conflict || !picture.bounded() || picture.complete() ||
               picture.gap_since<0 || at-picture.gap_since<c_.grace || at+c_.repair>due(entry.first))
                continue;
            for(int n=picture.first+1;n<picture.last;n++){
                if(!picture.parts.count(n) && picture.requested.insert(n).second)
                    log.push_back(row("NACK",at,entry.first,std::to_string(n&65535)));
            }
        }
    }
    void finish(int through,Log& log) {
        while(next_<c_.count && due(next_)<=through){
            auto& picture=frames_[next_];
            const int when=due(next_);
            std::string reason;
            if(!picture.parts.empty() && picture.parts.begin()->first<=retired_) picture.conflict=true;
            if(!picture.parts.empty()) retired_=std::max(retired_,picture.parts.rbegin()->first);
            if(picture.conflict)reason="conflict";
            else if(!picture.complete())reason="incomplete";
            else if(!synced_ && (picture.parts.begin()->second.nal&31)!=5)reason="dependency";
            if(reason.empty()){
                synced_=true;
                refresh_requested_=false;
                log.push_back(row("FRAME",when,next_,hex(picture.materialize())));
            }else{
                synced_=false;
                log.push_back(row("DROP",when,next_,reason));
                if(!refresh_requested_){
                    log.push_back(row("PLI",when,next_,"refresh"));
                    refresh_requested_=true;
                }
            }
            for(auto& part:picture.parts)seen_.erase(part.first);
            frames_.erase(next_++);
        }
    }
public:
    explicit Receiver(Config cfg) : c_(cfg),highest_(cfg.first_seq-1),retired_(cfg.first_seq-1){}
    void packet(int at,const Bytes& b,Log& log){
        finish(at-1,log);
        Part p;
        if(!parse(b,p) || p.index>=c_.count){log.push_back(row("PACKET",at,-1,"bad"));return;}
        int i=p.index;
        auto note=[&](const std::string& s){log.push_back(row("PACKET",at,i,s));};
        if(i<next_){note("late");return;}
        int delta=(p.sequence-((highest_+65536)%65536)+65536)&65535;
        if(delta>=32768)delta-=65536;
        const int ext=highest_+delta;
        if(ext<=retired_ || delta < -128 || delta>128 || i>=next_+8){
            note("window");return;
        }
        auto old=seen_.find(ext);
        if(old!=seen_.end()){
            if(old->second.second==b)note("duplicate");
            else {
                frames_[old->second.first].conflict=true;
                frames_[i].conflict=true;
                note("conflict");
            }
            return;
        }
        auto& picture=frames_[i];
        if(picture.parts.size()>=max_parts){
            picture.conflict=true;
            note("limit");
            return;
        }
        seen_.emplace(ext,std::make_pair(i,b));
        highest_=std::max(highest_,ext);
        picture.add(ext,std::move(p),at);
        note(std::to_string(ext));
        feedback(at,log);
    }
    void tick(int now,Log& log){
        finish(now,log);
        feedback(now,log);
    }
};
} // namespace rx
