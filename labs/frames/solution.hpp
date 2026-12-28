#pragma once
#include "contract.hpp"
#include <atomic>
#include <mutex>
#include <utility>

template<std::size_t Count> class Pool {
    static_assert(Count > 0);
    struct State {
        std::array<Picture, Count> pictures{};
        std::array<bool, Count> busy{};
        std::mutex lock;
    };
    std::shared_ptr<State> state = std::make_shared<State>();

public:
    Pool() = default;
    Pool(const Pool&) = delete;
    Pool& operator=(const Pool&) = delete;
    std::size_t available() const {
        std::lock_guard<std::mutex> guard(state->lock);
        std::size_t count = 0;
        for (bool occupied : state->busy) if (!occupied) ++count;
        return count;
    }
    Lease take(int id) {
        std::size_t i = 0;
        {
            std::lock_guard<std::mutex> guard(state->lock);
            while (i < Count && state->busy[i]) ++i;
            if (i == Count) return {};
            state->busy[i] = true;
        }
        // Exclusive use of the reserved slot. No reader receives it until fill is complete.
        auto* picture = &state->pictures[i];
        fill(*picture, id, static_cast<int>(i));
        // The shared_ptr constructor calls its deleter on control-block allocation failure.
        // Never hold the pool mutex while constructing this pointer.
        return Lease(picture, [keep = state, i](const Picture*) mutable noexcept {
            {
                std::lock_guard<std::mutex> guard(keep->lock);
                keep->busy[i] = false;
            }
            keep.reset(); // an expired weak observer need not keep the pool alive
        });
    }
};

// These indices have exactly one writer each. A single spare slot distinguishes
// empty from full. This does not make allocations and reference management lock-free.
template<std::size_t N> class Ring {
    static_assert(N >= 2);
    std::array<Lease, N> items{};
    std::atomic<std::size_t> read{0};
    std::atomic<std::size_t> write{0};
public:
    bool push(Lease& next) {
        if (!next) return false;
        auto here = write.load(std::memory_order_relaxed);
        auto after = (here + 1) % N;
        if (after == read.load(std::memory_order_acquire)) return false;
        items[here] = std::move(next);
        write.store(after, std::memory_order_release);
        return true;
    }
    Lease pop() {
        auto here = read.load(std::memory_order_relaxed);
        if (here == write.load(std::memory_order_acquire)) return {};
        Lease result = std::move(items[here]);
        read.store((here + 1) % N, std::memory_order_release);
        return result;
    }
};
