// Small C++17 test harness. The algorithm and its oracle live in separate files.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

inline std::string show(const std::string& text) {
    if (text.size() > 140) {
        return '"' + text.substr(0, 140) + "...\" length=" + std::to_string(text.size());
    }
    return '"' + text + '"';
}

inline std::string show(bool value) {
    return value ? "true" : "false";
}

template <class T>
std::string show(const T& value) {
    std::ostringstream output;
    output.precision(17);
    output << value;
    return output.str();
}

template <class T>
std::string show(const std::vector<T>& values) {
    std::string result = "[";
    for (std::size_t index = 0; index < values.size(); ++index) {
        if (index != 0) result += ',';
        if (index == 48) {
            result += "... length=" + std::to_string(values.size());
            break;
        }
        result += show(values[index]);
    }
    return result + "]";
}

class Checks {
    unsigned seed;
    std::mt19937 generator;
    int count = 0;

    [[noreturn]] void fail(const std::string& input, const std::string& expected,
                           const std::string& actual) const {
        std::cerr << "FAIL seed=" << seed << " check=" << count
                  << "\ninput=" << input << "\nexpected=" << expected
                  << "\nactual=" << actual << '\n';
        std::exit(1);
    }

public:
    Checks(int argc, char** argv)
        : seed(argc > 1 ? static_cast<unsigned>(std::stoul(argv[1])) : 20261227u),
          generator(seed) {}

    // All calls to number use a short inclusive range. This sequence is portable.
    int number(int low, int high) {
        if (high < low) throw std::logic_error("empty random interval");
        const auto width = static_cast<unsigned long long>(static_cast<long long>(high) - low + 1);
        return static_cast<int>(static_cast<long long>(low) +
                                static_cast<long long>(generator() % width));
    }

    std::vector<int> numbers(int size, int low, int high) {
        std::vector<int> result(size);
        for (int& value : result) value = number(low, high);
        return result;
    }

    std::string word(int size, const std::string& alphabet) {
        std::string result;
        for (int i = 0; i < size; ++i) {
            result.push_back(alphabet.at(number(0, static_cast<int>(alphabet.size()) - 1)));
        }
        return result;
    }

    template <class A, class B>
    void eq(const A& actual, const B& expected, const std::string& input) {
        ++count;
        if (!(actual == expected)) fail(input, show(expected), show(actual));
    }

    void require(bool ok, const std::string& input) {
        eq(ok, true, input);
    }

    int finish() const {
        if (count == 0) throw std::logic_error("no checks executed");
        std::cout << "PASS " << count << " checks seed=" << seed << '\n';
        return 0;
    }
};
