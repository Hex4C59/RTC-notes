#include <string>
#include <vector>
class Solution { public:
 bool articleMatch(std::string s, std::string p) {
  int n=s.size(),m=p.size(); std::vector<std::vector<char>> dp(n+1,std::vector<char>(m+1,false)); dp[0][0]=true;
  for(int j=2;j<=m;++j) if(p[j-1]=='*') dp[0][j]=dp[0][j-2];
  for(int i=1;i<=n;++i) for(int j=1;j<=m;++j){
   if(p[j-1]=='*'){ dp[i][j]=dp[i][j-2]; if(p[j-2]=='.'||p[j-2]==s[i-1]) dp[i][j]=dp[i][j]||dp[i-1][j]; }
   else if(p[j-1]=='.'||p[j-1]==s[i-1]) dp[i][j]=dp[i-1][j-1];
  }
  return dp[n][m];
 }
};
