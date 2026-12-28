#include "task.hpp"
Plan schedule(std::size_t, Bytes, Bytes, const std::vector<Bytes>& waiting,
              const std::vector<Bytes>&) {
    return {0,0,0,std::vector<Bytes>(waiting.size(),0),waiting};
}
