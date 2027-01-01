---
tags: [rtc/learning, rtc/practice]
type: learning-guide
status: growing
---

# C 程序阅读与 FFmpeg 构建准备

同事给你一段程序。它打印图像宽度 320，又说“内存已释放”。如果把“释放”那一行挪到“打印宽度”之前，还能相信这个宽度吗？

> [!answer]- 先想象这个对象住在哪里
> 打印前，程序得去对象占用的内存读宽度。释放后这块内存可以另作他用，再读就不符合 C 的规则，即使碰巧打印 320 也不能说明是对的。不要运行这个错误版本。接下来只运行带完整检查的版本。

> [!tip] 阅读提示
> 先完成 [[11-工程实验/第一次使用终端与本地服务]] 和 [[准备编程工具]] 里的编译器检查。十分钟先看这张小图的对象和指针。下一次再按自己的系统准备 FFmpeg。

## 从一个真实对象开始

解码程序拿到一张图像时，需要保存宽、高、像素平面和行跨度。C用结构体把这些信息放在一个对象里，用指针引用该对象。下面先用只有宽、高的 `Frame` 学会读法，再回到FFmpeg的 `AVFrame`；它不是对FFmpeg真实结构体的替代定义。

源码：[objects.c](../labs/c-reading/objects.c)。关键几行如下：

```c
struct Frame { int width; int height; };
struct Frame *frame = NULL;
int ret = create_frame(&frame);
if (ret < 0) { fprintf(stderr, "allocation failed\n"); return 1; }
printf("width=%d height=%d\n", frame->width, frame->height);
free(frame);
frame = NULL;
```

`int` 是整数类型。`width`、`height` 是对象的两个成员。`struct Frame *frame` 声明一个指针变量，它保存对象的地址，而不是把整个对象放进变量里。初始 `NULL` 表示它暂时不指向有效对象，此时不能读取 `frame->width`。

## 地址、指针与两种成员访问

假设先在地址 100 放一张纸条，只用来记图像地址。程序调用 `create_frame` 后，在地址 800 得到了一块新空间，宽高存放在那里。用数字写一次成功路径。地址是假设的编号。

| 执行到哪里 | 100 处的指针 `frame` 里存什么 | 800 处的图像对象 |
|---|---|---|
| 调用前 | 空指针 `NULL` | 还没分配 |
| 函数刚分到空间 | 仍为空 | 函数用 `created` 指向它，填入 320 和 180 |
| `*out = created` | 地址 800 | 调用者现在能找到它 |
| `free(frame)` 后再把 `frame` 清空 | 空指针 | 已释放，不能再读 |

`&frame` 取得变量 `frame` 自己的地址。函数参数是 `struct Frame **out`，也就是“指向一个指针变量的指针”；函数通过 `*out = created` 把新对象地址写回调用方的 `frame`。这正是理解 `avformat_open_input(&input, ...)` 和 `av_frame_free(&frame)` 这类调用所需的读法。

| 写法 | 本例指什么 | 注意什么 |
| --- | --- | --- |
| `frame` | 保存对象地址的变量 | 不代表宽、高的数值 |
| `&frame` | 这个指针变量的地址 | 让函数可以修改调用方持有的地址 |
| `*out` | `out` 指向的调用方指针变量 | 左边赋值会修改调用方变量 |
| `frame->width` | 指针所引用对象的宽 | 前提是对象存在且仍有效 |
| `value.width` | 一个直接声明的结构体变量的宽 | `.` 用于对象，`->` 用于对象指针 |

`malloc(sizeof *created)` 申请足够容纳一个Frame的内存。`sizeof` 计算字节大小；`malloc` 可能失败，返回NULL。本例先检查，之后才填宽、高。`free(frame)` 释放内存；随后将调用方变量设NULL，避免它仍保存已失效地址。设NULL本身不会释放内存，也不会自动清除其他变量中复制出去的地址。

## 返回值与错误退出

`create_frame` 用0表示成功、-1表示分配失败，这是**本例自己约定的返回值**。调用方把结果存进 `ret`，检查 `ret < 0`，失败时打印错误并 `return 1` 退出。操作系统可以读取进程退出值；约定0成功，非0失败。

