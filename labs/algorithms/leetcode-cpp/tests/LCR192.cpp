#include "../submit/LCR192.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;t.eq(s.myAtoi("42"),42,"42");t.eq(s.myAtoi("   -42"),-42,"-42");t.eq(s.myAtoi("4193 with words"),4193,"prefix");t.eq(s.myAtoi("words and 987"),0,"words");t.eq(s.myAtoi("-91283472332"),INT_MIN,"low");t.eq(s.myAtoi("91283472332"),INT_MAX,"high");return t.finish();}
