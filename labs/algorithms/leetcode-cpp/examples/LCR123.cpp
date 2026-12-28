#include "../common/list.hpp"
#include "../submit/LCR123.hpp"
#include <iostream>

int main() {

    ListNode third(8);
    ListNode second(3, &third);
    ListNode first(4, &second);
    for (int value : Solution().reverseBookList(&first))
        std::cout << value << '\n';
}
