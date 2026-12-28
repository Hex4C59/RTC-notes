# 浏览器真实记录与音画观察

[[11-工程实验/真实统计导出与远端显示故障排查]] 解释事件导出、统计窗口、暂停与恢复；[[11-工程实验/音画同步测试源与浏览器观察实验]] 解释闪光/短音、已知偏移和测量误差。

```sh
python3 labs/rtc-evidence/analyze.py labs/rtc-evidence/samples/player-pause.json
RTC_SYNC_WORK="$(mktemp -d)"
python3 labs/rtc-evidence/make_sync_media.py --out "$RTC_SYNC_WORK/zero"
python3 labs/rtc-evidence/make_sync_media.py --out "$RTC_SYNC_WORK/late" --audio-offset-ms 200
```

Python 3.9+ 及标准库。用 `python3 -B labs/rtc-evidence/test_analyze.py` 复核样本、缺字段、跨阶段、计数回退和同一音频事件不能重复匹配等情况。分析时用 `--whole-stage` 排除跨阶段窗口。选做的 [browser_check.cjs](browser_check.cjs) 还需要本机教学服务器、Node.js、playwright-core 和 Chrome，步骤见 [[从连接到解码的自动复测]]。

素材输出子目录必须尚不存在。分析器可加`--csv 新文件.csv`导出有效视频窗口，已有CSV会被拒绝覆盖。

`samples/`是2026-10-13从本机合成媒体实验导出的真实JSON，按用途选择：

| 文件 | 内容 |
| --- | --- |
| player-pause.json | 远端视频元素暂停时，接收与解码仍有进展 |
| weak-network.json | baseline、delay、loss、rate、blackhole及恢复的窗口 |
| jitter.json | jitter与恢复；配套代理用数据报编号记录转发顺序 |
| sync-zero.json | 文件中闪光与短音起点相同的接收观察 |
| sync-audio-late.json | 声音起点晚200 ms的接收观察 |

浏览器Chrome155.0.8059.40，使用headless、回环或同机直连、生成媒体。样本筛选字段不含SDP、TURN口令、候选IP或证书正文，也没有真实设备采集。事件发现时间不等于物理屏幕和扬声器输出。样本不是读者新环境的验收证明。
