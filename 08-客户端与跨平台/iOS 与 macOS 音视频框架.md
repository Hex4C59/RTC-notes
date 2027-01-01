---
aliases: [iOS音视频, AVFoundation, VideoToolbox, AudioUnit, AVAudioSession, Metal]
tags: [client/concept, ios, macos, cross-platform]
domain: client
tracks: [client, player, rtc, live]
type: concept
status: growing
---

# iOS 与 macOS 音视频框架

> [!tip] 阅读提示
> **前置：** [[采集与渲染]]、[[硬解零拷贝与软硬解回退策略]]、[[响度标准 LUFS 与蓝牙音频模式切换]]。
> **初读：** 建立苹果端（iOS / macOS）音视频开发的全局地图——采集、音频会话、硬编硬解、渲染各自找哪个系统框架，以及和 Android 的一一对应关系。
> **深入：** 联调“来电/闹钟打断后没声音”“后台切回黑屏”“硬解输出不是预想像素格式”时再查避坑清单。

## 一句话说明

在 iOS / macOS 平台上，音视频底层开发主要围绕四个核心框架展开：**`AVFoundation`**（相机/麦克风采集与媒体会话）、**`AudioUnit` / `AVAudioSession`**（低延迟音频 I/O 与音频路由/打断管理）、**`VideoToolbox`**（硬件编解码）以及 **`Metal`**（GPU 渲染与滤镜），通过 **`CVPixelBuffer`** 实现高效的零拷贝串联。

## 先看平台对照表（Android ↔ iOS 一眼对应）

| 能力环节 | Android 常见框架 | iOS / macOS 常见框架 | 零拷贝核心数据对象 |
| --- | --- | --- | --- |
| **相机 / 麦克风采集** | `Camera2` / `AudioRecord` / `AAudio` | **`AVFoundation`**（`AVCaptureSession`） | `CMSampleBuffer` → `CVPixelBuffer` |
| **音频路由与打断管理** | `AudioManager` / 音频焦点 | **`AVAudioSession`**（仅 iOS） | 类别（Category）+ 模式（Mode） |
| **低延迟音频 I/O（含系统 AEC）** | `Oboe` / `AAudio` / `OpenSL ES` | **`AudioUnit`**（如 `VoiceProcessingIO`） | `AudioBufferList` |
| **视频硬件编解码** | **`MediaCodec`** | **`VideoToolbox`**（`VTCompressionSession` / `VTDecompressionSession`） | `CVPixelBuffer` / `CMBlockBuffer` |
| **GPU 渲染与着色器** | `OpenGL ES` / `Vulkan` / `Surface` | **`Metal`**（`CAMetalLayer`） | `CVMetalTextureCache` |

## 核心机制：一条 iOS 视频采集→编码→渲染链路

```mermaid
flowchart LR
    A["AVCaptureSession<br/>相机采集"] -->|"CVPixelBuffer<br/>(常为 NV12)"| B["Metal / CVMetalTextureCache<br/>预览渲染 & 滤镜"]
    A -->|"CVPixelBuffer<br/>(零拷贝)"| C["VideoToolbox<br/>硬件编码 H.264/HEVC"]
    C -->|"CMSampleBuffer (AVCC)"| D["RTP / RTMP / 录制"]
    E["VoiceProcessingIO AudioUnit<br/>(带系统回声消除)"] -->|"PCM"| F["Opus / AAC 编码"]
```

### 1. `AVAudioSession`：iOS 音频最容易踩坑的总开关
它告诉系统“你这个 App 现在要干什么”：
- **只看直播/点播（不需要麦克风）**：用 `AVAudioSessionCategoryPlayback`（走 A2DP 高音质，不降蓝牙音质！）；
- **双向 RTC 通话/上麦**：用 `AVAudioSessionCategoryPlayAndRecord` + `VoiceChat` 模式（可启用系统级 AEC 与蓝牙 HFP 路由）；
- **打断监听（Interruption）**：来电、闹钟、Siri 会抢占音频会话；必须监听 `AVAudioSessionInterruptionNotification`，在打断结束后重新激活会话并重启 `AudioUnit`。

