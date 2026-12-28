#pragma once
#include <cstdint>
#include <string>

namespace playout {
using Time=std::int64_t;
struct Config {
    int capacity=3;
    Time late_ms=80;
    Time early_ms=0;
};
struct Event {
    Time wall_ms;
    int generation;
    std::string kind;
    int id;
    // frame: PTS in ms, tick: samples played at 48 kHz, video/wall: 0.
    // video switches to video-only; wall drives the new clock. See silent.txt.
    Time value;
};
struct Result {
    std::string code;
    int id=-1;
    Time pts_ms=-1;
    int depth=0;
    int late=0,full=0,cleared=0; // number removed by this event, not cumulative.
};
} // namespace playout