FFmpeg接口的负值还可能是 `AVERROR(EAGAIN)` 或 `AVERROR_EOF`。所以不能把这段最小程序中的“负数退出”机械搬到解码循环。回到解码实验时，要按接口区分暂时不能推进、输入结束、输出结束和其他错误。

`goto done` 是跳到程序里名为 `done:` 的位置。解码程序用它让多个失败分支共享清理；它不会自动释放对象。`av_frame_unref` 解除本次图像内容的引用，`av_frame_free` 释放可复用的frame对象，这是两个动作。

## 先构建不依赖FFmpeg的程序

在知识库根目录打开终端。Windows PowerShell 使用 MinGW 的 GCC。临时目录只建一次，保留这个窗口。

```powershell
gcc --version
$rtc_lab_dir = Join-Path $env:TEMP ("c-frame-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $rtc_lab_dir
gcc -std=c11 -Wall -Wextra -Werror labs/c-reading/objects.c -o "$rtc_lab_dir/objects.exe"
& "$rtc_lab_dir/objects.exe"
```

WSL 或 Linux 可以用 GCC，也可按下面的命令用 Clang。所有命令中的 `clang` 都能换成 `gcc`。macOS 使用 Apple Clang。

```sh
clang --version
```

原 macOS 记录为 Apple Clang **21.0.0**。没有编译器时，macOS可通过Apple提供的Xcode或Command Line Tools准备；有图形安装步骤时按系统提示完成，之后重查版本。不要把“未安装编译器”与“没有FFmpeg头文件”混为一谈。

建立临时输出目录并构建：

```sh
rtc_lab_dir=$(mktemp -d)
clang -std=c11 -Wall -Wextra -Werror \
  labs/c-reading/objects.c -o "$rtc_lab_dir/objects"
"$rtc_lab_dir/objects"
```

`rtc_lab_dir` 是这个终端中的变量，`$rtc_lab_dir` 读取它的值。双引号保护路径中的空格。`-o` 后面给出编译产物位置。代码里的反斜线表示这一条命令继续到下一行，必须是该行最后一个字符；不会使用续行时，把整个命令写在一行即可。

预期输出：

```text
width=320 height=180
released=1
```

把 `objects.c` 复制到你刚创建的临时目录，在副本中把 `created->width = 320` 改成 `created->width = 640`。这次把构建命令中的源码参数换为 `"$rtc_lab_dir/objects.c"`。重新构建并运行，应看到 640。只改源码而不重新构建，执行的仍是旧程序。运行的是临时目录里的可执行文件，源码是知识库里的 `.c` 文件。

## 准备FFmpeg头文件、库和查询工具

仅有能运行的 `ffmpeg` 命令不保证能编译调用FFmpeg的C程序。构建还需要头文件（供编译器检查声明）、库（供链接器解析函数）、匹配的动态库（供运行时加载）。`pkg-config` 帮助查询这套库的编译与链接参数。

### Windows 开发包

只想用命令生成图片，先看 [[FFmpeg 媒体生成、检查与解码实验]]。要让 C 或 C++ 直接调用库，本页在 64 位 Windows 用 MinGW GCC 16.2 和 FFmpeg 8.1.1 的共享库开发包复测。

