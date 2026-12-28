'use strict';

(() => {
  const query = new URLSearchParams(location.search);
  const side = query.get('side') === 'B' ? 'B' : 'A';
  const room = query.get('room') || 'demo';
  const other = side === 'A' ? 'B' : 'A';
  const el = id => document.getElementById(id);
  let pc = null;
  let local = null;
  let animation = null;
  let pollTimer = null;
  let lastSeq = 0;
  let remoteReady = false;
  const pendingCandidates = [];

  el('side').textContent = side;
  el('room').textContent = room;

  function log(text) {
    el('log').textContent += `${new Date().toLocaleTimeString()} ${text}\n`;
    el('log').scrollTop = el('log').scrollHeight;
  }

  function state(text) { el('state').textContent = text; }

  async function send(type, payload) {
    const response = await fetch(`/signal?room=${encodeURIComponent(room)}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ from: side, to: other, type, payload })
    });
    if (!response.ok) throw new Error(`信令发送失败：HTTP ${response.status}`);
  }

  async function applyCandidate(candidate) {
    if (!remoteReady) {
      pendingCandidates.push(candidate);
      return;
    }
    await pc.addIceCandidate(candidate);
  }

  async function flushCandidates() {
    while (pendingCandidates.length) await pc.addIceCandidate(pendingCandidates.shift());
  }

  async function handle(message) {
    if (!pc) return;
    if (message.type === 'description') {
      const description = message.payload.description;
      if (!description) throw new Error('描述消息缺少 description');
      await pc.setRemoteDescription(description);
      remoteReady = true;
      await flushCandidates();
      if (side === 'B' && description.type === 'offer') {
        const answer = await pc.createAnswer();
        await pc.setLocalDescription(answer);
        await send('description', { description: pc.localDescription.toJSON() });
        log('B 已生成 Answer，并交给 A。');
      }
      if (side === 'A' && description.type === 'answer') log('A 已收到 Answer。');
      return;
    }
    if (message.type === 'candidate') {
      await applyCandidate(message.payload);
      return;
    }
    if (message.type === 'candidate-complete') log(`${message.from} 已完成 ICE 候选收集。`);
  }

  async function poll() {
    if (!pc) return;
    const response = await fetch(`/signal?room=${encodeURIComponent(room)}&side=${side}&after=${lastSeq}`, { cache: 'no-store' });
    if (!response.ok) throw new Error(`信令读取失败：HTTP ${response.status}`);
    const messages = await response.json();
    for (const message of messages) {
      lastSeq = Math.max(lastSeq, message.seq);
      await handle(message);
    }
  }

  function startPolling() {
    clearInterval(pollTimer);
    pollTimer = setInterval(() => poll().catch(error => log(error.message)), 200);
  }

  async function prepare() {
    if (pc) return;
    if (!window.RTCPeerConnection || !HTMLCanvasElement.prototype.captureStream) {
      throw new Error('浏览器缺少本实验需要的 WebRTC 或 Canvas captureStream API');
    }
    const canvas = document.createElement('canvas');
    canvas.width = 640; canvas.height = 360;
    const context = canvas.getContext('2d');
    let frame = 0;
    const draw = () => {
      context.fillStyle = side === 'A' ? '#075f60' : '#49345c';
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.fillStyle = '#fff';
      context.font = 'bold 34px sans-serif';
      context.fillText(`来自 ${side} 页的画面`, 30, 70);
      context.font = '24px monospace';
      context.fillText(`frame=${frame++}`, 30, 120);
    };
    draw();
    local = canvas.captureStream(10);
    animation = setInterval(draw, 100);
    el('local').srcObject = local;
    await el('local').play();

    pc = new RTCPeerConnection({ iceServers: [] });
    pc.ontrack = event => {
      el('remote').srcObject = event.streams[0] || new MediaStream([event.track]);
      el('remote').play().catch(() => log('浏览器要求点击远端视频控件才能播放。'));
    };
    pc.onicecandidate = event => {
      if (event.candidate) send('candidate', event.candidate.toJSON()).catch(error => log(error.message));
      else send('candidate-complete', {}).catch(error => log(error.message));
    };
    pc.onconnectionstatechange = () => state(`连接状态：${pc.connectionState}`);
    local.getTracks().forEach(track => pc.addTrack(track, local));
    startPolling();
    state('媒体已准备，A 点击建立连接，B 等待信令。');
    log('已准备本地合成画面。');
  }

  async function connect() {
    if (!pc) await prepare();
    if (side !== 'A') {
      log('B 不创建 Offer，等待 A 的描述。');
      return;
    }
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    await send('description', { description: pc.localDescription.toJSON() });
    log('A 已发送 Offer，ICE 候选会继续自动发送。');
  }

  function stop() {
    clearInterval(pollTimer); clearInterval(animation);
    pollTimer = animation = null;
    if (pc) pc.close();
    if (local) local.getTracks().forEach(track => track.stop());
    pc = null; local = null; remoteReady = false; pendingCandidates.length = 0;
    el('local').srcObject = null; el('remote').srcObject = null;
    state('已停止'); log('连接和本地轨道已停止。');
  }

  el('prepare').onclick = () => prepare().catch(error => log(error.message));
  el('connect').onclick = () => connect().catch(error => log(error.message));
  el('stop').onclick = stop;
  window.addEventListener('pagehide', stop);
})();
