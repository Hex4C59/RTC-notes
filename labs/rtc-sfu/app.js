'use strict';
(() => {
  const el = id => document.getElementById(id);
  const requested = new URLSearchParams(location.search).get('role');
  const role = ['B','C'].includes(requested) ? requested : 'A';
  const publishing = role === 'A';
  el('role').textContent = role;
  el('intro').textContent = publishing ? 'A 把合成视频发送给 Go 服务器。服务器只转发编码后的 RTP，不解码视频。' : `${role} 从服务器订阅 A 的视频；这是一条独立的 WebRTC 连接。`;
  let pc = null, stream = null, drawTimer = null, statTimer = null, id = null, busy = false, prior = new Map();
  const buttons = () => { el('start').disabled = busy || !!pc; el('stop').disabled = busy || !pc; };
  async function cleanup() {
    clearInterval(drawTimer); clearInterval(statTimer); drawTimer = statTimer = null;
    const closing = id; id = null;
    if (pc) { pc.ontrack = null; pc.onconnectionstatechange = null; pc.close(); pc = null; }
    if (stream) { stream.getTracks().forEach(t => t.stop()); stream = null; }
    el('video').srcObject = null; prior.clear();
    if (closing) { const response = await fetch(`/api/close?id=${encodeURIComponent(closing)}`, {method:'POST'}); if (!response.ok) throw new Error(`服务器关闭返回 ${response.status}`); }
    buttons();
  }
  async function stats() {
    const current = pc; if (!current) return;
    const reports = await current.getStats(); if (current !== pc) return;
    const rows = [], next = new Map();
    reports.forEach(s => {
      if (!['inbound-rtp','outbound-rtp'].includes(s.type) || s.kind !== 'video') return;
      const bytes = s.type === 'inbound-rtp' ? s.bytesReceived : s.bytesSent;
      const old = prior.get(s.id);
      const rate = old && s.timestamp > old.time && bytes >= old.bytes ? (bytes-old.bytes)*8/(s.timestamp-old.time) : null;
      rows.push(`${s.type} id=${s.id} payloadBytes=${bytes} framesDecoded=${s.framesDecoded ?? '不适用'} rate=${rate === null ? '尚无完整窗口' : rate.toFixed(1)+' kbit/s'}`);
      next.set(s.id,{bytes,time:s.timestamp});
    });
    reports.forEach(s => {
      if (s.type !== 'transport' || !s.selectedCandidatePairId) return;
      const pair = reports.get(s.selectedCandidatePairId);
      if (!pair) return;
      const local = reports.get(pair.localCandidateId), far = reports.get(pair.remoteCandidateId);
      rows.push('浏览器选中的路径 ' + (local?.candidateType || '未知') + ' → ' +
                (far?.candidateType || '未知') + '，' + (local?.protocol || '协议未知'));
    });
    prior = next; el('stats').textContent = rows.join('\n') || '还没有视频 RTP 统计';
    const response = await fetch('/api/stats', {cache:'no-store'}); if (!response.ok) throw new Error(`读取服务器统计失败 ${response.status}`);
    const result = await response.json(); if (current === pc) el('server').textContent = JSON.stringify(result,null,2);
  }
  async function start() {
    el('server').textContent = '新一轮未采样';
    el('stats').textContent = '本次新连接等待统计'; el('message').textContent = '正在启动新连接';
    // The browser and the SFU must exchange media over loopback only.
    pc = new RTCPeerConnection({iceTransportPolicy:'relay',
      iceServers:[{urls:'turn:127.0.0.1:3478?transport=udp', username:'rtc-lab', credential:'local-demo-password'}]}); const current = pc;
    pc.onconnectionstatechange = () => { if (pc === current) el('message').textContent = `${role} 连接状态 ${current.connectionState}；继续检查字节与解码帧。`; };
    let transceiver;
    if (publishing) {
      const canvas = document.createElement('canvas'); canvas.width=320; canvas.height=180;
      const ctx = canvas.getContext('2d'); let n=0;
      const draw = () => { ctx.fillStyle='#075f60'; ctx.fillRect(0,0,320,180); ctx.fillStyle='#fff'; ctx.font='24px sans-serif'; ctx.fillText(`A 发布视频 ${n++}`,20,45); ctx.fillStyle='#ffcd78'; ctx.fillRect(20+(n*7)%250,100,35,35); };
      draw(); drawTimer=setInterval(draw,100); stream=canvas.captureStream(10);
      el('video').srcObject=stream; await el('video').play();
      transceiver=pc.addTransceiver(stream.getVideoTracks()[0],{direction:'sendonly',streams:[stream]});
    } else {
      stream = new MediaStream(); el('video').srcObject=stream;
      pc.ontrack = event => { if (pc !== current) return; stream.addTrack(event.track); el('video').play().catch(e => { el('message').textContent=`收到轨道；点击播放控件：${e.message}`; }); };
      transceiver=pc.addTransceiver('video',{direction:'recvonly'});
    }
    const codecs=RTCRtpSender.getCapabilities('video').codecs.filter(c=>c.mimeType.toLowerCase()==='video/vp8');
    if (!codecs.length || !transceiver.setCodecPreferences) throw new Error('本实验需要浏览器提供 VP8 与 setCodecPreferences。');
    transceiver.setCodecPreferences(codecs);
    await pc.setLocalDescription(await pc.createOffer());
    if (pc.iceGatheringState !== 'complete') await new Promise((resolve,reject)=>{
      const clear=()=>{clearTimeout(timer);current.removeEventListener('icegatheringstatechange',change)};
      const change=()=>{if(current.iceGatheringState==='complete'){clear();resolve()}};
      const timer=setTimeout(()=>{clear();reject(new Error('本实验候选收集超过 10 秒'))},10000);
      current.addEventListener('icegatheringstatechange',change);change();
    });
    const response=await fetch('/api/offer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({role:publishing?'publish':'subscribe',description:pc.localDescription})});
    if (!response.ok) throw new Error(`服务器返回 ${response.status}：${await response.text()}`);
    const answer=await response.json();id=answer.id;await pc.setRemoteDescription(answer.description);
    statTimer=setInterval(()=>stats().catch(e=>{el('message').textContent=e.message}),1000);
  }
  async function action(fn) {
    if (busy) return;busy=true;buttons();
    try {await fn()} catch(e) {el('message').textContent=e.message;try {await cleanup()} catch(closeError) {el('message').textContent+=`；关闭：${closeError.message}`}} finally {busy=false;buttons()}
  }
  el('start').onclick=()=>action(start);
  el('stop').onclick=()=>action(async()=>{await cleanup();el('message').textContent='本页已停止；旧统计保留用于对照，重新启动后生成新连接。'});
  window.addEventListener('pagehide',()=>{if(id) navigator.sendBeacon(`/api/close?id=${encodeURIComponent(id)}`);pc?.close();stream?.getTracks().forEach(t=>t.stop());clearInterval(drawTimer);clearInterval(statTimer)});
  buttons();
})();
