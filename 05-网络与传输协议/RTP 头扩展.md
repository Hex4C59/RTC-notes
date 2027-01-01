---
aliases: [RTP Header Extensions, RFC 8285, MID, RID]
tags: [rtc/concept, rtc/transport, rtc/protocol, rtc/feedback]
type: concept
status: growing
---

# RTP 头扩展

> [!tip] 阅读提示
> **前置：** [[RTP]]；有 [[SDP]] 更好。
> **初读：** 读到「初读到此为止」就停。弄清：扩展是固定头旁边的「协商挂件」；ID 含义来自 SDP `a=extmap`，不是全球固定编号。
> **深入：** one-byte/two-byte 解析、收发状态机和伪代码，做抓包或写解析器时再读。

## 一句话说明

RTP 固定头只能表达 PT、序号、时间戳和 SSRC。WebRTC 通过 RTP header extension 增加媒体线、编码层、音量、方向和传输观测信息。扩展不是 RTP payload，也不是 SDP 的替代品；它的存在、ID 和格式要由 SDP `a=extmap` 协商或由明确的会话配置允许。

## 先记住这三句

1. 固定头 `X=1` 才有扩展；扩展内容由 **SDP 把「整数 ID ↔ URI」** 谈好，不能跨会话硬编码 ID。
2. 常见挂件：`MID`（哪条 m-line）、`RID`（哪一层）、`audio-level`、`TWCC` 序号、`abs-send-time`、画面方向……
3. 扩展通常在 SRTP 认证范围内；未认证的 MID/RID/TWCC 不能信。

## 外层长什么样（初读版）

```text
| 16-bit profile | 16-bit length（单位：32-bit 字） | extension bytes ... |
```

- `length` 是 **字数**，总字节 = `length * 4`。
- 常见 profile：`0xBEDE` = one-byte 元素头；`0x1000` = two-byte 元素头。
- 未知 profile 可按策略跳过，**不能把扩展当 payload**。

> [!example] 和固定头的关系
> 固定头像信封上的邮编和收件人编号；扩展像贴纸：贴纸编号（ID）在开会（SDP）时说好「1 号贴纸 = MID」，换一场会贴纸编号可能完全不同。

## SDP 怎么挂上扩展

```sdp
a=extmap:1 urn:ietf:params:rtp-hdrext:sdes:mid
a=extmap:2 urn:ietf:params:rtp-hdrext:ssrc-audio-level
a=extmap:3 urn:ietf:params:rtp-hdrext:transport-wide-cc-02
a=extmap:4 urn:ietf:params:rtp-hdrext:sdes:rtp-stream-id
```

`a=extmap:<id> [direction] <URI>`：把当前 m-line 的整数 ID 映射到扩展 URI。`a=extmap-allow-mixed` 只表示允许混用 one/two-byte 封装，不等于某个 URI 已启用。

## 常见扩展一眼表

| URI/简称 | 干什么 | 别踩的坑 |
| --- | --- | --- |
| MID | BUNDLE 里标 m-line | 字符串，不是 PT |
| RID | Simulcast 编码层 | 缺失时别默认「最高层」 |
| repaired-rtp-stream-id | RTX 对应原 RID | 和 RTX/SFU 映射绑定 |
| audio-level | VAD/音量提示 | 对数电平，不是 PCM 幅度 |
| abs-send-time | 发送时刻观测 | 实验 URI；≠ RTP timestamp |
| transport-wide-cc | TWCC 传输序号 | 与 RTP seq 是两套空间；见 [[TWCC]] |
| video-orientation | 旋转/镜像提示 | 改渲染，不改像素 |
| framemarking | 帧边界/参考提示 | 看是否协商启用 |

MID/RID 路由细节见 [[RTP 流标识与复用]]。

---

> [!warning] 初读到此为止
> 第一次阅读到这里即可。下文是工程与排障细节（字段、指标、状态流），**第二轮或遇到具体问题时再读**；可先点文末「第一次阅读下一站」。

## One-byte / Two-byte 细节

### One-byte（profile 常为 `0xBEDE`）

每个元素首字节：高 4 位 ID，低 4 位 `len_minus_one`，数据长度 = `low_nibble + 1`。

- padding 字节为 `0x00`，只占一个字节。
- ID=1..14：普通元素，长度最多 16 字节。
- ID=15：保留，不能作普通 ID；接收时遇到它，应忽略其长度并停止处理整个扩展区，只考虑之前的元素。

### Two-byte（profile 常为 `0x1000`）

普通元素先 8 位 ID，再 8 位长度；数据长度可以为 0，最大 255 字节。padding 是单独的 `0x00` 字节，遇到它只前进一个字节，不再读取一个“padding 长度”。profile 低 4 位是 appbits，因此识别 two-byte 格式时用 `(profile & 0xFFF0) == 0x1000`；不只接受 appbits=0 的一种取值。`extmap-allow-mixed` 是否支持看协商与实现。

## 发送状态机

