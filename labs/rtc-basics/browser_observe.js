/* Teaching observations using current browser WebRTC APIs and canvas sources.
 * No camera/microphone permission, business signaling server or TURN. */
'use strict';
function redactSdp(sdp) {
  return sdp.split(/\r?\n/).filter(line => line && !line.startsWith('a=candidate:') && !line.startsWith('a=ssrc'))
    .map(line => {
      if (line.startsWith('o=')) return 'o=- <session-id> <version> IN IP4 <address>';
      if (line.startsWith('c=')) return 'c=IN IP4 <address>';
      if (line.startsWith('a=ice-ufrag:')) return 'a=ice-ufrag:<redacted>';
      if (line.startsWith('a=ice-pwd:')) return 'a=ice-pwd:<redacted>';
      if (line.startsWith('a=fingerprint:')) return 'a=fingerprint:sha-256 <redacted>';
      if (line.startsWith('a=msid:')) return 'a=msid:<stream-id> <track-id>';
      return line;
    }).join('\n');
}
async function runRtcObservations() {
  const report = {scope: 'browser APIs; one-page direct connection and synthetic canvas video; no physical devices',
    version: navigator.userAgent, exchange: [], collision: [], errors: [], media: {}};
  const pcs = [], sources = [], elements = [];
  function pc() { const value = new RTCPeerConnection({iceServers: []}); pcs.push(value); return value; }
  function source(color) {
    const canvas = document.createElement('canvas'); canvas.width = 320; canvas.height = 180;
    const ctx = canvas.getContext('2d');
    const draw = () => { ctx.fillStyle = color; ctx.fillRect(0, 0, 320, 180); };
    draw();
    const stream = canvas.captureStream(10);
    const value = {stream, track: stream.getVideoTracks()[0], timer: setInterval(draw, 100)};
    sources.push(value); return value;
  }
  function cleanup() {
    for (const value of pcs) value.close();
    for (const value of sources) { clearInterval(value.timer); value.track.stop(); }
    for (const element of elements) { element.pause(); element.srcObject = null; element.remove(); }
  }
  const snap = (target, action, a, b) => target.push({action, A: a.signalingState, B: b.signalingState});
  try {
    const a = pc(), b = pc();
    a.addTransceiver('audio', {direction: 'sendrecv'});
    a.addTransceiver('video', {direction: 'sendrecv'});
    b.addTransceiver('audio', {direction: 'recvonly'});
    b.addTransceiver('video', {direction: 'recvonly'});
    snap(report.exchange, 'created', a, b);
    const offer = await a.createOffer();
    report.offer_redacted = redactSdp(offer.sdp);
    snap(report.exchange, 'A.createOffer completed', a, b);
    await a.setLocalDescription(offer); snap(report.exchange, 'A.setLocalDescription offer', a, b);
    await b.setRemoteDescription(offer); snap(report.exchange, 'B.setRemoteDescription offer', a, b);
    const answer = await b.createAnswer(); report.answer_redacted = redactSdp(answer.sdp);
    snap(report.exchange, 'B.createAnswer completed', a, b);
    await b.setLocalDescription(answer); snap(report.exchange, 'B.setLocalDescription answer', a, b);
    await a.setRemoteDescription(answer); snap(report.exchange, 'A.setRemoteDescription answer', a, b);
    a.close(); b.close(); snap(report.exchange, 'both closed', a, b);
    try { await a.setRemoteDescription(answer); }
    catch (error) { report.errors.push({case: 'description_after_close', name: error.name}); }
    const early = pc();
    try { await early.addIceCandidate({candidate: 'candidate:1 1 UDP 2122260223 127.0.0.1 50000 typ host', sdpMid: '0', sdpMLineIndex: 0}); }
    catch (error) { report.errors.push({case: 'candidate_before_remote_description', name: error.name}); }
    early.close();
    const impolite = pc(), polite = pc();
    impolite.addTransceiver('audio'); polite.addTransceiver('audio');
    const io = await impolite.createOffer(), po = await polite.createOffer();
    await impolite.setLocalDescription(io); await polite.setLocalDescription(po);
    snap(report.collision, 'both have local offer', impolite, polite);
    // Serialized teaching policy, not a complete production perfect-negotiation implementation.
    snap(report.collision, 'A ignores colliding offer', impolite, polite);
    await polite.setLocalDescription({type: 'rollback'});
    snap(report.collision, 'B explicitly rolls back', impolite, polite);
    await polite.setRemoteDescription(io);
    snap(report.collision, 'B applies A offer', impolite, polite);
    const resolved = await polite.createAnswer(); await polite.setLocalDescription(resolved);
    await impolite.setRemoteDescription(resolved);
    snap(report.collision, 'both finish chosen exchange', impolite, polite);
    impolite.close(); polite.close();

    const send = pc(), receive = pc(), red = source('#f00000'), blue = source('#0000f0');
    const sender = send.addTrack(red.track, red.stream);
    const video = document.createElement('video'); video.muted = true; video.playsInline = true;
    video.width = 320; video.height = 180; document.body.append(video); elements.push(video);
    let remoteTrack, trackEvents = 0;
    receive.ontrack = event => { remoteTrack = event.track; trackEvents++; video.srcObject = new MediaStream([event.track]); };
    const sendPending = [], receivePending = [], candidateErrors = [];
    function forward(from, to, pending) {
      from.onicecandidate = event => {
        if (!event.candidate) return;
        if (!to.remoteDescription) pending.push(event.candidate);
        else to.addIceCandidate(event.candidate).catch(error => candidateErrors.push(error.name));
      };
    }
    forward(send, receive, receivePending); forward(receive, send, sendPending);
    const mediaOffer = await send.createOffer(); await send.setLocalDescription(mediaOffer);
    await receive.setRemoteDescription(mediaOffer);
    for (const candidate of receivePending.splice(0)) await receive.addIceCandidate(candidate);
    const mediaAnswer = await receive.createAnswer(); await receive.setLocalDescription(mediaAnswer);
    await send.setRemoteDescription(mediaAnswer);
    for (const candidate of sendPending.splice(0)) await send.addIceCandidate(candidate);
    const canvas = document.createElement('canvas'); canvas.width = 1; canvas.height = 1;
    const ctx = canvas.getContext('2d', {willReadFrequently: true});
    async function awaitColor(channel) {
      return new Promise((resolve, reject) => {
        const deadline = setTimeout(() => {
          if (handle !== undefined) video.cancelVideoFrameCallback(handle);
          reject(new Error('remote synthetic color timeout'));
        }, 10000);
        let handle;
        function frame() {
          ctx.drawImage(video, 0, 0, 1, 1);
          const rgb = Array.from(ctx.getImageData(0, 0, 1, 1).data).slice(0, 3);
          if (rgb[channel] > 150 && rgb[2-channel] < 80) { clearTimeout(deadline); resolve(rgb); }
          else handle = video.requestVideoFrameCallback(frame);
        }
        handle = video.requestVideoFrameCallback(frame);
        video.play().catch(error => { clearTimeout(deadline); if (handle !== undefined) video.cancelVideoFrameCallback(handle); reject(error); });
      });
    }
    const redPixel = await awaitColor(0);
    const originalRemoteTrack = remoteTrack;
    await sender.replaceTrack(blue.track);
    report.media.old_track_after_replace = red.track.readyState;
    report.media.new_track_after_replace = blue.track.readyState;
    red.track.stop();
    const bluePixel = await awaitColor(2);
    report.media.red_pixel = redPixel; report.media.blue_pixel = bluePixel;
    report.media.same_receiver_track = originalRemoteTrack === remoteTrack;
    report.media.ontrack_events = trackEvents;
    report.media.signaling_after_replace = send.signalingState;
    report.media.candidate_errors = candidateErrors;
    for (const stat of (await receive.getStats()).values()) {
      if (stat.type === 'inbound-rtp' && stat.kind === 'video') report.media.frames_decoded = stat.framesDecoded;
    }
    send.close(); receive.close();
    report.media.local_track_after_pc_close = blue.track.readyState;
    blue.track.stop(); report.media.local_track_after_explicit_stop = blue.track.readyState;
    report.media.sender_pc_after_close = send.signalingState;
    report.media.receiver_pc_after_close = receive.signalingState;
    return report;
  } finally {
    cleanup();
    report.cleanup = {peer_connections: pcs.length, source_timers: sources.length,
      all_pcs_closed: pcs.every(value => value.signalingState === 'closed'),
      all_source_tracks_ended: sources.every(value => value.track.readyState === 'ended')};
  }
}
window.runRtcObservations = runRtcObservations;
const button = document.querySelector('#run');
if (button) button.addEventListener('click', async () => {
  button.disabled = true; document.querySelector('#download').disabled = true;
  const output = document.querySelector('#output'); output.textContent = '正在观察协商与合成视频，请稍候。';
  try {
    window.lastRtcObservation = await runRtcObservations();
    output.textContent = JSON.stringify(window.lastRtcObservation, null, 2);
    document.querySelector('#download').disabled = false;
  } catch (error) { output.textContent = `${error.name}: ${error.message}`; }
  finally { button.disabled = false; }
});
const download = document.querySelector('#download');
if (download) download.addEventListener('click', () => {
  const blob = new Blob([JSON.stringify(window.lastRtcObservation, null, 2)], {type: 'application/json'});
  const url = URL.createObjectURL(blob), a = document.createElement('a');
  a.href = url; a.download = 'rtc-api-observations.json'; a.click(); setTimeout(() => URL.revokeObjectURL(url), 0);
});
