#pragma once
#include "contract.hpp"
#include <algorithm>

class ReleaseOnce {
    Source& src;
public:
    explicit ReleaseOnce(Source& s) : src(s) {}
    ReleaseOnce(const ReleaseOnce&) = delete;
    ReleaseOnce& operator=(const ReleaseOnce&) = delete;
    ~ReleaseOnce() { src.release(); }
};

inline Result step(State& s, Source& src, const Event& e) {
    if (e.kind == "end") {
        if (!s.working) return {"empty"};
        Image done = *s.working;
        s.working.reset();
        if (!s.open || s.epoch != done.epoch) return {"stale"};
        return {"output", done};
    }
    if (s.stopped) return {"stopped"};
    if (e.kind == "stop") {
        s.open = false;
        s.stopped = true;
        s.ready.reset();
        return {"stop"};
    }
    if (e.kind == "open") {
        if (s.open) return {"same"};
        ++s.epoch;
        s.open = true;
        return {"open"};
    }
    if (!s.open) return {"closed"};
    if (e.kind == "begin") {
        if (s.working) return {"busy"};
        if (!s.ready) return {"empty"};
        s.working = *s.ready;
        s.ready.reset();
        return {"begin"};
    }
    auto result = src.acquire(e);
    if (result == Source::Result::timeout) return {"wait"};
    if (result == Source::Result::lost) {
        s.open = false;
        s.ready.reset();
        return {"reset"};
    }
    // Only an acquired frame is paired with a release.
    ReleaseOnce cleanup(src);
    if (e.kind == "pointer") return {"cursor"};
    Image image{e.id, s.epoch};
    try {
        const unsigned char* view = src.map(e);
        for (int y = 0; y < 2; ++y)
            std::copy_n(view + y * Source::pitch, 3, image.pixels.data() + 3 * y);
    } catch (const std::runtime_error&) {
        return {"skip"};
    }
    if (s.ready) ++s.replaced;
    s.ready = image;
    return {"store"};
}