1. 在 [FFmpeg 下载页](https://ffmpeg.org/download.html) 的 Windows 栏找到构建提供方。这里选 [Gyan 的 8.1.1 版本](https://github.com/GyanD/codexffmpeg/releases/tag/8.1.1)，在发布附件里找到 `ffmpeg-8.1.1-full_build-shared.zip`。文件名里的 `shared` 很重要。下载到自己的练习目录。它是第三方构建。只使用自己信任的来源。
2. 在 PowerShell 输入 `Get-FileHash -Algorithm SHA256`，加空格、文件完整路径并回车。路径有空格时加双引号。这串校验值应与发布附件相同。这个具体 ZIP 的值为 `4296b396bdfd5fbc3dfc75ab4c8703354a56963232d65c4182993543df2d2f45`。其他包不能套用。若不一致先停在这里，检查是否下载完整或选错文件。
3. 解压到新的练习目录。打开能同时看到 `bin`、`include`、`lib` 这三项的那一层，复制地址。下面第一行运行后粘贴它。只给当前窗口临时设置程序搜索路径。

```powershell
$ff = (Read-Host "解压后同时包含 bin、include、lib 的文件夹").Trim('"')
Test-Path "$ff/include/libavcodec/avcodec.h"
Test-Path "$ff/lib/libavcodec.dll.a"
Test-Path "$ff/bin/avcodec-62.dll"
$env:Path = "$ff/bin;$env:Path"
ffmpeg -version
ffprobe -version
gcc -std=c11 -Wall -Wextra -Werror labs/ffmpeg-decode/decode_video.c "-I$ff/include" "-L$ff/lib" -lavformat -lavcodec -lavutil -o "$rtc_lab_dir/decode_video.exe"
& "$rtc_lab_dir/decode_video.exe"
```

前三个检查应全部为 `True`。最后一行没有媒体文件参数，程序会打印 `usage` 用法并退出，说明已经能找到动态库。正式读文件时，要给文件名。出现“找不到 DLL”时先查 `bin` 是否在当前窗口的 `Path`，查开发包和编译器是否都是 64 位。不要从其他版本里单独抽一个 DLL 补进来。现在可以直接转到 [[FFmpeg 媒体生成、检查与解码实验]]。

### WSL 或 Linux 上已有开发库

Ubuntu 上需要 `gcc`、`g++`、`make`、`pkg-config` 和 FFmpeg 的开发包。若有安装权限，可先查询 `apt-cache policy ffmpeg libavformat-dev libavcodec-dev libavutil-dev`。按 [[准备编程工具#Ubuntu 或 WSL]] 的步骤选择需要的包。发行版自带版本不一定是 8.x。下面的接口与数字按实际使用的版本核对。

```sh
ffmpeg -version
pkg-config --modversion libavformat libavcodec libavutil
pkg-config --cflags --libs libavformat libavcodec libavutil
```

2026-10-13 的 macOS 记录使用 FFmpeg  **8.1**，库为libavformat **62.12.100**、libavcodec **62.28.100**、libavutil **60.26.100**。版本号来自实际命令，不是本文规定所有机器都用这组数。

macOS已有Homebrew、但没有这些包时，可以运行 `brew install ffmpeg pkgconf`；Homebrew会下载其当前公式对应版本及依赖，所以安装后必须重新记录上述输出，再核对本文的版本边界。还没有Homebrew的读者先按其官方安装说明准备，不在不理解来源的情况下复制第三方安装脚本。其他平台选其开发包与工具链，不通过手工复制macOS头文件或 `.dylib` 解决。

### Linux 上没有 8.x 开发库时

若只缺对应版本的开发库，可以在个人目录构建一套专供本地文件读取的静态库。这里的静态库会在链接时把所需代码放进程序。使用 Ubuntu 24.04 的 x86-64 环境，准备好 `gcc`、`g++`、`make`、`tar` 和 `xz`。在 Ubuntu 安装 `xz` 的包名为 `xz-utils`。在 WSL 用 Linux 终端和 Linux 主目录，避免空格及跨系统的权限问题。

先从 [FFmpeg 发行目录](https://ffmpeg.org/releases/) 取得 `ffmpeg-8.1.1.tar.xz`，按[官网的验证说明](https://ffmpeg.org/download.html#verify)核对所选发行包。下面的[构建脚本](../labs/ffmpeg-decode/build_reader.sh) 还会核对本课这份压缩包的 SHA-256 值。回到知识库根目录执行。输入路径时不用引号，给的是文件路径，保留压缩包原样。

```bash
read -r -p '压缩包在 Linux 中的完整路径 ' archive
work=$(mktemp -d "$HOME/rtc-reader.XXXXXX")
FF_ROOT="$work/sdk"
bash labs/ffmpeg-decode/build_reader.sh "$archive" "$FF_ROOT"
gcc -std=c11 -Wall -Wextra -Werror labs/ffmpeg-decode/decode_video.c -I"$FF_ROOT/include" -L"$FF_ROOT/lib" -lavformat -lavcodec -lswresample -lavutil -lm -pthread -o "$work/decode_video"
"$work/decode_video"
```

看到 `Reader libraries ready` 后再编译最后两行。最后应打印 `usage`。脚本在新建的 `sdk` 下解包、编译、安装，不需要管理员权限。失败时看第一条错误，复测换一个全新的 `work`。它只构建本课的读取库，不提供 `ffmpeg`、`ffprobe` 命令或 x264 编码器。命令行生成测试素材仍需要单独准备。后续含 `pkg-config` 的编译命令，若用这套库，改用上面的 `gcc` 命令和本次实验要用的 `-o` 输出位置。保留 `FF_ROOT`，播放器测试也可复用。

## 看懂真正的构建命令

下面针对已安装匹配库且 `pkg-config` 能找到它们的系统。上一步已手工指定目录的读者可以对照理解。

```sh
clang -std=c11 -Wall -Wextra -Werror \
  labs/ffmpeg-decode/decode_video.c -o "$rtc_lab_dir/decode_video" \
  $(pkg-config --cflags --libs libavformat libavcodec libavutil)
```

`$(...)` 先执行括号中的查询，再把结果作为编译器参数。例如查询给出 `-I...`，表示头文件目录；`-L...` 表示链接时搜索库的目录；`-lavcodec` 表示链接avcodec库。它们不是WebRTC码率配置。

| 错误阶段与例子 | 意味着什么 | 应检查什么 |
| --- | --- | --- |
| 找不到 `clang` | 编译器尚不可执行 | 编译器安装与版本检查 |
| 找不到 `pkg-config` 或package | 查询工具或库元数据缺失 | 是否安装开发包，查询是否成功 |
| `libavcodec/avcodec.h file not found` | 编译器没找到头文件 | `--cflags` 是否指向所选版本 |
| `undefined symbols` | 链接器没解析到函数 | `--libs`、库版本、架构是否一致 |
| 启动时动态库加载失败 | 构建产物运行时找不到所需库 | 所选库是否存在，产物是否移到另一机器 |
| `stage=open_input` | 程序已启动，但媒体打不开 | 输入路径、文件内容；不重装编译器 |

## 为什么 Windows 和 Linux 有两种打开输出文件的写法

要把像素写入文件，先约定“同名文件存在就报错”。本实验用 [lab_new_file](../labs/media-file/new_file.h) 把两种系统的做法放在一处，复制实验目录时一并保留 `labs/media-file`。在 Linux 用 C11 的 `wbx`。本轮 Windows 上一种使用旧版 msvcrt 的 MinGW 环境连新文件也返回错误码 22。Windows 路径改用 [_open 的 _O_CREAT 和 _O_EXCL](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/open-wopen?view=msvc-170) 同时创建并排除同名文件，再用 `_fdopen` 取得 C 的文件对象。第二步失败就关闭第一步拿到的文件描述符。

试把同一条带 `--yuv` 的命令执行两遍。第二遍要在写入前失败。核对最初文件的字节仍在。只先检查“文件在不在”再打开，两个进程可能都看见它还不存在。

## 自己解释一次

1. `frame = NULL` 后为什么不能马上读 `frame->width`？
2. 为什么传 `&frame`，不只传 `frame`？
3. `free` 后为什么即使打印出过20帧，也不能继续使用原来的像素地址？

> [!success]- 参考答案
> NULL没有指向有效对象。`&frame` 让函数可以写回调用方指针变量。释放后原对象生命周期结束，旧地址数值可能还在，但不再代表可以读取的数据；此前成功处理过帧不延长对象寿命。

## 阅读导航与参考

- 下一站：[[11-工程实验/FFmpeg 媒体生成、检查与解码实验]]
- 回看对象：[[AVPacket 与 AVFrame]] · [[FFmpeg 解码状态机]]
- [Clang用户手册](https://clang.llvm.org/docs/UsersManual.html)、[Apple Command Line Tools](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools)。
- [Homebrew安装](https://docs.brew.sh/Installation)、[FFmpeg公式](https://formulae.brew.sh/formula/ffmpeg)、[pkgconf公式](https://formulae.brew.sh/formula/pkgconf)。
- [FFmpeg 8.0 send/receive API](https://ffmpeg.org/doxygen/8.0/group__lavc__encdec.html)。本地运行使用8.1，升级后按对应头文件核对接口。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 涉及真实库的实验先核对各页固定版本与构建前置。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/13 RTC 媒体处理与 FFmpeg|13 RTC 媒体处理与 FFmpeg]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

