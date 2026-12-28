#pragma once
#include "contract.hpp"

namespace rx {
class Receiver {
public:
    explicit Receiver(Config){}
    // One input datagram in the exercise's single-stream payload profile.
    void packet(int, const Bytes&, Log& log) {log.push_back("TODO packet");}
    // A timer observation. Complete decisions whose deadline is <= now.
    void tick(int, Log& log) {log.push_back("TODO tick");}
};
} // namespace rx
