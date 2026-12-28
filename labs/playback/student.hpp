#pragma once
#include "contract.hpp"
namespace playout {
class Player {
public:
    explicit Player(Config) {}
    Result apply(const Event&){
        return {"todo"};
    }
};
} // namespace playout
