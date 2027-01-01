---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---

# ENG01 · 固定容量字节环形缓冲区

简单 · 自编题 · 难度为教学估计 · 自编练习

## 先读问题

实现固定容量的字节环形缓冲区，支持写入和读取，满时拒绝写入，空时读不到数据。

**数据范围**　容量固定，读写顺序先进先出，不能覆盖尚未读取的数据。

**自己手算**　容量 2 写入 7、8 后先读到 7。

## 独立思考

需要三个状态量：头位置、尾位置、当前大小。两个下标到末尾后回到 0。

```algo-demo
ENG01
```

先在纸上写出结果，再打开[空白练习](../../../../labs/algorithms/leetcode-cpp/practice/ENG01.hpp)。每次只看一条提示，试着写下一步。

> [!hint]- 提示一　先观察什么
> 判断满或空

> [!hint]- 提示二　上一步能留下什么
> 写入 tail 并推进

> [!hint]- 提示三　下一步怎么改
> 读取 head 并推进

> [!answer]- 先核对思路和手算结果
> **先备知识**　[[慢观众的画面为什么越来越晚]]。
>
> **从头算一遍**
>
> 移动数组元素的线性队列会产生 O(n) 搬移。
>
> **找出可以省掉的工作**
>
> 头尾下标只前进一个位置并取模，所有元素保持先进先出。
>
> **一轮一轮地看**
>
> | 容量 2 | 写 7 tail 回 1 | 写 8 tail 回 0 | 读出 head 位置 7 |
> |---|---|---|---|
>
> **为什么能得到答案**
>
> size 区分空和满，取模保证下标始终在数组范围。
>
> **耗时和占用**
>
> 每次操作 O(1)，空间 O(capacity)。

> [!info]- 把手算写成 C++17
> **变量与参数**
>
> - data 存字节
> - head 下一个读取位置
> - tail 下一个写入位置
> - size 已存数量
>
> **先写骨架**
>
> 先写最小输入、最大输入和一个重复值，再按变量含义逐轮核对边界。
>
> **逐行核对关键动作**
>
> 1. 检查满
> 2. 写入并推进
> 3. 检查空
> 4. 读取并推进

> [!answer]- 手写接口　查看完整代码
> ```cpp
> #include <cstddef>
> #include <vector>
> class ByteRingBuffer { std::vector<unsigned char> data; std::size_t head=0,tail=0,size=0; public: explicit ByteRingBuffer(std::size_t capacity):data(capacity){} std::size_t readable()const{return size;} std::size_t writable()const{return data.size()-size;} bool push(unsigned char v){if(data.empty()||size==data.size())return false;data[tail]=v;tail=(tail+1)%data.size();++size;return true;} bool pop(unsigned char& v){if(size==0)return false;v=data[head];head=(head+1)%data.size();--size;return true;} };
> ```
>
> [源码](../../../../labs/algorithms/leetcode-cpp/submit/ENG01.hpp)

> [!answer]- 本地完整程序和预期输出
> 把下面整段存为一个 .cpp 文件。也可直接编译仓库中的[示例](../../../../labs/algorithms/leetcode-cpp/examples/ENG01.cpp)，它引用上面同一份实现。
>
> ```cpp
> #include <cstddef>
> #include <vector>
> class ByteRingBuffer { std::vector<unsigned char> data; std::size_t head=0,tail=0,size=0; public: explicit ByteRingBuffer(std::size_t capacity):data(capacity){} std::size_t readable()const{return size;} std::size_t writable()const{return data.size()-size;} bool push(unsigned char v){if(data.empty()||size==data.size())return false;data[tail]=v;tail=(tail+1)%data.size();++size;return true;} bool pop(unsigned char& v){if(size==0)return false;v=data[head];head=(head+1)%data.size();--size;return true;} };
> #include <iostream>
> int main(){ByteRingBuffer b(2);b.push(7);b.push(8);unsigned char x=0;b.pop(x);std::cout<<int(x)<<"\n";}
> ```
>
> 程序应输出以下内容。
>
> ```text
> 7
> ```
>
> 在知识库根目录执行 `python -B labs/algorithms/leetcode-cpp/check.py ENG01` 运行示例与[独立测试](../../../../labs/algorithms/leetcode-cpp/tests/ENG01.cpp)。

> [!answer]- 复盘　先找出错的那一行
> **错法**　只用 head==tail 判断空满会混淆两种状态。
>
> 增加 size 或保留一个空槽。
>
> **写完按顺序自测**
>
> 容量 0、写满、读空、绕回、交替读写
>
> **面试开场，约 30 秒**
>
> 我用 head、tail、size 明确表示所有权，避免搬移和空满歧义。
>
> **追问一　如果允许覆盖旧数据怎么办？**
>
> 写满时推进 head 丢弃最旧字节，并明确丢弃计数。
>
> **追问二　画两个槽位**
>
> 标记 head/tail 模拟绕回 检查 FIFO
>
> **合上重写**　先用题面示例手算一轮，再补空输入和极值测试。
>
> 卡住先回看 [[慢观众的画面为什么越来越晚]]。

## 换个条件再试

先写最小输入、最大输入和一个重复值，再按变量含义逐轮核对边界。

> [!hint]- 变式提示一
> 先用题面示例手算一轮，再补空输入和极值测试。

> [!hint]- 变式提示二
> 先用题面示例手算一轮，再补空输入和极值测试。

> [!answer]- 变式解答
> 先用题面示例手算一轮，再补空输入和极值测试。

## 继续练习

[[C++ 手撕算法学习入口|返回学习入口]] · [[10-课程/README|课程目录]]
