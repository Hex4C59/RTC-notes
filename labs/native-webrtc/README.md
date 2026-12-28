# Native WebRTC 学习运行脚本

`run_study.py` 按固定提交准备 macOS arm64 Debug 环境，构建两个官方测试程序，并检查 3 项线程测试与 5 项 Unified Plan PeerConnection 测试。完整讲解见 [[11-工程实验/Native WebRTC 固定源码与线程测试入口]] 和 [[11-工程实验/Native PeerConnection 双端媒体与状态验证]]。

固定版本：

- WebRTC：`9639bc0eecccaae35eeb43f16c3ce3118262a7e0`
- depot_tools：`2fd34a8813b6f34336aad40976cc4223768177f8`

从知识库根目录执行；`--root` 必须指向知识库之外的独立目录。脚本使用 Python 3.9 或更高版本，depot_tools 所需的 Python 由其固定工具包准备。

```sh
python3 labs/native-webrtc/run_study.py sync --root "$HOME/rtc-native-study" --jobs 4
python3 labs/native-webrtc/run_study.py bootstrap --root "$HOME/rtc-native-study"
python3 labs/native-webrtc/run_study.py hooks --root "$HOME/rtc-native-study"
python3 labs/native-webrtc/run_study.py configure --root "$HOME/rtc-native-study"
python3 labs/native-webrtc/run_study.py build --root "$HOME/rtc-native-study" --jobs 4
python3 labs/native-webrtc/run_study.py test --root "$HOME/rtc-native-study"
```

也可以用 `all` 按同样顺序执行。需要借用 macOS 已配置的系统 HTTP/HTTPS 代理时，在相应命令后加 `--use-system-proxy`；设置只传给本次子进程，不写入全局配置，也不打印代理地址。

| 阶段 | 完成什么 |
| --- | --- |
| `sync` | 取两个固定提交，并同步 DEPS，暂不执行 hooks |
| `bootstrap` | 运行固定工具的 `ensure_bootstrap`，准备 GN/Ninja 包装程序的运行环境 |
| `hooks` | 运行源码规定的工具链、资源与环境准备 |
| `configure` | 生成 `out/rtc-study`，确认两个测试目标的输出 |
| `build` | 用本地 Ninja 按指定并行数编译两个目标 |
| `test` | 列出测试、执行筛选、检查 XML、生成 `summary.json` |

如果已有目录的提交不同、主源码有已跟踪修改或 `.gclient` 与本实验不同，脚本停止；不会强制切换或清除修改。GN 参数改变后，先重新执行 `configure` 和 `build`。脚本不自动升级源码或工具。

日志保存在 `--root` 下的 `logs/study-时间/`。失败时查看该阶段的完整日志，修复后重跑这一阶段。第一次运行会下载较多依赖和测试资源；部分工具准备期间没有持续输出，结合进程和文件变化判断状态。

测试阶段必须实际运行全部所选名称，不能失败或跳过。测试列表命令的运行上限为 60 秒，每组所选测试程序的运行上限为 180 秒；超时视为失败。这些是本脚本的检查上限，不是 WebRTC 默认连接或媒体超时。

PeerConnection 测试执行 Native WebRTC 媒体处理，并使用模拟媒体源、内部信令与模拟 socket 网络。通过它们不能证明摄像头、麦克风、真实设备播放、公网 NAT、应用界面或完整业务关闭流程通过。不会由这 8 项结果推断 WebRTC 全部测试通过。

本次实际运行条件与结果见 [[12-验证记录/2026-10-13 Native WebRTC 构建与运行记录]]。

继续用自己的C++代码改变媒体方向，见 [[11-工程实验/Native 视频方向与独立修改练习]]。`run_practice.py`临时插入指定用例并在通常退出路径恢复源码与基线构建，支持`--cases`传入自己的复制文件；不清除已有用户修改。
