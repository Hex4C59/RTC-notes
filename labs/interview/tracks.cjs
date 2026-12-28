// 只使用内存中生成的两幅图和本库的回环中继，不申请设备权限。
'use strict';
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');

async function exercise(skip) {
  const result = { history: [] };
  const requireState = (ok, msg) => { if (!ok) throw new Error(msg); };
  const delay = ms => new Promise(r => setTimeout(r, ms));
  async function until(test, what, ms = 10000) {
    const end = performance.now() + ms;
    do {
      const value = await test();
      if (value) return value;
      await delay(25);
    } while (performance.now() < end);
    throw new Error('timeout: ' + what);
  }
  const peer = () => new RTCPeerConnection({
    iceTransportPolicy: 'relay',
    iceServers: [{urls:'turn:127.0.0.1:3478?transport=udp',
                  username:'rtc-lab', credential:'local-demo-password'}]
  });
  const a = peer(), b = peer();
  const sources = [];
  function make(color) {
    const canvas = document.createElement('canvas');
    canvas.width = 160;
    canvas.height = 96;
    const g = canvas.getContext('2d');
    let n = 0;
    const draw = () => {
      g.fillStyle = color;
      g.fillRect(0, 0, 160, 96);
      // 让左上角有运动，避开用来判读的中心点。
      g.fillStyle = 'white';
      g.fillRect((n++ * 5) % 130, 0, 12, 12);
    };
    draw();
    const [track] = canvas.captureStream(15).getVideoTracks();
    sources.push({ track, timer: setInterval(draw, 50) });
    return track;
  }
  async function exchange() {
    for (const [local, remote] of [[a, b], [b, a]]) {
      // 稳定时甲出提议，收到提议的乙给回答。等中继地址进了描述再复制。
      await local.setLocalDescription();
      await until(() => local.iceGatheringState === 'complete' &&
        / typ relay\b/.test(local.localDescription.sdp), 'relay');
      await remote.setRemoteDescription(local.localDescription);
    }
    requireState(a.signalingState === 'stable' && b.signalingState === 'stable', 'negotiation');
  }
  const video = document.createElement('video');
  video.playsInline = true;
  video.muted = true;
  document.body.append(video);
  const sample = document.createElement('canvas').getContext('2d', {willReadFrequently:true});
  async function color(channel) {
    return until(() => {
      if (video.readyState < 2) return false;
      sample.drawImage(video, Math.floor(video.videoWidth / 2), Math.floor(video.videoHeight / 2), 1, 1, 0, 0, 1, 1);
      const pixel = [...sample.getImageData(0, 0, 1, 1).data].slice(0, 3);
      return pixel[channel] > 175 && pixel[2-channel] < 80 && pixel;
    }, 'remote color');
  }
  async function sent(tx) {
    const rows = [...(await tx.getStats()).values()].filter(x =>
      x.type === 'outbound-rtp' && x.kind === 'video');
    return rows.reduce((sum, x) => sum + (x.framesEncoded ?? 0), 0);
  }
  try {
    const red = make('#ff0000'), blue = make('#0000ff');
    const received = [];
    b.ontrack = e => {
      received.push(e.track);
      video.srcObject = new MediaStream([e.track]);
    };
    const tr = a.addTransceiver(red, {direction: 'sendonly'});
    const tx = tr.sender;
    const record = step => result.history.push([step, tr.mid, tr.direction, tr.currentDirection]);
    record('before');
    requireState(tr.currentDirection === null, 'initial direction');
    await exchange();
    await until(() => received.length, 'ontrack');
    await video.play();
    const rx = received[0], mid = tr.mid;
    record('negotiated');
    requireState(mid !== null && tr.currentDirection === 'sendonly', 'initial sendonly');
    result.red = await color(0);
    await tx.replaceTrack(blue);
    result.blue = await color(2);
    requireState(received.length === 1 && b.getReceivers()[0].track === rx && tr.mid === mid,
                 'unexpected remote track change');
    result.remoteTrackEventsAfterSwap = received.length;
    record('swapped');

    // 暂停发送。留出队列清空时间，用独立的计数差辅助检查。
    await tx.replaceTrack(null);
    requireState(tx.track === null && tr.direction === 'sendonly' &&
                 tr.currentDirection === 'sendonly', 'detached');
    await delay(400);
    const before = await sent(tx);
    await delay(500);
    result.pause = [before, await sent(tx)];
    requireState(before > 0 && before === result.pause[1], 'frames still encoded or stats absent');
    record('detached');
    await tx.replaceTrack(red);
    result.resumed = await color(0);
    requireState(await sent(tx) > before, 'no encoded frames after resume');
    record('resumed');

    a.removeTrack(tx);
    record('removed');
    requireState(tx.track === null && tr.direction === 'inactive' &&
                 tr.currentDirection === 'sendonly', 'direction before second negotiation');
    if (!skip) await exchange();
    record('settled');
    requireState(tr.currentDirection === 'inactive', 'inactive not negotiated');
    requireState(blue.readyState === 'live' && red.readyState === 'live', 'local sources');
    return result;
  } finally {
    for (const s of sources) { clearInterval(s.timer); s.track.stop(); }
    a.close();
    b.close();
    video.srcObject = null;
    video.remove();
  }
}
async function main() {
  const args = process.argv.slice(2);
  assert.ok(!args.length || (args.length === 1 && args[0] === '--skip-offer'));
  const res = await fetch('http://127.0.0.1:8090/api/stats', {
    signal: AbortSignal.timeout(4000), redirect: 'error'
  });
  assert.ok(res.ok, 'start the lesson server');
  const data = await res.json();
  assert.ok(Array.isArray(data.subscribers) && typeof data.publisher === 'string', 'unexpected lab');
  const browser = await chromium.launch({
    ...(process.env.RTC_CHROME ? {executablePath:process.env.RTC_CHROME} : {channel:'chrome'}),
    headless:true, args:['--disable-background-networking','--disable-component-update',
      '--disable-sync','--no-proxy-server','--mute-audio','--no-first-run']
  });
  try {
    const ctx = await browser.newContext({ permissions:[], serviceWorkers:'block' });
    await ctx.route('**/*', route => route.abort());
    const page = await ctx.newPage();
    console.log(JSON.stringify({ chrome:browser.version(),
      ...await page.evaluate(exercise, args.includes('--skip-offer')) }));
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e.message); process.exitCode = 1; });
