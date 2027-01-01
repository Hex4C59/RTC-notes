---
tags: [rtc/learning, rtc/practice]
type: learning-guide
status: growing
---

# 本机 TURN 强制中继与失败对照

> [!tip] 阅读提示
> 前置：[[11-工程实验/浏览器双端通话实验]]、[[10-课程/音视频与RTC/零基础课程/通话实验前的连接基础]]。先做本机直接连接，再做强制中继。本实验只支持当前电脑上的UDP TURN，不验证公网、TCP/TLS、NAT或生产鉴权。

## 场景：同一份媒体换一条路径

A、B仍产生合成画面与声音。直接连接时，媒体通过浏览器选中的可达候选路径传递；强制中继时，两页向TURN取得relay地址，数据经TURN转发。TURN没有解码图像，也不负责复制粘贴的信令。

两页和TURN都在同一台电脑，因此这里只验证“真的取得并使用了relay”，不是模拟“直连被防火墙阻断”。把强制策略选成relay后成功，不能说明当前网络必须中继。

## 第一步：构建并启动受控服务器

源码：[main.go](../labs/rtc-local-server/main.go)；依赖固定在 [go.mod](../labs/rtc-local-server/go.mod) 与 [go.sum](../labs/rtc-local-server/go.sum)。直接依赖Pion WebRTC **v4.2.23**、Pion TURN **v4.1.4**；Go最低要求1.26.0，本次1.26.2。

没有Go时先按 [[11-工程实验/原始 YUV 与 PCM 接入浏览器 RTC#第四步：提供原始文件与页面]] 准备。打开终端，进入知识库根目录：

```sh
rtc_lab_dir=$(mktemp -d)
go version
python3 labs/rtc-local-server/build_local.py "$rtc_lab_dir"
"$rtc_lab_dir/rtc-local-server" -root "$PWD"
```

构建脚本把依赖缓存和产物放在本次目录；不安装全局包、不更换系统Go。Python如果检测到已有HTTP代理配置，就仅传给本次Go子进程；已有代理环境变量会保留。浏览器能联网而Go下载超时时，先检查代理和 `go env GOPROXY`，不改媒体代码解决下载问题。

启动后应打印HTTP地址和UDP TURN地址。HTTP监听 `127.0.0.1:8090`，TURN监听 `127.0.0.1:3478`，relay也从回环地址分配。本例账号 `rtc-lab`、实验口令 `local-demo-password` 写在教学代码中，只供本机实验；部署真实服务需要另设计鉴权、凭据寿命、网络开放范围和资源限制。

若8090或3478已被使用，服务器明确启动失败。不要仍用浏览器连接另一个占用相同端口的陌生服务。先确认你启动的实验是否还在运行，完成后再关闭它。

## 第二步：先记录直接连接

```text
http://127.0.0.1:8090/two-tabs/?side=A
http://127.0.0.1:8090/two-tabs/?side=B
```

两页选择合成媒体和“本机直接连接”。沿入门实验交换描述，记录连接状态、实际选中候选对、接收字节、解码帧。候选收集列表可能有多个候选；我们只把Stats的 `transport.selectedCandidatePairId` 所指的候选对当作实际选路证据，不根据列表中出现relay就认定用了TURN。

## 第三步：两页停止，再强制中继

先两页分别点“停止”。两页都选“强制本机TURN中继”，保留正确实验账号和口令，重新准备媒体、生成新Offer/Answer。

页面会创建以下配置：

```javascript
new RTCPeerConnection({
  iceTransportPolicy: 'relay',
  iceServers: [{
    urls: 'turn:127.0.0.1:3478?transport=udp',
    username: 'rtc-lab',
    credential: 'local-demo-password'
  }]
});
```

`iceTransportPolicy: 'relay'` 使本次ICE只使用relay候选；它不是控制编码码率的参数。URL中的 `transport=udp` 指浏览器到TURN的传输，本例不提供TCP或TLS监听。ICE服务器配置也不会自动把Offer送给B，仍需交换描述。

正确口令使TURN鉴权成功，服务器可建立allocation（为该客户端分配中继资源），再按TURN机制处理权限和转发。TURN首次挑战并让客户端带鉴权信息重试是协议流程，不能仅因一次挑战就认定登录失败。

预期：连接建立，实际选中候选对两端显示 `relay → relay`，音视频接收字节和解码帧增加。保存两页这三项证据；只有候选不够，只有connected也不够。

## 第四步：错误口令对照

两页停止，把两页口令都改成 `wrong-password`，保持relay策略，重新准备并交换新描述。观察本地描述里是否有 `typ relay`，以及路径和接收统计。

本次受控配置下，错误凭据不能取得relay候选。没有允许使用的候选时，连接也不能建立；具体浏览器可能停在某个尚未完成的状态，不能强求都在同一秒显示 `failed`。本页的收集等待上限15秒是教学程序选择，不是TURN协议的统一鉴权超时。

不要把所有“没有relay”都判为口令错误。UDP阻断、服务器没启动、地址错误、分配失败也能产生相似现象。本次只改口令，才有条件把差异归因于受控变量。

## 第五步：恢复并清理

两页停止，改回正确口令，再做一次新协商。确认恢复使用relay、恢复收包。完成后两页停止，再在服务器终端按Control+C。停止浏览器连接会结束相关使用；allocation的资源清理还受关闭过程和有效期影响，不把瞬间看不到媒体等同于所有远端资源已立即释放。

## 独立检查题

1. 没有强制relay，Stats显示host候选对，但本地候选列表有relay，能否证明用了TURN？
2. 强制relay且没有可用allocation，能否退回host直连？
3. 本机实验relay成功，能否证明某个公网防火墙允许UDP3478？

> [!success]- 参考答案
> 不能；看实际选中对。relay策略下不能使用host作为本次连接路径。不能；本机回环没有经过该公网防火墙，要到真实网络重复测试并保留其条件。

## 证据与阅读导航

实际观察：[[12-验证记录/2026-10-13 工程实验验证记录]]。

2026-10-13的构建与浏览器验证记录见本轮实验结果；源码固定依赖，单次同机验证不证明长期运行、容量或公网部署。对于TCP/TLS、短期凭据和多网卡配置，继续对照目标TURN实现的版本文档。

- 下一站：[[11-工程实验/本机三端 SFU 转发与订阅实验]]
- 回看：[[TURN]] · [[ICE 连通性检查与选路]] · [[ICE 与 TURN 诊断]] · [[WebRTC Stats]]
- [Pion TURN v4.1.4示例](https://github.com/pion/turn/tree/v4.1.4/examples/turn-server/simple)、[RFC 8656](https://www.rfc-editor.org/rfc/rfc8656.html)、[W3C WebRTC配置](https://www.w3.org/TR/webrtc/)、[W3C Stats](https://www.w3.org/TR/webrtc-stats/)。

## 阅读导航

<!-- vault-nav:start -->
- **实验目录：** [[11-工程实验/实验目录]]
- **前置与顺序：** 先理解 Offer/Answer、候选与相应报文格式。具体条件以本页正文为准。
- **相关课程：** [[10-课程/音视频与RTC/专题讲义/03 ICE、STUN、TURN 与传输安全|03 ICE、STUN、TURN 与传输安全]]
- **验证记录：** [[12-验证记录/验证记录索引]]
- **返回：** [[RTC 知识总览]]
<!-- vault-nav:end -->

