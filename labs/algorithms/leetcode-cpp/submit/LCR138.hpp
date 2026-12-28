#include <cctype>
#include <string>
class Solution { public:
 bool validNumber(std::string s) {
  int i=0,n=static_cast<int>(s.size()); while(i<n&&s[i]==' ') ++i; if(i==n) return false;
  if(s[i]=='+'||s[i]=='-') ++i;
  bool digit=false,dot=false,exp=false,expDigit=true;
  for(;i<n;++i){ char c=s[i];
   if(std::isdigit(static_cast<unsigned char>(c))){ digit=true; if(exp) expDigit=true; }
   else if(c=='.'&&!dot&&!exp) dot=true;
   else if((c=='e'||c=='E')&&!exp&&digit){ exp=true; expDigit=false; if(i+1<n&&(s[i+1]=='+'||s[i+1]=='-')) ++i; }
   else if(c==' ') { while(i<n&&s[i]==' ') ++i; return i==n&&digit&&expDigit; }
   else return false;
  }
  return digit&&expDigit;
 }
};
