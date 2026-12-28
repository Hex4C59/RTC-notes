class Solution { public:
 int iceBreakingGame(int num, int target) {
  int survivor=0;
  for(int size=2;size<=num;++size) survivor=(survivor+target)%size;
  return survivor;
 }
};
