#include <algorithm>
#include <vector>
class Solution { public:
 bool checkDynasty(std::vector<int>& places) {
  std::sort(places.begin(), places.end());
  int zeros=0; while(zeros<static_cast<int>(places.size())&&places[zeros]==0) ++zeros;
  for(int i=zeros+1;i<static_cast<int>(places.size());++i) if(places[i]==places[i-1]) return false;
  return places.empty() || places.back()-places[zeros] < static_cast<int>(places.size());
 }
};
