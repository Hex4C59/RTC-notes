// Two local RTCPeerConnections, no capture, no real user data.
// "offer" needs only a browser. "relay" also needs the lesson's own local TURN service.
'use strict';
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');

async function lesson(enableRelay) {
  const active = [];
  const report = {};
  const check = (ok, label) => { if (!ok) throw new Error(label); };
  const wait = async (predicate, label, seconds = 10) => {
    const end = performance.now() + seconds * 1000;
    do {
      const result = await predicate();
      if (result) return result;
      await new Promise(resolve => setTimeout(resolve, 25));
    } while (performance.now() < end);
    throw new Error('timeout: ' + label);
  };
  // 和 rtc-local-server 的固定课堂配置对应。只用回环中继，不传任何真实用户内容。
  function peer(withServer = false) {
    const pc = new RTCPeerConnection({
      iceTransportPolicy: 'relay',
      iceServers: withServer ? [{urls: 'turn:127.0.0.1:3478?transport=udp',
        username: 'rtc-lab', credential: 'local-demo-password'}] : []
    });
    active.push(pc);
    return pc;
  }
  function states(a, b) { return [a.signalingState, b.signalingState]; }
  async function offerCollision() {
    const a = peer(), b = peer();
    a.createDataChannel('from-a');
    b.createDataChannel('from-b');
    await Promise.all([a.setLocalDescription(), b.setLocalDescription()]);
    report.collision = states(a, b);
    check(report.collision.every(s => s === 'have-local-offer'), 'expected two offers');
    // 双方都坚持自己的方案就没有人回答。这里明确约定 B 让步，A 忽略 B 的旧提议。
    await b.setLocalDescription({ type: 'rollback' });
    report.afterRollback = states(a, b);
    check(b.signalingState === 'stable', 'rollback');
    await b.setRemoteDescription(a.localDescription);
    report.applied = states(a, b);
    check(b.signalingState === 'have-remote-offer', 'apply remote');
    await b.setLocalDescription(await b.createAnswer());
    await a.setRemoteDescription(b.localDescription);
    report.settled = states(a, b);
    check(report.settled.every(s => s === 'stable'), 'answer');
    // 这对端点没有任何可用中继。协商完成不等于数据可达。
    check(a.connectionState !== 'connected', 'unexpected path');
    a.close();
    b.close();
  }
  // 为了便于手动推演，每轮等全部候选收齐再交换。实际应用可逐条传递。
  async function collect(pc, description) {
    await pc.setLocalDescription(description);
    // 重启刚开始时可短暂读到上一轮的 complete。还要等当前描述含候选。
    await wait(() => pc.iceGatheringState === 'complete' &&
      /^a=candidate:/m.test(pc.localDescription.sdp), 'current description with candidates');
    const sdp = pc.localDescription.sdp;
    const lines = sdp.split(/\r?\n/).filter(s => s.startsWith('a=candidate:'));
    check(lines.length > 0 && lines.every(s => s.includes(' typ relay') &&
      s.split(/\s+/)[4] === '127.0.0.1'), 'expected local relay candidates only');
    const field = name => {
      const line = sdp.split(/\r?\n/).find(s => s.startsWith('a=' + name + ':'));
      check(line, 'missing ' + name);
      return line.slice(name.length + 3);
    };
    return { description: pc.localDescription, candidate: lines[0].slice(2),
             ufrag: field('ice-ufrag'), pwd: field('ice-pwd'), mid: field('mid') };
  }
  async function negotiate(a, b, previous) {
    const offer = await collect(a, await a.createOffer());
    if (!previous) {
      // 有效的候选先到了，远端描述还没装上。只保留错误类型。
      let errorName = '';
      try {
        await b.addIceCandidate({candidate: offer.candidate, sdpMid: offer.mid,
                                 usernameFragment: offer.ufrag});
      } catch (error) { errorName = error.name; }
      check(errorName === 'InvalidStateError', 'expected early candidate failure');
      report.earlyCandidate = errorName;
    } else {
      check(previous.ufrag !== offer.ufrag && previous.pwd !== offer.pwd, 'ICE credentials unchanged');
      report.iceChanged = true;
    }
    // 这里的描述已经包含候选。无需重复添加，也不输出整段描述或凭据。
    await b.setRemoteDescription(offer.description);
    const answer = await collect(b, await b.createAnswer());
    await a.setRemoteDescription(answer.description);
    check(states(a, b).every(s => s === 'stable'), 'description state');
    return offer;
  }
  async function relayExample() {
    const a = peer(true), b = peer(true);
    const rx = [], ack = [];
    let receiver, receivedBulk = 0;
    b.ondatachannel = e => {
      receiver = e.channel;
      receiver.binaryType = 'arraybuffer';
      receiver.onmessage = event => {
        if (typeof event.data !== 'string') {
          receivedBulk += event.data.byteLength;
          return;
        }
        rx.push(event.data);
        receiver.send('ack:' + event.data);
      };
    };
    const tx = a.createDataChannel('control');
    tx.onmessage = e => ack.push(e.data);
    // 两轮之间保留同一数据通道。只对已经收到的消息回应用确认。
    const first = await negotiate(a, b, null);
    await wait(() => tx.readyState === 'open' && receiver?.readyState === 'open', 'channel open');
    const send = async name => {
      tx.send(name);
      await wait(() => ack.includes('ack:' + name), 'application acknowledgement');
    };
    await send('before');
    const selected = async pc => {
      const stats = await pc.getStats();
      const transport = [...stats.values()].find(s => s.type === 'transport' && s.selectedCandidatePairId);
      if (!transport) return false;
      const pair = stats.get(transport.selectedCandidatePairId);
      if (!pair || pair.state !== 'succeeded') return false;
      const local = stats.get(pair.localCandidateId), remote = stats.get(pair.remoteCandidateId);
      if (local?.candidateType !== 'relay' || remote?.candidateType !== 'relay') return false;
      return { id: pair.id, generation: local.usernameFragment };
    };
    const oldPair = await wait(() => selected(a), 'first selected pair');
    report.firstRelayPair = true;
    a.restartIce();
    const latest = await negotiate(a, b, first);
    // 本例要求能辨认出新选路。实际服务重启后可以复用网络地址。
    const current = await wait(async () => {
      const pair = await selected(a);
      if (!pair) return false;
      if (pair.generation) return pair.generation === latest.ufrag && pair;
      return pair.id !== oldPair.id && pair;
    }, 'relay pair after negotiation');
    report.selectedPairIdChanged = current.id !== oldPair.id;
    report.matchedNewGeneration = current.generation ? true : null;
    await send('after');
    check(rx.join() === 'before,after' && ack.join() === 'ack:before,ack:after', 'message sequence');
    report.acknowledged = ack.length;
    // 制造少量本地积压。阈值通知只说明浏览器队列下降，仍需应用确认。
    let low = 0;
    tx.bufferedAmountLowThreshold = 8192;
    tx.onbufferedamountlow = () => { low++; };
    for (let i = 0; i < 32; ++i) tx.send(new Uint8Array(4096));
    report.pendingObserved = tx.bufferedAmount;
    if (tx.bufferedAmount > tx.bufferedAmountLowThreshold)
      await wait(() => low > 0, 'low threshold');
    await wait(() => tx.bufferedAmount === 0, 'send queue emptied');
    await send('tail');
    check(receivedBulk === 32 * 4096, 'receiver bulk size');
    report.bulkReceived = receivedBulk;
    report.lowEvents = low;
    report.tailConfirmed = ack.at(-1) === 'ack:tail';
    check(report.tailConfirmed, 'no final ack');
  }
  try {
    await offerCollision();
    if (enableRelay) await relayExample();
    return report;
  } finally {
    for (const pc of active) pc.close();
  }
}

async function main() {
  const mode = process.argv[2];
  assert.ok(['offer', 'relay'].includes(mode), 'usage: node rtc_session.cjs offer|relay');
  if (mode === 'relay') {
    const url = 'http://127.0.0.1:8090/api/stats';
    const res = await fetch(url, {redirect: 'error', signal: AbortSignal.timeout(4000)});
    assert.ok(res.ok, 'start the local lab server');
    const data = await res.json();
    assert.ok(Array.isArray(data.subscribers) && typeof data.publisher === 'string', 'unexpected lab');
  }
  const browser = await chromium.launch({
    ...(process.env.RTC_CHROME ? {executablePath: process.env.RTC_CHROME} : {channel: 'chrome'}),
    headless: true, args: ['--disable-background-networking', '--disable-component-update',
      '--disable-sync', '--no-proxy-server', '--mute-audio', '--no-first-run']
  });
  try {
    const context = await browser.newContext({permissions: [], serviceWorkers: 'block'});
    await context.route('**/*', r => r.abort());
    const page = await context.newPage();
    console.log(JSON.stringify({chrome: browser.version(), mode, ...await page.evaluate(lesson, mode === 'relay')}));
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
