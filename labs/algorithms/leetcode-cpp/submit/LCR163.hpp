#include <string>
class Solution { public:
 int findKthNumber(int k) {
  long long index=k, digits=1, count=9, start=1;
  while(index>digits*count){ index-=digits*count; ++digits; count*=10; start*=10; }
  long long number=start+(index-1)/digits;
  int offset=static_cast<int>((index-1)%digits);
  return std::to_string(number)[offset]-'0';
 }
};
