#pragma once
#include "contract.hpp"

// Return an empty lease if all slots are held. Never allocate extra slots.
template<std::size_t Count> class Pool {
public:
    Lease take(int id) { (void)id; return {}; }
    std::size_t available() const { return 0; }
};

// One writer, one reader. Reserve one of N slots to distinguish full from empty.
template<std::size_t N> class Ring {
public:
    bool push(Lease& next) { (void)next; return false; }
    Lease pop() { return {}; }
};