```text
Negotiated extensions
  -> Allocate per-session IDs
  -> Build element list for packet
  -> Choose one-byte/two-byte profile
  -> Pad to 32-bit boundary
  -> Set RTP X=1 and extension length
  -> Add payload / SRTP protect
```

1. 只添加当前 m-line 已协商且允许发送的元素。
2. 用准确的元素长度编码；one-byte 超过 16 字节时改用 two-byte 或省略，不能截断。
3. 选择 profile，填充到 32 位边界；`length` 写入 32-bit word 数。
4. MID/RID/transport sequence 等用会话状态，不在每包重新分配 ID。
5. 完整 RTP（含扩展）交给 SRTP。按所用 profile 对完整性保护范围进行处理；认证保护完成后再修改受保护字段，会导致接收端校验失败。扩展是否加密另看协商的机制。

## 接收状态机

```text
RTP parse fixed header
  -> if X=0: no extensions
  -> validate profile + word length
  -> iterate elements with bounds checks
  -> ID -> negotiated URI mapping
       | known -> validate exact field length and consume
       | unknown -> skip/count (or reject by policy)
  -> use MID/RID/audio-level/TWCC in media state
```

先完成 SRTP 认证/解密，再信任扩展。未知扩展通常可跳过；未知 MID/RID 冲突、非法长度或未协商的关键路由扩展应按策略丢包。

### 与流解复用的关系

BUNDLE 中 MID 关联 m-line，RID 关联同一媒体线上的编码层。它们不能替代 SSRC：接收状态至少按 `(MID, SSRC)`，多层时可扩展为 `(MID, SSRC, RID)`。SFU 改写 MID/RID 或 SSRC 时，必须同时更新路由和反馈映射。

## 字段解析伪代码

```text
parseExtensions(rtp):
    if !rtp.extension: return {}
    require rtp.remaining >= 4
    profile = readU16()
    words = readU16()
    bytes = words * 4
    require bytes <= rtp.remaining
    end = cursor + bytes
    result = {}
    while cursor < end:
        if profile == 0xBEDE:
            h = readU8()
            if h == 0: continue                 # one-byte padding
            id = h >> 4
            if id == 15:
                cursor = end                     # stop extension processing
                break
            require 1 <= id <= 14
            len = (h & 0x0f) + 1
            require cursor + len <= end
        else if (profile & 0xFFF0) == 0x1000:
            id = readU8()
            if id == 0: continue                # one padding BYTE, no length
            require cursor < end
            len = readU8()
            require cursor + len <= end
        else:
            return unknownProfile(bytes)         # skip or reject by policy
        uri = negotiatedUriForId(id)
        if uri != null: result[uri] = validateAndDecode(uri, readBytes(len))
        else: cursor += len                     # preserve forward compatibility
    require cursor == end
    return result
```

实际实现要防止 `words * 4` 整数溢出，限制扩展总长度、元素数量和 MID/RID 字符串长度。

## 具体字段检查

- MID/RID：按协商 ID 查表，比较 ASCII；RID 缺失时不能自动归入「最高层/默认层」。
- Audio level：长度必须 1 字节；bit7=V，bit6..0=level。
- TWCC：长度必须 2 字节，网络序 16 位 transport-wide sequence；与 RTP sequence 两套回绕空间。
- abs-send-time：3 字节、24 bit 的 6.18 固定点，6 位整数、18 位小数；时间为 `raw / 2^18` 秒，约每 64 s 回绕。不要当毫秒整数，也不要当成两端已经同步的墙上时钟。
- Video orientation：校验保留位后再解释旋转/镜像。

## 标准与 WebRTC 实现的边界

- RFC 8285 定义通用封装；单个 URI 语义来自相应 RFC/draft。
- MID、RID、TWCC、abs-send-time 等的具体 URI、默认 ID、是否强制发送以 SDP 和实现版本为准。
- 抓包工具认出「看起来像 TWCC」不代表对端已协商并会消费。
- RFC 3711 的基本 SRTP 保护保留明文 RTP 头，认证保护与加密保护是两件事。头扩展是否加密取决于额外机制与协商；SFU 读改字段还需符合相应保护终止和重新保护的权限。

## 两个容易暴露解析错误的小例子

以下只给出扩展数据区，假设外层 word length 为 1，长度为 4 B；不包含完整 RTP。

| 格式与数据 | 正确处理 | 能暴露的错误 |
| --- | --- | --- |
| one-byte，`10 7F F0 AA` | ID=1、长度=1、数据=7F；遇 ID=15 后结束扩展处理 | 把保留 ID 当普通元素，或继续读取其后的字节 |
| two-byte，profile=`0x1003`，`00 02 01 7F` | 00 是一个 padding 字节；随后 ID=2、长度=1、数据=7F | padding 多读一个长度字节，或错误拒绝带 appbits 的格式 |

格式有效不代表元素语义一定有效，仍需按协商 URI 校验长度与允许值。安全校验、总区间边界、未知元素跳过和语义校验分别处理，不能让其中一步替代其他步骤。

