// 仅接受本讲义的固定原始格式；文件自身不包含尺寸、帧率或色彩元数据。
export async function createRawMedia() {
  const width = 320, height = 180, fps = 10, count = 20;
  const frameBytes = width * height * 3 / 2;
  const load = async name => {
    const response = await fetch(`/raw/${name}`);
    if (!response.ok) throw new Error(`读取 ${name} 失败（${response.status}）。检查教学服务器的 -raw-dir。`);
    return new Uint8Array(await response.arrayBuffer());
  };
  const [yuv, pcm] = await Promise.all([load('sample.yuv'), load('sample.pcm')]);
  if (yuv.length !== frameBytes * count || pcm.length !== 48000 * 2 * 2) throw new Error('原始文件长度不符合本实验固定格式。请按讲义重新生成两个文件。');
  const canvas = document.createElement('canvas'); canvas.width = width; canvas.height = height;
  const ctx = canvas.getContext('2d'); const image = ctx.createImageData(width, height);
  const clamp = v => Math.max(0, Math.min(255, Math.round(v)));
  const draw = n => {
    const base = n * frameBytes, u = base + width * height, v = u + width * height / 4;
    for (let row = 0; row < height; row++) for (let col = 0; col < width; col++) {
      const y = 1.164383 * (yuv[base + row * width + col] - 16);
      const c = Math.floor(row / 2) * (width / 2) + Math.floor(col / 2);
      const cb = yuv[u + c] - 128, cr = yuv[v + c] - 128, i = (row * width + col) * 4;
      image.data[i] = clamp(y + 1.596027 * cr);
      image.data[i + 1] = clamp(y - 0.391762 * cb - 0.812968 * cr);
      image.data[i + 2] = clamp(y + 2.017232 * cb); image.data[i + 3] = 255;
    }
    ctx.putImageData(image, 0, 0);
  };
  draw(0);
  const stream = canvas.captureStream(fps);
  const audio = new AudioContext();
  let source, timer;
  try {
    await audio.resume();
    const buffer = audio.createBuffer(1, pcm.length / 2, 48000);
    const samples = buffer.getChannelData(0); const view = new DataView(pcm.buffer, pcm.byteOffset, pcm.byteLength);
    for (let i = 0; i < samples.length; i++) samples[i] = view.getInt16(i * 2, true) / 32768;
    source = audio.createBufferSource(); source.buffer = buffer; source.loop = true;
    const destination = audio.createMediaStreamDestination(); source.connect(destination); source.start();
    destination.stream.getAudioTracks().forEach(track => stream.addTrack(track));
    const start = performance.now(); let prior = 0;
    timer = setInterval(() => {
      const n = Math.floor((performance.now() - start) * fps / 1000) % count;
      if (n !== prior) { draw(n); prior = n; }
    }, 20); // 根据经过时间选帧；不在每次 tick 中无条件推进一帧。
    return { stream, close: async () => {
      clearInterval(timer); stream.getTracks().forEach(t => t.stop()); source.stop(); await audio.close();
    } };
  } catch (error) {
    clearInterval(timer); stream.getTracks().forEach(t => t.stop()); if (source) source.stop(); await audio.close(); throw error;
  }
}
