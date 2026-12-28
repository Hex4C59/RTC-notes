# 信令、媒体布局与生命周期观察

这一组程序配合专题 02、05、06、14的讲义使用。先读案例中的参与者、数据方向与计算，再运行程序；报告只是某次运行证据，不自动表示已掌握知识或产品验收通过。

| 程序 | 实际处理 | 不在这次验证范围内 |
| --- | --- | --- |
| `index.html` + `browser_observe.js` | 浏览器描述交换、顺序错误、串行冲突处理；Canvas 视频经同页 WebRTC 接收；替换与停止源 | 物理摄像头/麦克风、系统中断、蓝牙、完整生产信令、跨设备公网 |
| `media_layout.py` | 固定数组、声道/字节/行跨度/平面地址、样本累积；可选真实 FFmpeg 重采样 | 设备实时回调、GPU 读写、真实语音质量、生产混音器 |
| `pcm/check.py` | 20 毫秒重新分块、尾部和连续时间 | 设备实时回调和线程开销 |
| `time_map.py` | 报告时间换算、提交截止、播放速度和存量模拟 | 实际输出、声音质量和同步精度 |
| `../rtc-models/lifecycle.py` | 同步事件模型中的旧结果、重复完成、停止与释放 | 实际线程竞态、平台异步取消、Native 关闭等待 |

在 Obsidian 中依次阅读：

- [[11-工程实验/SDP 逐行阅读与协商时序观察]]
- [[11-工程实验/媒体缓冲布局、分块与重采样观察]]
- [[11-工程实验/音画时间映射与播放计划推导]]
- [[11-工程实验/开始、切换、中断、恢复与挂断案例]]

## 打开浏览器观察页

在知识库根目录启动只绑定回环接口的静态服务：

```sh
python3 -m http.server 8092 --bind 127.0.0.1
```

浏览器访问 `http://127.0.0.1:8092/labs/rtc-basics/`，点击运行，再保存 JSON。端口占用时换端口；完成后在服务终端按 `Ctrl+C`。

页面无需摄像头、麦克风权限。它使用 Canvas `captureStream()`、`requestVideoFrameCallback()` 和 WebRTC，先后观察红色、蓝色合成源。运行期间不要同时打开多个观察过程。JSON 中的 `version` 是 User-Agent 字符串；它可能包含兼容性伪装，不能拿其中的系统/架构字段当成实测环境。自行另外记录浏览器准确版本。

`exchange` 对应逐步协商表，`collision` 是固定角色的串行安排，不是完整 Perfect Negotiation。`errors` 保存特定错误场景；`media` 保存源替换、远端颜色与关闭结果；`cleanup` 在 `finally` 清理后记录本次创建对象的状态。发生错误时页面显示错误，程序仍进入清理，但不生成成功报告。

保存的 SDP 移除了候选、地址、ICE 凭据、证书指纹及源标识，仅用于阅读。含 `<redacted>` 等占位的 SDP 无法用于实际连接。源代码实际交换的是运行期间生成的描述，并未用公开样本建立连接。

## 运行媒体布局与可选重采样

Python 3.9 及以上即可运行布局部分，无需第三方包：

```sh
python3 labs/rtc-basics/media_layout.py
python3 labs/rtc-models/lifecycle.py
```

安装了 FFmpeg 时继续：

```sh
ffmpeg -version
python3 labs/rtc-basics/media_layout.py --resample
```

`--resample` 创建新的临时输出目录，报告显示实际路径。追加 `--output NEW_DIRECTORY` 可指定一个尚不存在的目录；已有目录会被拒绝，不覆盖文件。程序保留四个 WAV、输入/输出 s16le 和报告，供自行检查；它不主动播放音频。

合成信号长1秒，48 kHz，包含1 kHz与12 kHz分量。程序比较只改标签、直接每三个样本取一个、FFmpeg `aresample=16000` 三种处理。指定频率的投影幅度用于观察本例混叠，不能替代完整谱分析或主观音质评测。列表累积与硬截断混音只是教学计算，不能当作实时回调实现。

## 已保存的示例

`samples/` 保存2026-10-13的实际/模型输出：

- `browser-observations.json`：Chrome 155.0.8059.40，包含验证工具补记的准确版本。
- `offer-redacted.sdp.txt`、`answer-redacted.sdp.txt`：上述观察中的脱敏文本。
- `media-layout.json`：确定数组与复制结果。
- `resampling.json`：FFmpeg 8.1真实运行结果；输出目录替换成 `<output>`，保留命令参数与数值。
- `lifecycle-model.json`：同步模型结果。
- `manifest.json`：日期、范围、环境与程序/样本的 SHA-256。

运行环境和证据范围见 [[12-验证记录/2026-10-13 信令、媒体布局与生命周期补充验证记录]]。样本能帮助核对，不代替自己的版本、输入、命令、失败阶段和实际观察记录。
