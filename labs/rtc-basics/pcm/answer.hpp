#pragma once
#include "contract.hpp"
#include <utility>

class Blocks {
    unsigned channels_;
    unsigned limit_;
    std::uint64_t first_ = 0;
    std::vector<Sample> pending_;
    bool closed_ = false;

    void give(Result& out) {
        auto count = pending_.size() / channels_;
        out.push_back({first_, std::move(pending_)});
        pending_.clear();  // moved-from vector is valid, but don't assume its size
        first_ += count;
    }

public:
    Blocks(unsigned rate, unsigned channels)
        : channels_(channels), limit_((rate / 50) * channels) {
        if ((rate != 16000 && rate != 48000) || (channels != 1 && channels != 2))
            throw std::invalid_argument("format");
    }

    Result push(const std::vector<Sample>& input) {
        if (closed_) throw std::logic_error("finished");
        if (input.size() % channels_ != 0) throw std::invalid_argument("channels");
        Result out;
        for (auto value : input) {
            pending_.push_back(value);
            if (pending_.size() == limit_) give(out);
        }
        return out;
    }

    Result finish() {
        Result out;
        closed_ = true;
        if (!pending_.empty()) give(out);
        return out;
    }
};
