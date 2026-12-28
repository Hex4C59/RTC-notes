#pragma once
#include <cstdint>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace rx {
using Bytes=std::vector<std::uint8_t>;
struct Config {
    int count=3;           // scheduled pictures, 25 per second
    int first_seq=65534;   // start of the teaching stream
    int budget=80;         // deadline relative to each picture's content time
    int grace=8;           // allow a little reordering before asking
    int repair=32;         // estimated total time from request through usable replacement
};
constexpr std::uint32_t start_timestamp=0xfffff800u;
constexpr std::uint32_t source=0x01020304u;
constexpr int payload_type=96, period=40, max_parts=48;
inline std::string hex(const Bytes& data){
    const std::string digits="0123456789abcdef";
    std::string result;
    for(auto b:data){result+=digits[b>>4];result+=digits[b&15];}
    return result;
}
inline Bytes bytes(const std::string& s){
    if(s.size()%2 || s.size()>3000)throw std::invalid_argument("packet hex length");
    auto digit=[](char c){
        if(c>='0' && c<='9')return c-'0';
        if(c>='a' && c<='f')return c-'a'+10;
        if(c>='A' && c<='F')return c-'A'+10;
        throw std::invalid_argument("expected hex digit");
    };
    Bytes out;
    for(std::size_t i=0;i<s.size();i+=2) out.push_back((digit(s[i])<<4)|digit(s[i+1]));
    return out;
}
using Log=std::vector<std::string>;
} // namespace rx
