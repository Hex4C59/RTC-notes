#pragma once
#include "contract.hpp"
#include <cstdint>
#include <deque>
#include <stdexcept>

namespace lesson {
class Decoder {
    std::string input_;
public:
    bool feed(std::string_view piece,Frames& ready){
        input_.append(piece.data(),piece.size());
        std::size_t start=0;
        while(input_.size()-start>=header){
            std::uint32_t length=0;
            for(std::size_t i=0;i<header;i++)
                length=(length<<8)|static_cast<unsigned char>(input_[start+i]);
            if(length<min_body || length>max_body) return false;
            const auto size=header+length;
            if(input_.size()-start<size) break;
            ready.push_back(std::make_shared<const std::string>(input_.data()+start,size));
            start+=size;
        }
        input_.erase(0,start);
        return true;
    }
    std::size_t partial() const { return input_.size(); }
};

class Outbox {
    std::deque<Frame> q_;
    std::size_t offset_=0,held_=0,dropped_=0;
public:
    bool push(Frame data,Policy mode,std::size_t cap) {
        const auto limit=(mode==Policy::hold)?safety:cap;
        if(data->size()>limit) return false;
        if(held_>limit-data->size() && mode==Policy::latest){
            // An already started frame must be finished, including its last byte.
            const std::size_t locked=offset_?1:0;
            while(q_.size()>locked){
                held_-=q_.back()->size();
                q_.pop_back();
                ++dropped_;
            }
        }
        if(held_>limit-data->size()) return false;
        q_.push_back(std::move(data));
        held_+=q_.back()->size();
        return true;
    }
    std::string_view next() const {
        if(q_.empty()) return {};
        return std::string_view(*q_.front()).substr(offset_);
    }
    void sent(std::size_t n){
        if(n==0 || n>next().size()) throw std::logic_error("invalid write count");
        offset_+=n;
        if(offset_==q_.front()->size()){
            held_-=offset_;
            offset_=0;
            q_.pop_front();
        }
    }
    std::size_t held() const{return held_;}
    std::size_t waiting() const{return held_-offset_;}
    std::size_t skipped() const{return dropped_;}
};
} // namespace lesson
