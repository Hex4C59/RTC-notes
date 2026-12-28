---
tags: [rtc/learning, rtc/interview]
type: learning-guide
status: growing
---

# Q14-08 OpenGL 上传像素

**面试官通常会怎么问**　把 3 列 2 行的黑白图上传到 OpenGL ES，每个像素 1 字节，六个像素连续摆放。第一行正确，第二行从第二个像素开始，为什么？如果两行恰好对调又该查什么？

> [!answer]- 30 秒口述
> 先看上传时按多少字节对齐。实际一行 3 字节，若接口按 4 字节找下一行，就会跳过第二行的第一个像素。把上传对齐改为 1 并核对行长。若两行内容都完整却上下颠倒，查图像原点、采样坐标和读回方向。

> [!example]- 从例子看原理
> 相机图的上排是 10、20、30，下排是 130、140、150。把它们依次放进内存，再额外放入两个已知字节 240、0，供错误实验安全读取。显卡上供绘制时读取的图像叫纹理。若从第 0、4 个字节开始取两行，第二行就成了 140、150、240。
>
> 本例用 OpenGL ES 3，单个 8 位红色分量保存亮度，上传普通内存。未改动时 `GL_UNPACK_ALIGNMENT` 为 4。对本例而言，每行所需的 3 字节向上补到对齐倍数得到 4。设置 `glPixelStorei(GL_UNPACK_ALIGNMENT, 1)` 后起点间隔才是 3。`GL_UNPACK_ROW_LENGTH` 按像素计，0 时按上传宽度。实际跨行有填充时要一起算，无法描述就逐行整理。读回内存另用 `PACK` 参数。
>
> **容易答错的地方**　“行距一律设成宽度”忽略了像素大小和行尾填充。“把上传对齐永远设成 1”也无法处理任意有间隔的行。状态还会影响后续上传，使用后按调用者约定还原。
>
> **考察点**　能根据内存布局算出每行起点，把行对齐、上下方向与颜色转换三个问题分开。
>
> [Khronos OpenGL ES 3 · glPixelStorei](https://registry.khronos.org/OpenGL-Refpages/es3.0/html/glPixelStorei.xhtml) · [Khronos OpenGL ES 3 · glTexImage2D](https://registry.khronos.org/OpenGL-Refpages/es3.0/html/glTexImage2D.xhtml) · [Khronos OpenGL ES 3 · glTexSubImage2D](https://registry.khronos.org/OpenGL-Refpages/es3.0/html/glTexSubImage2D.xhtml) · [Khronos OpenGL ES 3 · glReadPixels](https://registry.khronos.org/OpenGL-Refpages/es3.0/html/glReadPixels.xhtml)

> [!experiment]- 动手验证
> 跑 [[画面交给窗口之后#B 让 OpenGL ES 在内存中画并读回|六像素实验]]。记录 `safe`、`pad`、`invert` 再 `safe` 各有几个像素不同。按本例顺序应是 0、3、6、0。这个对照使用离屏图像，两个故障一次只改一个条件。

> [!question]- 追问 1　每个像素改成 3 字节 RGB，宽 3 且行间没填充，默认对齐时相差多少？
> 真实行长 9 字节，按 4 对齐得到 12，偏 3 字节。若生产者本来每行补到 12，默认状态反而可以匹配。

> [!question]- 追问 2　同尺寸视频每帧都要重新分配纹理吗？
> 通常可以先分配一次，再用 `glTexSubImage2D` 更新已分配范围。尺寸、格式改了先重配。使用上传缓冲对象时，指针参数会表示缓冲内偏移，和普通地址用法不同。

> [!question]- 追问 3　播放彩色片偏绿怎么查？
> 先用黑白编号图排除行距和方向，再用不同颜色的测试块看色度平面是否取反、采样大小和颜色转换是否匹配。先切回已验证的转换路径，再测试奇数裁剪位置与带填充行。

## 换个条件独立答

源图每行实际相隔 8 字节，只取左侧 3 个单字节像素。把对齐设成 1，行长仍为默认值，第二行会读对吗？

> [!answer]- 参考答案与掌握标准
> 不会，第二行会从偏移 3 开始。若图可按单字节像素解释，ES 3 可设行长为 8 像素、对齐为 1 并只上传 3 列，或者先逐行复制成紧密排列。
>
> **能独立答清**　会算上排和下排的首地址，能预测两种错误的读回值，并知道行长的单位。
>
> **答错回看**　[[Qt 窗口和 OpenGL 画面#画到一块内存和看到图之间还有哪些动作|画到一块内存和看到图之间还有哪些动作]] · [[画面交给窗口之后#B 让 OpenGL ES 在内存中画并读回|B 让 OpenGL ES 在内存中画并读回]]

## 复习位置

服务端 P2 · 音视频与 RTC P0 · Go 后台 P2 · 桌面与移动 P0

[[14 Android、Windows、Qt 与跨平台音视频开发 选题|第 14 类]] · [[技术面试题库|题库首页]] · [[面试错题记录模板|记录错因]]
