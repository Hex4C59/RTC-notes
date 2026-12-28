'use strict';
(() => {
  const fields = new Set(('id type timestamp kind mediaType codecId transportId trackIdentifier ssrc mid rid bytesReceived packetsReceived packetsLost framesReceived framesDecoded framesDropped keyFramesDecoded bytesSent packetsSent framesEncoded framesSent keyFramesEncoded totalEncodeTime totalDecodeTime jitter jitterBufferDelay jitterBufferEmittedCount jitterBufferTargetDelay concealedSamples totalSamplesReceived concealmentEvents audioLevel selectedCandidatePairId localCandidateId remoteCandidateId state nominated currentRoundTripTime availableOutgoingBitrate candidateType protocol mimeType clockRate channels').split(' '));
  class Recorder {
    constructor(side) { this.side = side; this.generation = 0; this.events = []; this.snapshots = []; this.omitted = { events: 0, snapshots: 0 }; }
    append(kind, row, limit) { this[kind].push(row); if (this[kind].length > limit) { this[kind].shift(); this.omitted[kind]++; } }
    event(name, detail = {}) { this.append('events', { name, tMs: performance.now(), generation: this.generation, ...detail }, 600); }
    newConnection(source, path) { this.generation++; this.event('connection_created', { source, path }); }
    capture(reports, pc, video) {
      const stats = [];
      reports.forEach(report => {
        if (['inbound-rtp', 'outbound-rtp', 'remote-inbound-rtp', 'transport', 'candidate-pair', 'local-candidate', 'remote-candidate', 'codec'].includes(report.type)) {
          const row = {}; for (const [key, value] of Object.entries(report)) if (fields.has(key)) row[key] = value;
          stats.push(row);
        }
      });
      const quality = video.getVideoPlaybackQuality?.();
      this.append('snapshots', { tMs: performance.now(), generation: this.generation,
        connection: pc.connectionState, ice: pc.iceConnectionState, signaling: pc.signalingState,
        player: { paused: video.paused, muted: video.muted, readyState: video.readyState, currentTime: video.currentTime,
          totalVideoFrames: quality?.totalVideoFrames ?? null, droppedVideoFrames: quality?.droppedVideoFrames ?? null }, stats }, 600);
    }
    value() { return { format: 'rtc-study-evidence-v1', side: this.side, browser: navigator.userAgent,
      timeOriginMs: performance.timeOrigin, exportedAt: new Date().toISOString(), omitted: this.omitted, events: this.events, snapshots: this.snapshots }; }
    download() {
      const url = URL.createObjectURL(new Blob([JSON.stringify(this.value(), null, 2)], { type: 'application/json' }));
      const link = document.createElement('a'); link.href = url; link.download = `rtc-${this.side}-${Date.now()}.json`; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  }
  class AVObserver {
    async start(stream, video, recorder) {
      this.video = video; this.recorder = recorder; this.running = true;
      this.canvas = document.createElement('canvas'); this.canvas.width = this.canvas.height = 8;
      this.ctx = this.canvas.getContext('2d', { willReadFrequently: true });
      this.audio = new AudioContext();
      try {
        await this.audio.resume();
        this.source = this.audio.createMediaStreamSource(new MediaStream(stream.getAudioTracks()));
        this.analyser = this.audio.createAnalyser(); this.analyser.fftSize = 1024;
        this.samples = new Float32Array(1024);
        const silent = this.audio.createGain(); silent.gain.value = 0;
        this.source.connect(this.analyser); this.analyser.connect(silent); silent.connect(this.audio.destination);
        this.audioHigh = this.videoHigh = null; // The first observation establishes a baseline, not an onset.
        const pollAudio = () => {
          if (!this.running) return;
          this.analyser.getFloatTimeDomainData(this.samples);
          let sum = 0; for (const value of this.samples) sum += value * value;
          const rms = Math.sqrt(sum / this.samples.length), high = rms > 0.03;
          if (this.audioHigh === false && high) this.recorder.event('av_audio_edge', { rms, audioContextTime: this.audio.currentTime });
          this.audioHigh = high; this.raf = requestAnimationFrame(pollAudio);
        };
        const pollVideo = () => {
          if (!this.running) return;
          this.ctx.drawImage(video, 0, 0, 8, 8);
          const data = this.ctx.getImageData(0, 0, 8, 8).data;
          let r = 0, g = 0, b = 0;
          for (let i = 0; i < data.length; i += 4) { r += data[i]; g += data[i + 1]; b += data[i + 2]; }
          r /= 64; g /= 64; b /= 64;
          const high = g > 100 && g > 1.5 * r && g > 1.5 * b;
          if (this.videoHigh === false && high) this.recorder.event('av_video_edge', { green: g });
          this.videoHigh = high; this.vfc = video.requestVideoFrameCallback(pollVideo);
        };
        if (!video.requestVideoFrameCallback) throw new Error('当前浏览器缺少 requestVideoFrameCallback。');
        this.raf = requestAnimationFrame(pollAudio); this.vfc = video.requestVideoFrameCallback(pollVideo);
        recorder.event('av_observer_started', { fftSize: 1024, audioSampleRate: this.audio.sampleRate, rmsThreshold: 0.03 });
      } catch (error) { await this.stop(); throw error; }
    }
    async stop() {
      this.running = false; cancelAnimationFrame(this.raf);
      if (this.vfc != null) this.video?.cancelVideoFrameCallback?.(this.vfc);
      this.source?.disconnect(); if (this.audio && this.audio.state !== 'closed') await this.audio.close();
      this.recorder?.event('av_observer_stopped');
    }
  }
  window.RTCStudyRecorder = Recorder; window.RTCStudyAVObserver = AVObserver;
})();
