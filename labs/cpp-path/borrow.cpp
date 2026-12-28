#include <iostream>
#include <vector>
struct Frame {
    int id;
    int bytes;
};

void add_header(Frame& f) { f.bytes += 4; }

const Frame* find_id(const std::vector<Frame>& frames, int id) {
    for (const Frame& frame : frames) {
        if (frame.id == id) return &frame;
    }
    return nullptr;
}

int main() {
    std::vector<Frame> frames{{7, 100}, {8, 200}};
    Frame copy = frames[0];
    add_header(copy);
    std::cout << copy.bytes << " " << frames[0].bytes << '\n';
    Frame& original = frames[0];
    add_header(original);
    for (int id : {7, 9}) {
        const Frame* p = find_id(frames, id);
        if (p) std::cout << p->id << " bytes=" << p->bytes << '\n';
        else std::cout << "missing=" << id << '\n';
    }
    const auto old_cap = frames.capacity();
    frames.reserve(old_cap + 1);
    // Do not access original: reserve reallocated the storage.
    const Frame* again = find_id(frames, 7);
    if (again) std::cout << "found again=" << again->bytes << '\n';
}
