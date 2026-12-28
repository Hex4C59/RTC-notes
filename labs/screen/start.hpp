#pragma once
#include "contract.hpp"

// Use only this entry point. The checker supplies state, source and event.
inline Result step(State&, Source&, const Event&) {
    return {"todo"};
}
