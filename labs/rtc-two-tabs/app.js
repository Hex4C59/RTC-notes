/* 本机教学实验。手动交换完整描述；默认直连，可选本机教学 TURN。 */
'use strict';
(() => {
  const el = id => document.getElementById(id);
  const side = new URLSearchParams(location.search).get('side') === 'B' ? 'B' : 'A';
  el('side').textContent = side;
  document.title = `${side} · 本机两个标签页通话`;
  let pc = null, local = null, remote = null, audio = null, oscillator = null;
  let animation = null, polling = null, busy = false;
  let previous = new Map();
  let sourceCleanup = null, closeBoard = null;
  el('board-option').hidden = side !== 'A';
  const recorder = new window.RTCStudyRecorder(side);
  let avObserver = null;
  window.rtcStudyMark = text => recorder.event('phase_note', { text: String(text).slice(0, 160) });
  window.rtcStudyEvidence = () => JSON.parse(JSON.stringify(recorder.value()));
  function log(text) {
    recorder.event('log', { text });
    el('log').textContent += `${new Date().toLocaleTimeString()} ${text}\n`;
    el('log').scrollTop = el('log').scrollHeight;
  }
  function message(text, error = false) {
    el('message').textContent = text;
    el('message').dataset.error = String(error);
  }
  function controls() {
    const active = !!pc;
    el('prepare').disabled = busy || active;
    el('source').disabled = busy || active;
    el('board-enable').disabled = busy || active || side !== 'A';
    ['path', 'turn-user', 'turn-password'].forEach(id => { el(id).disabled = busy || active; });
    el('stop').disabled = busy || (!active && !local);
    el('offer').disabled = busy || !active || side !== 'A' || pc.signalingState !== 'stable' || !!pc.remoteDescription;
    el('answer').disabled = busy || !active || side !== 'B' || pc.signalingState !== 'stable' || !!pc.remoteDescription;
    el('accept').disabled = busy || !active || side !== 'A' || pc.signalingState !== 'have-local-offer';
    el('pause-remote').disabled = busy || !remote || !remote.getVideoTracks().length;
    el('av-probe').disabled = busy || !remote || !remote.getAudioTracks().length || !remote.getVideoTracks().length;
    el('listen').disabled = busy || !remote || !remote.getAudioTracks().length;
  }
  function states() {
    el('signaling').textContent = pc ? pc.signalingState : '未创建';
    el('ice').textContent = pc ? pc.iceConnectionState : '未创建';
    el('connection').textContent = pc ? pc.connectionState : '未创建';
    controls();
  }
  async function run(action) {
    if (busy) return;
    busy = true; controls();
    try { await action(); }
    catch (error) { message(`${error.name || '错误'}：${error.message}`, true); log(`操作失败：${error.message}`); }
    finally { busy = false; controls(); }
  }
  async function release() {
    if (avObserver) { await avObserver.stop(); avObserver = null; }
    el('av-probe').textContent = '开始音画事件观察';
    el('pause-remote').textContent = '暂停远端显示（故障对照）';
    clearInterval(animation); clearInterval(polling);
    animation = polling = null;
    if (sourceCleanup) { await sourceCleanup(); sourceCleanup = null; }
    if (closeBoard) { closeBoard(); closeBoard = null; }
    const old = pc; pc = null;
    if (old) { old.ontrack = null; old.close(); }
    const tracks = local ? local.getTracks() : [];
    tracks.forEach(track => track.stop());
    if (oscillator) { oscillator.stop(); oscillator.disconnect(); oscillator = null; }
    if (audio) { await audio.close(); audio = null; }
    local = remote = null; previous.clear();
    el('local').srcObject = el('remote').srcObject = null;
    el('remote').muted = true;
    el('listen').textContent = '播放远端声音';
    el('outgoing').value = el('incoming').value = '';
    states();
    log(`连接已关闭；本地轨道状态：${tracks.map(t => `${t.kind}=${t.readyState}`).join('，') || '无轨道'}`);
  }
  async function syntheticMedia() {
    if (!HTMLCanvasElement.prototype.captureStream || !window.AudioContext) throw new Error('当前浏览器缺少合成媒体 API，请使用支持这些 API 的桌面浏览器。');
    const canvas = document.createElement('canvas');
    canvas.width = 640; canvas.height = 360;
    const ctx = canvas.getContext('2d');
    let frame = 0;
    const draw = () => {
      ctx.fillStyle = side === 'A' ? '#075f60' : '#49345c'; ctx.fillRect(0, 0, 640, 360);
      ctx.fillStyle = '#fff'; ctx.font = 'bold 36px sans-serif'; ctx.fillText(`来自 ${side} 页的画面`, 32, 75);
      ctx.font = '24px monospace'; ctx.fillText(new Date().toLocaleTimeString(), 32, 125);
      ctx.fillText(`生成画面 ${frame++}`, 32, 170);
      ctx.fillStyle = '#e3b879'; ctx.fillRect(32 + frame * 6 % 520, 235, 55, 55);
    };
    draw();
    local = canvas.captureStream(10); // 10 帧/秒是本实验选择，不是 WebRTC 默认值。
    animation = setInterval(draw, 100);
    audio = new AudioContext();
    await audio.resume();
    const destination = audio.createMediaStreamDestination();
    const gain = audio.createGain(); gain.gain.value = 0.08;
    oscillator = audio.createOscillator(); oscillator.frequency.value = side === 'A' ? 440 : 660;
    oscillator.connect(gain); gain.connect(destination); oscillator.start();
    destination.stream.getAudioTracks().forEach(track => local.addTrack(track));
  }
  async function prepare() {
    if (!window.isSecureContext || !window.RTCPeerConnection) throw new Error('请通过本机 http://127.0.0.1 地址打开，并使用支持 WebRTC 的浏览器。');
    try {
      if (el('source').value === 'devices') {
        if (!navigator.mediaDevices) throw new Error('当前环境不提供设备访问 API。');
        local = await navigator.mediaDevices.getUserMedia({ audio: true, video: true });
      } else if (el('source').value === 'raw') {
        const { createRawMedia } = await import('./raw-source.js');
        const source = await createRawMedia(); local = source.stream; sourceCleanup = source.close;
        log('读取 sample.yuv 与 sample.pcm；320×180、10 fps、BT.601 limited、48 kHz mono s16le。');
      } else await syntheticMedia();
      el('local').srcObject = local;
      await el('local').play();
      remote = new MediaStream();
      const path = el('path').value;
      const relay = path !== 'direct';
      recorder.newConnection(el('source').value, path);
      pc = new RTCPeerConnection(relay ? {
        iceTransportPolicy: 'relay',
        iceServers: [{ urls: `turn:127.0.0.1:${path === 'impaired' ? 3480 : 3478}?transport=udp`, username: el('turn-user').value, credential: el('turn-password').value }]
      } : { iceServers: [] });
      log(relay ? '本次只使用本机 TURN relay 候选。' : '本次没有配置 ICE 服务器。');
      const current = pc;
      ['signalingstatechange', 'iceconnectionstatechange', 'connectionstatechange', 'icegatheringstatechange'].forEach(event => {
        current.addEventListener(event, () => {
          if (pc !== current) return;
          log(`${event}：${current.signalingState} / ${current.iceConnectionState} / ${current.connectionState} / gathering=${current.iceGatheringState}`);
          states();
        });
      });
      pc.ontrack = event => {
        if (pc !== current || !remote) return;
        if (!remote.getTracks().some(track => track.id === event.track.id)) remote.addTrack(event.track);
        el('remote').srcObject = remote;
        el('remote').play().catch(() => { if (pc === current) message('收到远端轨道，请点击视频播放控件启动播放。'); });
        log(`收到远端 ${event.track.kind} 轨道；还需检查字节、解码帧和实际播放。`);
        controls();
      };
      local.getTracks().forEach(track => pc.addTrack(track, local));
      closeBoard = window.createStudyBoard(pc, side, log);
      polling = setInterval(() => collectStats().catch(error => log(`统计读取失败：${error.message}`)), 1000);
      states(); message(`${side} 页媒体已准备。两页都准备后，从 A 页生成 Offer 开始。`);
    } catch (error) { await release(); throw error; }
  }
  // 一次粘贴完整候选，避免在入门实验中再维护候选消息队列。
  async function gather(current) {
    if (current.iceGatheringState === 'complete') return;
    await new Promise((resolve, reject) => {
      const cleanup = () => { clearTimeout(timer); current.removeEventListener('icegatheringstatechange', change); };
      const change = () => { if (current.iceGatheringState === 'complete') { cleanup(); resolve(); } };
      const timer = setTimeout(() => { cleanup(); reject(new Error('候选收集超过本实验的 15 秒等待上限。请两页停止后重试；这不是协议规定的超时。')); }, 15000);
      current.addEventListener('icegatheringstatechange', change);
      change();
    });
  }
  function incoming(expected) {
    let value;
    try { value = JSON.parse(el('incoming').value); }
    catch { throw new Error('对方描述不是完整 JSON。请复制另一页“本地描述”中的全部内容。'); }
    if (!value || value.version !== 1 || !value.description || value.description.type !== expected || typeof value.description.sdp !== 'string' || !value.description.sdp.startsWith('v=0')) {
      throw new Error(`需要本实验生成的 ${expected} 描述，请检查是否复制错页或漏掉内容。`);
    }
    return { type: expected, sdp: value.description.sdp };
  }
  function exportDescription() {
    el('outgoing').value = JSON.stringify({ version: 1, description: { type: pc.localDescription.type, sdp: pc.localDescription.sdp } }, null, 2);
  }
  async function createOffer() {
    const description = await pc.createOffer();
    await pc.setLocalDescription(description); message('正在收集候选地址，请等待本地描述出现。');
    await gather(pc); exportDescription(); message('Offer 已生成，请将本地描述全文复制到 B 页。');
  }
  async function createAnswer() {
    const description = incoming('offer');
    await pc.setRemoteDescription(description);
    await pc.setLocalDescription(await pc.createAnswer());
    message('正在收集候选地址，请等待本地描述出现。');
    await gather(pc); exportDescription(); message('Answer 已生成，请将本地描述全文复制回 A 页。');
  }
  async function acceptAnswer() {
    const description = incoming('answer');
    await pc.setRemoteDescription(description); message('Answer 已接收。请检查连接状态、远端画面和统计。');
  }
  async function collectStats() {
    const current = pc; if (!current) return;
    const reports = await current.getStats(); if (pc !== current) return;
    recorder.capture(reports, current, el('remote'));
    const rows = [], next = new Map();
    reports.forEach(report => {
      if (report.type !== 'inbound-rtp') return;
      const kind = report.kind || report.mediaType || '媒体';
      rows.push(`${kind}：接收有效负载 ${report.bytesReceived ?? '未提供'} B；接收包 ${report.packetsReceived ?? '未提供'}`);
      if (kind === 'video') rows.push(`视频累计解码帧：${report.framesDecoded ?? '未提供'}`);
      const prior = previous.get(report.id);
      if (prior && report.timestamp > prior.time && report.bytesReceived >= prior.bytes) {
        const rate = (report.bytesReceived - prior.bytes) * 8 / (report.timestamp - prior.time);
        rows.push(`${kind}：最近统计窗口接收有效负载 ${(rate).toFixed(1)} kbit/s`);
      }
      if (Number.isFinite(report.bytesReceived)) next.set(report.id, { bytes: report.bytesReceived, time: report.timestamp });
    });
    previous = next;
    const pairIds = new Set();
    reports.forEach(report => { if (report.type === 'transport' && report.selectedCandidatePairId) pairIds.add(report.selectedCandidatePairId); });
    pairIds.forEach(id => {
      const pair = reports.get(id); if (!pair) return;
      const a = reports.get(pair.localCandidateId), b = reports.get(pair.remoteCandidateId);
      rows.push(`实际选中候选对：${a?.candidateType || '未提供'} → ${b?.candidateType || '未提供'}；协议 ${a?.protocol || '未提供'}`);
      rows.push(`候选对 RTT：${Number.isFinite(pair.currentRoundTripTime) ? (pair.currentRoundTripTime * 1000).toFixed(1) + ' ms' : '未提供'}`);
    });
    if (!pairIds.size) rows.push('浏览器尚未提供选中候选对；不根据其他候选猜测。');
    el('stats').textContent = rows.join('\n') || '尚无接收媒体统计。';
  }
  el('prepare').onclick = () => run(prepare);
  el('offer').onclick = () => run(createOffer);
  el('answer').onclick = () => run(createAnswer);
  el('accept').onclick = () => run(acceptAnswer);
  el('stop').onclick = () => run(async () => { await release(); el('stats').textContent = '已停止；旧统计不再更新。'; message('已停止。两页都重新准备后，重新交换新描述。'); });
  el('listen').onclick = () => run(async () => {
    el('remote').muted = !el('remote').muted;
    try { await el('remote').play(); }
    catch (error) { el('remote').muted = true; throw error; }
    el('listen').textContent = el('remote').muted ? '播放远端声音' : '将远端静音';
  });
  el('mark-phase').onclick = () => { window.rtcStudyMark(el('phase-note').value); message('阶段备注已写入导出记录。'); };
  el('export-evidence').onclick = () => recorder.download();
  el('pause-remote').onclick = () => run(async () => {
    const video = el('remote');
    if (video.paused) { await video.play(); recorder.event('player_resumed'); }
    else { video.pause(); recorder.event('player_paused'); }
    el('pause-remote').textContent = video.paused ? '恢复远端显示' : '暂停远端显示（故障对照）';
    log(`远端播放器 paused=${video.paused}；继续核对接收与解码计数。`);
  });
  el('av-probe').onclick = () => run(async () => {
    if (avObserver) { await avObserver.stop(); avObserver = null; el('av-probe').textContent = '开始音画事件观察'; }
    else { if (el('remote').paused) throw new Error('先恢复远端播放，再开始观察。');
      avObserver = new window.RTCStudyAVObserver();
      try { await avObserver.start(remote, el('remote'), recorder); } catch (error) { avObserver = null; throw error; }
      el('av-probe').textContent = '停止音画事件观察'; log('音画观察已开始；仅用本实验绿色闪光与短音素材解释事件。'); }
  });
  window.addEventListener('pagehide', () => { void release(); });
  controls();
})();
