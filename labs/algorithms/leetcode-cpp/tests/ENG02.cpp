#include "../submit/ENG02.hpp"
#include "../common/check.hpp"
int main(int argc,char**argv){Checks t(argc,argv);CloseableBlockingQueue<int> q(1);t.require(q.push(4,std::chrono::milliseconds(2)),"push");t.require(*q.pop(std::chrono::milliseconds(2))==4,"pop");q.close();t.require(!q.push(5,std::chrono::milliseconds(2)),"closed push");t.require(!q.pop(std::chrono::milliseconds(2)).has_value(),"closed pop");return t.finish();}
