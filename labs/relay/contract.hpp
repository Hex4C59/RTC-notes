#pragma once
#include <cstddef>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

namespace lesson {
using Frame=std::shared_ptr<const std::string>; // Includes length and id; bytes are immutable.
using Frames=std::vector<Frame>;
constexpr std::size_t header=4, min_body=4, max_body=65536;
enum class Policy { hold, cut, latest };
constexpr std::size_t safety=8u*1024*1024;
} // namespace lesson