### 2. `VideoToolbox`：硬件编解码的两个关键习惯
- **异步回调线程**：`VTDecompressionSession` 解码输出发生在系统回调线程，务必注意与播放器/UI 生命周期解耦（退出销毁前先完成排空或用状态标志拦截晚到回调）。
- **码流格式是 `AVCC`（4 字节长度头）而非 `Annex-B`（`00 00 00 01`）**：发给 RTP（[[H264 RTP 负载格式]]）或裸流解码器前，必须做格式转换并提取 `SPS/PPS`（见 [[直播录制与转封装 FLV、MP4 与 TS]]）。

### 3. `Metal` + `CVMetalTextureCache`（零拷贝渲染）
- 不要把 `CVPixelBuffer` `LockBaseAddress` 拷贝成 CPU 数组再上传！
- 通过 `CVMetalTextureCacheCreateTextureFromImage` 直接把 `CVPixelBuffer` 的 `Y` 和 `UV` 平面映射为两张 `MTLTexture`，在 Fragment Shader 里按正确的 `Range` 与 `BT.601/709` 矩阵转 RGB 上屏（见 [[YUV 转 RGB 着色器与偏色坑]]）。

## 工程要点与避坑清单

1. **后台限制**：iOS 普通 App 切后台后不能继续采集摄像头，GPU（Metal）提交命令也会被系统拒绝——必须在 `didEnterBackground` 时停止提交渲染并暂停采集，防止进程被系统直接杀掉。
2. **像素格式别写死**：`AVCaptureVideoDataOutput` 和 `VideoToolbox` 最常见的是 `NV12`（`kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange` 或 `FullRange`），创建时务必显式指定并同时读取实际 `Range` 元数据。
3. **系统 `VoiceProcessingIO` vs 自研 3A**：苹果的 `VoiceProcessingIO` 自带回声消除，对 iPhone 本机硬件调校极好；若接入自研 WebRTC APM，需避免**双重 AEC** 互相把声音削弱。
4. **注意 macOS 差异**：macOS 没有 `AVAudioSession`（设备选择通过 CoreAudio `AudioObjectPropertyAddress` 管理），其他框架（`AVFoundation`、`VideoToolbox`、`Metal`）基本通用。

## 常见误区与故障表现

- **误区 1：“iOS 上观众进直播间也配 `PlayAndRecord` 比较省事”** → 这会直接触发蓝牙耳机切到 HFP 低音质模式，还可能让用户觉得你在偷偷开麦克风（见 [[响度标准 LUFS 与蓝牙音频模式切换]]）。
- **故障表现：接完一个电话回到 App，通话再也没有声音** → 没监听 `AVAudioSession` 打断结束通知，或没重新激活音频会话与 `AudioUnit`。
- **故障表现：VideoToolbox 解出画面后发给远端黑屏** → 误把 `AVCC`（长度前缀）当成 `Annex-B` 起始码解析，或漏取 `CMFormatDescription` 里的 `SPS/PPS`。

## 观测与验证

- 真机调试重点确认 4 件事（模拟器无真实相机硬件且硬解行为与真机不同）：
  1. 来电打断 → 挂断返回后声音是否自动恢复；
  2. 蓝牙耳机连接 / 断开切换时的音质与 AEC 延迟收敛；
  3. 退后台 → 切回前台是否触发 Metal 崩溃或画面黑屏；
  4. Xcode Instruments 检查 `CVPixelBuffer` 池是否存在持续泄漏。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[08-客户端与跨平台/YUV 转 RGB 着色器与偏色坑]]（概念主链）
- **下一篇：** [[06-RTC实时通信/服务端与转发/SFU]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/14 RTC 终端设备与生命周期]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/14 RTC 终端设备与生命周期|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

- 上游：[[采集与渲染]]、[[硬解零拷贝与软硬解回退策略]]、[[音频路由与设备热插拔]]
- 同层：[[YUV 转 RGB 着色器与偏色坑]]、[[视频预处理与硬件渲染管线]]
- 下游：[[Native WebRTC 线程模型]]、[[响度标准 LUFS 与蓝牙音频模式切换]]

## 参考资料

- Apple Developer Documentation：`AVFoundation`、`AVAudioSession`、`VideoToolbox`、`Metal`、`CVMetalTextureCache`
- WebRTC `sdk/objc/` 平台适配源码（以实际使用分支为准）
