#include "../submit/208.hpp"
#include <iostream>

int main() {

    Trie dictionary;
    dictionary.insert("cat");
    std::cout << std::boolalpha << dictionary.search("ca") << '\n';
    std::cout << dictionary.startsWith("ca") << '\n';
    dictionary.insert("ca");
    std::cout << dictionary.search("ca") << '\n';
}
