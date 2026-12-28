#include <cstddef>
#include <vector>
class ByteRingBuffer { std::vector<unsigned char> data; std::size_t head=0,tail=0,size=0; public: explicit ByteRingBuffer(std::size_t capacity):data(capacity){} std::size_t readable()const{return size;} std::size_t writable()const{return data.size()-size;} bool push(unsigned char v){if(data.empty()||size==data.size())return false;data[tail]=v;tail=(tail+1)%data.size();++size;return true;} bool pop(unsigned char& v){if(size==0)return false;v=data[head];head=(head+1)%data.size();--size;return true;} };
