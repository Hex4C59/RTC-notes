---
tags: [rtc/learning, rtc/tutorial, rtc/project, rtc/cpp, rtc/qt]
type: learning-guide
status: growing
---

# LumenPlay 源码第一课，Qt 播放、队列与区间导出

LumenPlay 是桌面播放器和区间导出工具。它把 Qt 界面、FFmpeg 读取与解码、音频输出、OpenGL 画面、播放队列和导出任务连在一起。

## 源码入口

1. `src/main.cpp`
2. `src/ui/mainwid.cpp`
3. `src/playback/videoctl.cpp`、`videoctl_stream.cpp`、`videoctl_video.cpp`、`videoctl_audio.cpp`
4. `src/playback/queues.cpp`、`decoder.cpp`
5. `src/media/mediainput.cpp`、`clipexport.cpp`、`mp4writer.cpp`
6. `tests/tst_regression.cpp`、`tst_exportsafety.cpp` 和 `desktopcheck.cpp`

## 一、从界面动作找到播放控制

用户双击文件或拖动时间轴，界面层产生动作。`MainWid` 和控件负责收集输入，播放控制对象负责把动作转成打开、暂停、跳转、停止和导出请求。

```text
Qt 事件
  ↓
界面控件和 MainWid
  ↓
播放控制对象
  ├── 读取与解码
  ├── 音频输出
  ├── 视频帧队列
  └── 播放时钟
```

界面线程不应直接承担长时间解码或阻塞文件读。它只接收状态和画面更新。

## 二、播放队列和主时钟

`queues.cpp` 管理等待解码、等待显示和音频相关的数据。`videoctl_clock.cpp` 负责把媒体时间和本地播放时间联系起来。

一个画面是否应该现在显示，至少要看三件事。

- 画面的 PTS 换算后是什么时间。
- 当前主时钟走到哪里。
- 画面是否已经晚到超过允许的等待范围。

平均帧率正常不能证明没有卡顿。应同时记录首次交付时间、相邻帧最大间隔、队列长度和仍未交付的任务。

## 三、解码器的输入和输出

`decoder.cpp` 处理压缩包输入和解码帧输出。读取到文件尾时，解码器内部可能仍然保留可输出帧，所以需要发送排空信号并继续取输出，不能看到输入结束就立刻销毁解码器。

发生跳转时，旧任务的结果不能继续交给窗口。播放控制必须让旧代次失效，再清理队列、重新定位并建立新的解码上下文。

## 四、区间导出的独立链路

`clipexport.cpp` 和 `mp4writer.cpp` 处理区间读取、解码、重新编码和写入。导出使用显示时间范围，用户输入的入点包含，出点不包含。

导出验收不能只看程序退出码。至少要核对：

- 输出文件是否存在。
- 首帧和末帧编号是否符合区间。
- 视频帧数量是否正确。
- 音频是否存在且时长符合预期。
- 输出容器是否能被独立工具读取。

## 对应测试

- `tests/tst_regression.cpp` 覆盖基本播放和素材行为。
- `tests/tst_exportsafety.cpp` 覆盖已存在输出、不合法区间和失败清理。
- `tests/desktopcheck.cpp` 验证真实 Qt 窗口、OpenGL 帧交换和音频提交。

## 独立练习

1. 找到时间轴跳转入口，指出旧任务在哪里失效。
2. 找到文件尾排空逻辑，解释为什么还要继续取帧。
3. 让副本中的导出区间少包含一帧，运行测试并记录失败断言。
4. 为“视频可播放但导出音频缺失”列出两条不同观测。

下一步回到 [[10-课程/岗位与面试/岗位实战/下一阶段技术优化路线|下一阶段技术优化路线]]，阅读 remote-desktop 的帧所有权和线程交接。
