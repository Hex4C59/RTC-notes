#include "../submit/OF02.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);t.require(&Singleton::instance()==&Singleton::instance(),"same");return t.finish();}
