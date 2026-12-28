#include <climits>
#include <cctype>
#include <string>
class Solution { public:
 int myAtoi(std::string str) {
  int i=0,n=static_cast<int>(str.size()); while(i<n&&str[i]==' ') ++i; int sign=1;
  if(i<n&&(str[i]=='+'||str[i]=='-')){ if(str[i]=='-') sign=-1; ++i; }
  long long value=0;
  while(i<n&&std::isdigit(static_cast<unsigned char>(str[i]))){ value=value*10+(str[i]-'0'); if(sign*value>INT_MAX) return INT_MAX; if(sign*value<INT_MIN) return INT_MIN; ++i; }
  return static_cast<int>(sign*value);
 }
};
