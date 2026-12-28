// Two implementations of one tiny task. All viewers need exactly the same grey pixels.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

using Bytes = std::vector<std::uint8_t>;
using Picture = std::shared_ptr<const Bytes>;
using Clock = std::chrono::steady_clock;

static Bytes convert(const Bytes& limited) {
    Bytes full(limited.size());
    for(std::size_t i=0;i<limited.size();++i) {
        const int value=std::clamp<int>(limited[i],16,235);
        full[i]=static_cast<std::uint8_t>(((value-16)*255+109)/219);
    }
    return full;
}

static std::uint64_t trial(bool reuse, int viewers, int count) {
    Bytes src(320*180);
    for(std::size_t i=0;i<src.size();++i) src[i]=static_cast<std::uint8_t>(i);
    std::vector<Picture> outputs(viewers);
    std::uint64_t checksum=0;
    auto start=Clock::now();
    for(int f=0;f<count;f++){
        src[f%src.size()]=static_cast<std::uint8_t>(f/3);
        Picture shared;
        for(int v=0;v<viewers;v++){
            if(!reuse || !shared) shared=std::make_shared<const Bytes>(convert(src));
            outputs[v]=shared;
        }
        for(int v=0;v<viewers;v++) checksum+=(*outputs[v])[(f+v)%src.size()];
    }
    auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-start).count();
    for(const auto& picture:outputs)
        if(*picture!=*outputs.front()) throw std::runtime_error("last picture differs");
    std::cout<<(reuse?"reuse":"each")<<" viewers="<<viewers<<" frames="<<count
             <<" us_per_frame="<<double(ns)/count/1000
             <<" calls="<<(reuse?1:viewers)*count<<" checksum="<<checksum<<'\n';
    return checksum;
}

int main(int argc,char** argv) {
    try {
        if(convert({0,16,125,126,235,255})!=Bytes({0,0,127,128,255,255}))
            throw std::runtime_error("grey endpoints");
        const int viewers=argc>1?std::stoi(argv[1]):8;
        const int frames=argc>2?std::stoi(argv[2]):600;
        const bool reverse=argc>3 && std::string(argv[3])=="reverse";
        if(viewers<1||viewers>32||frames<1||frames>4000)
            throw std::invalid_argument("viewers 1..32, frames 1..4000");
        const auto a=trial(reverse,viewers,frames);
        const auto b=trial(!reverse,viewers,frames);
        if(a!=b) throw std::runtime_error("different sampled output");
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
