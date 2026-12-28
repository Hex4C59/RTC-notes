#pragma once
#include "contract.hpp"

// Start here. Check one format, then combine small inputs, then split a long input.
// Use your own member variables. No data in input is owned by the class.
class Blocks {
public:
    Blocks(unsigned rate, unsigned channels) {
        (void)rate;
        (void)channels;
    }
    Result push(const std::vector<Sample>& input) {
        (void)input;
        return {};
    }
    Result finish() { return {}; }
};
