#pragma once
#include <cstdint>
#include <vector>
struct Mark {
    std::int64_t at_ms;
    int generation,window,id;
    bool presented; // false: submitted; true: presentation notification received
};
struct Report {
    int confirmed,slow,waiting,expired,ignored;
    std::int64_t first_ms,max_gap_ms,max_wait_ms;
};
Report confirm(int generation,int window,std::int64_t now_ms,std::int64_t timeout_ms,
               const std::vector<Mark>& events);
