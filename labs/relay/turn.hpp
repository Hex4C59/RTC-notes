#pragma once
#include <algorithm>
#include <stdexcept>
namespace lesson {
// Fresh object per writable event. Only actual positive returns consume bytes.
class Turn {
    int left_,calls_=0;
public:
    explicit Turn(int bytes):left_(bytes){
        if(bytes<1 || bytes>65536)throw std::invalid_argument("turn bytes out of range");
    }
    explicit operator bool() const{return left_>0 && calls_<64;}
    int request(int available,int piece) const{
        return *this ? std::min({available,left_,piece}) : 0;
    }
    void wrote(int actual){
        if(!*this || actual<=0 || actual>left_)throw std::logic_error("invalid turn progress");
        ++calls_;
        left_-=actual;
    }
};
} // namespace lesson