abs-send-time 再用一个数检查单位：原始值 `0x060000` 为 393216，`393216 / 262144 = 1.5 s`。它不是 393216 ms。回绕附近还需按接近的时间上下文展开，不能用带回绕的裸值直接计算跨时段时长。

## 可读字段为什么仍不能随便修改

假设发送者把 MID 写成 `video0`，SFU 或抓包工具能够读到它。能读到只说明这一字段在该保护配置下可见，不说明网络中的任意设备可以改成 `audio0` 后继续通过校验。

| 对象 | RFC 3711 基本保护中的可见性 | 需要分清的保护含义 |
| --- | --- | --- |
| RTP 固定头与头扩展 | 头部保持可见；额外扩展加密机制须另查协商 | 受相应认证范围保护的字段被篡改后应校验失败 |
| RTP 媒体负载 | 启用非空加密变换时成为密文 | 能解析 SSRC/MID 不代表能解码音视频 |
| SRTP 认证信息 | 可在报文中出现 | 用于验证完整性，不是把所有头字段变成密文 |

表格说明基本机制，具体算法、空加密选项和额外头部保护按所选 profile 与规范解释。扩展加密可另查 RFC 6904；不要仅由 SRTP 这个名称推断 MID、音量或时间信息已经隐藏。

接收端可能先读取未验证的 SSRC 以查找安全上下文，但不能因此提交业务路由、更新可信流状态或执行敏感动作。应在认证通过后，再信任相应字段。合法终止上下游 SRTP 的 SFU 可以按授权修改并重新保护；只转发密文的中间节点不能凭“看得见”获得修改权。内容 E2EE 与这些外层字段的关系见 [[SFrame]]。

BUNDLE 的现行查阅依据在本批资料中采用 RFC 9143；RFC 8843 按历史版本保留。协商示例见 [[RTP 流标识与复用#BUNDLE 协商结果怎样对应收到的包]]。

## 抓包验证与错误用例

先从 SDP 导出每个 m-line 的 `extmap`，再检查 RTP `X`、profile、word length、element ID 和字段长度。逐包关联 MID/SSRC/PT/RID。

应测试：无扩展、one-byte、two-byte、混用与 padding；长度不是 4 倍数、越界、ID=15、未知 profile；MID/RID 缺失冲突、Audio Level 错长度、TWCC 回绕、orientation 保留位；SRTP 失败后篡改扩展；SFU 改写后下游反馈映射仍一致。

常见症状：BUNDLE 路由错 → 查 MID ID；带宽估计异常 → 查 TWCC ID/长度/回绕；方向错 → orientation；能解码但统计全零 → 扩展未协商或把 RTP seq 当 TWCC。

## 阅读导航

<!-- vault-nav:start -->
- **上一篇：** [[05-网络与传输协议/Opus RTP 负载格式]]（概念主链）
- **下一篇：** [[05-网络与传输协议/视频 RTP 接收与组帧状态机]]（概念主链）
- **所属专题：** [[00-知识地图/专题说明/09 RTP 打包、解析与传输]]
- **按课程学习：** [[10-课程/音视频与RTC/专题讲义/09 RTP 打包、解析与传输|返回本专题讲义，继续当前知识点]]
- **回看：** [[00-知识地图/RTC 知识总览]] · [[00-知识地图/学习路线/学习进度模板|创建本地学习记录]] · [[00-知识地图/学习路线/概念阅读导航链]]

> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。
<!-- vault-nav:end -->

## 图谱关系

- 基础：[[RTP]] · [[RTP 流标识与复用]]
- 协商：[[SDP]]
- 反馈：[[TWCC]] · [[GCC]]
- 视频层：[[Simulcast]]
- 安全：[[SRTP]]

## 参考资料

- RFC 8285，A General Mechanism for RTP Header Extensions。
- RFC 9143，Negotiating Media Multiplexing Using the Session Description Protocol (BUNDLE)，替代 RFC 8843；后者仅作历史对照。
- RFC 6464，A RTP Header Extension for Client-to-Mixer Audio Level Indication。
- RFC 8852，RTP Stream Identifier Source Description Extension。
- RFC 6184，RTP Payload Format for H.264 Video（RTP 扩展与视频包化的联合排障参考）。
- RFC 3711 §3.1、§9.4–9.5：负载加密、头部可见性与完整性；本地原文：`90-参考资料/RTC 协议、实现与研究补充/原文/RFC/RFC3711.txt`。
- RFC 6904：RTP 头扩展加密；是否使用需按协商核对。
- RFC 9143 本地原文：`90-参考资料/RTC 协议、实现与研究补充/原文/RFC/RFC9143.txt`。
- RFC 8285 §4.1–4.3：padding、保留 ID 与 appbits；本地原文：`90-参考资料/RTC 协议、实现与研究补充/原文/RFC/RFC8285.txt`。
- Native WebRTC 固定提交 `9639bc0eecccaae35eeb43f16c3ce3118262a7e0` 的 `api/rtp_headers.h`：`kAbsSendTimeFraction=18` 与 24 bit 时间解释。
