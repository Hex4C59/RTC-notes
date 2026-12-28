#pragma once
#include <array>
#include <optional>
#include <stdexcept>
#include <string>

// Six gray values in two rows. The acquisition source owns 5 bytes per row.
struct Image {
    int id = 0;
    int epoch = 0;
    std::array<unsigned char, 6> pixels{};
};
struct Event {
    int time_ms;
    std::string kind;
    int id;
};
struct Source {
    bool held = false;
    int acquired = 0;
    int returned = 0;
    static constexpr int pitch = 5;
    std::array<unsigned char, 10> data{};
    enum class Result { ok, timeout, lost };

    Result acquire(const Event& event) {
        if (held) throw std::logic_error("previous frame not released");
        if (event.kind == "timeout") return Result::timeout;
        if (event.kind == "lost") return Result::lost;
        held = true;
        ++acquired;
        data.fill(231);
        for (int row = 0; row < 2; ++row)
            for (int col = 0; col < 3; ++col)
                data[row * pitch + col] = (event.id + 3 * row + col) % 200;
        return Result::ok;
    }
    const unsigned char* map(const Event& event) const {
        if (!held) throw std::logic_error("map without ownership");
        if (event.kind == "bad-copy") throw std::runtime_error("copy unavailable");
        return data.data();
    }
    void release() noexcept {
        ++returned;
        held = false;
        data.fill(222); // Immediately reuse the shared memory.
    }
};

struct State {
    int epoch = 0;
    bool open = false;
    bool stopped = false;
    std::optional<Image> ready;
    std::optional<Image> working;
    int replaced = 0;
};
struct Result {
    std::string action;
    std::optional<Image> output = {};
};
