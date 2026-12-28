#pragma once
#include <cstdint>
#include <vector>

struct Frame {
    int id, session, window;
    std::int64_t pts90;
};
struct Decision {
    int selected = -1;
    int stale = 0;    // wrong session/window or already shown
    int late = 0;     // strictly older than the allowed late boundary
    int replaced = 0; // other eligible pictures not selected this tick
    int kept = 0;     // retain for the future, or wait for first audio position
};
Decision choose(int session, int window, std::int64_t last90, int sample_rate,
                std::int64_t played, int max_late_ms, const std::vector<Frame>& frames);
