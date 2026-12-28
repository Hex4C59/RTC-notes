#include "../submit/211.hpp"
#include <iostream>

int main() {

    WordDictionary dict;
    dict.addWord("car");
    dict.addWord("dog");
    std::cout << std::boolalpha << dict.search(".og") << '\n';
    std::cout << dict.search("c.") << '\n';
}
