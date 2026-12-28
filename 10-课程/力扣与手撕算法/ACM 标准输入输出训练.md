---
type: learning-guide
tags: [rtc/learning, cpp/algorithms]
status: growing
---
# ACM 标准输入输出训练

力扣函数题把输入包装好了，ACM 模式要求自己完成 `main`、读取、输出和资源释放。

## 训练顺序

1. 读入一个整数和数组，输出空格分隔结果。
2. 读入多组测试，先读 `T`，每组重新创建容器。
3. 读取整行字符串，处理整数后的换行。
4. 创建链表和二叉树，处理后释放节点。
5. 检查输入失败、空输入、最后换行和多个测试之间的状态。

```cpp
#include <iostream>
#include <vector>
int main(){std::ios::sync_with_stdio(false);std::cin.tie(nullptr);int t=0;if(!(std::cin>>t))return 0;while(t--){int n=0;std::cin>>n;std::vector<int>a(n);for(int&v:a)std::cin>>v;std::cout<<"\n";}}
```

练习把 [[ENG01 固定容量字节环形缓冲区]] 改成 ACM 程序，输入操作后输出读取字节。
