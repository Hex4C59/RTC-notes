# 本机TURN数据报实验

完整步骤、拓扑、配置和边界见 [[11-工程实验/本机 TURN 数据报弱网与恢复实验]]。

从知识库根目录启动已有教学TURN（3478）和页面服务（8090），再在另一个终端执行：

```sh
RTC_NET_WORK="$(mktemp -d)"
python3 labs/rtc-network/turn_proxy.py --log "$RTC_NET_WORK/proxy.ndjson"
```

浏览器两页选择“经弱网代理的本机TURN（3480）”。第三个终端从知识库根目录切换参数：

```sh
python3 labs/rtc-network/control.py status
python3 labs/rtc-network/control.py delay --direction up
python3 labs/rtc-network/control.py loss --direction up
python3 labs/rtc-network/control.py rate --direction up
python3 labs/rtc-network/control.py jitter --direction up
python3 labs/rtc-network/control.py baseline
```

每次只选一项，先保存正常基线，损伤后恢复并保存窗口。`up`是各浏览器到TURN的方向，两个客户端分别有这一段；不直接等于整通话唯一的“上行”。

Python 3.9+及标准库；已有 macOS 历史记录。当前脚本还支持 Windows 的信号通知方式，回环收发、切换与恢复步骤见 [[从连接到解码的自动复测]]。代理只监听回环地址，最多8个客户端UDP来源，不修改系统网卡或路由。Ctrl+C关闭本次socket并取消尚未发出的包。

识别的是TURN外层承载对端数据的封装，可能包含对端ICE、DTLS、SRTP或SRTCP。转发计数表示调用下游sendto，不是收到逐包确认。排队和丢弃均为代理自己的行为；随机种子固定选择序列，不保证浏览器产生相同数据报。
