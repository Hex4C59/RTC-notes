#include <string>
class Solution { public:
 int digitOneInNumber(int num) {
  long long factor=1, answer=0;
  while(factor<=num){ long long high=num/(factor*10), cur=(num/factor)%10, low=num%factor;
   if(cur==0) answer+=(high*factor); else if(cur==1) answer+=high*factor+low+1; else answer+=(high+1)*factor;
   factor*=10;
  }
  return static_cast<int>(answer);
 }
};
