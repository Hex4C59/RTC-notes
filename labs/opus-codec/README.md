# 本地 Opus 对照程序

教程：`11-工程实验/Opus 编解码、PLC 与带内 FEC 实验.md`。

已配置开发库时，在知识库根目录运行 `python3 labs/opus-codec/run_lab.py`。需要 Python 3.9+、C 编译器、pkg-config 和 Opus 开发库；实际验证为 libopus 1.6.1。默认新建临时输出，指定 `--output` 时拒绝已有目录。`--loss-index` 可改变单个缺失位置。

Windows PowerShell 用 `python -B labs/opus-codec/run_lab.py --root "$root" --output "$work/main"`，然后用 `python -B labs/opus-codec/check.py "$work/main"` 验收。变量创建和 Linux 独立构建见教程。复制代码时保留相邻的 `labs/media-file`。可选 `--bitrate 16000` 或 `--decode-source off`，每次用新目录。静态库模式下 `pkg_config_version` 为空，实际版本看 `runtime_version`。

`opus_roundtrip.c` 接受原始 s16le 输入，持续编码，再用独立解码器比较正常、PLC 和后续包 FEC 请求。输入最多 20 秒，必须包含整帧，并为缺失位置保留一个后续包。它不发送 RTP、不驱动设备、不执行实时接收调度。

`samples/report.json` 与 `frames.csv` 是 2026-10-13 实际结果，已去除本机目录与实际构建路径；不是所有环境的固定预期。样本中的源码摘要用于核对实现，不替代其他版本验证。FEC 存在性与返回样本数分开记录。
