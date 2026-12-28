#include "../submit/LCR148.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <set>

void enumerateOrders(int n, int nextBook, std::vector<int> shelf, std::vector<int> order,
                     std::set<std::vector<int>>& legal) {
    if (static_cast<int>(order.size()) == n) {
        legal.insert(order);
        return;
    }
    if (nextBook < n) {
        shelf.push_back(nextBook);
        enumerateOrders(n, nextBook + 1, shelf, order, legal);
        shelf.pop_back();
    }
    if (!shelf.empty()) {
        order.push_back(shelf.back());
        shelf.pop_back();
        enumerateOrders(n, nextBook, shelf, order, legal);
    }
}
int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> putIn, std::vector<int> takeOut, bool expected) {
        auto label = show(putIn) + " -> " + show(takeOut);
        t.eq(Solution().validateBookSequences(putIn, takeOut), expected, label);
    };
    check({}, {}, true);
    check({1, 2, 3, 4}, {2, 4, 3, 1}, true);
    check({1, 2, 3}, {3, 1, 2}, false);
    for (int n = 1; n <= 7; ++n) {
        std::set<std::vector<int>> legal;
        enumerateOrders(n, 0, {}, {}, legal);
        std::vector<int> books;
        for (int id = 0; id < n; ++id)
            books.push_back(id);
        auto order = books;
        do {
            check(books, order, legal.count(order) > 0);
        } while (std::next_permutation(order.begin(), order.end()));
    }
    std::vector<int> books;
    for (int i = 0; i < 1000; ++i)
        books.push_back(i);
    auto other = books;
    std::reverse(other.begin(), other.end());
    check(books, other, true);
    std::swap(other[1], other[2]);
    check(books, other, false);
    return t.finish();
}
