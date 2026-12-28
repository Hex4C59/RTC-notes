#pragma once
#include "contract.hpp"

namespace lesson {
// Write your own state. The runner supplies the loopback connections.
class Decoder {
public:
    // Append complete frames to ready. Return false for an invalid length.
    bool feed(std::string_view,Frames&) { return true; }
    // Number of incomplete bytes at the end of input.
    std::size_t partial() const { return 0; }
};
class Outbox {
public:
    // Return false if this viewer should be disconnected.
    bool push(Frame, Policy, std::size_t) { return false; }
    // Unsent part of the first frame. Empty only if the queue is empty.
    std::string_view next() const { return {}; }
    // Called only for a successful write of n bytes.
    void sent(std::size_t) {}
    // Full wire sizes of all retained frames, including a partial head.
    std::size_t held() const { return 0; }
    // Data remaining to send.
    std::size_t waiting() const { return 0; }
    // Whole unsent frames dropped by the latest policy.
    std::size_t skipped() const { return 0; }
};
} // namespace lesson
