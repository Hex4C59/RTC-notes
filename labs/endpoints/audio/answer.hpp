#pragma once
#include "audio.hpp"
#include <algorithm>
#include <deque>
#include <utility>

class Output {
    int session = 0;
    int capacity = 0;
    int depth = 0;
    long long consumed = 0;
    int got = 0, back = 0;
    // A span holds either actual content or silence already submitted.
    std::deque<std::pair<bool, int>> spans;

    void put(bool sound, int n) {
        if (n == 0) return;
        if (!spans.empty() && spans.back().first == sound) spans.back().second += n;
        else spans.emplace_back(sound, n);
        depth += n;
    }
    Observation view(std::string action, int copied = 0, int silent = 0) const {
        return {std::move(action), capacity - depth, depth, copied * 4,
                silent, consumed, got, back};
    }

public:
    Observation run(Event e) {
        if (e.a < 0 || e.b < 0 || e.a > 96000 || e.b > 96000) return view("invalid");
        if (e.kind == "open") {
            if (e.session <= session) return view("old");
            if (e.a == 0) return view("invalid");
            session = e.session;
            capacity = e.a;
            depth = 0;
            consumed = 0;
            spans.clear();
            return view("opened");
        }
        if (e.session != session) return view("old");
        if (!capacity) return view("offline");
        if (e.kind == "lose" || e.kind == "stop") {
            spans.clear();
            capacity = depth = 0;
            return view("closed");
        }
        if (e.kind == "fill" || e.kind == "abort") {
            const int want = std::min(capacity - depth, e.a);
            if (!want) return view("skip");
            ++got;
            if (e.kind == "abort") {
                // Model of a shared render client returning its entire unused reservation.
                ++back;
                return view("cancel");
            }
            const int copied = std::min(want, e.b);
            put(true, copied);
            put(false, want - copied);
            ++back;
            return view("sent", copied, want - copied);
        }
        if (e.kind == "tick") {
            int left = e.a;
            while (left > 0 && !spans.empty()) {
                auto& [sound, remain] = spans.front();
                const int take = std::min(remain, left);
                if (sound) consumed += take;
                remain -= take;
                left -= take;
                depth -= take;
                if (!remain) spans.pop_front();
            }
            return view(left ? "gap" : "played", 0, left);
        }
        return view("invalid");
    }
};
