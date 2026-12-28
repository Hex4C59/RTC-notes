#include "../submit/OF05.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);Solution s;t.eq(s.replaceSpace("we are"),"we%20are","spaces");t.eq(s.replaceSpace(""),"","empty");return t.finish();}
