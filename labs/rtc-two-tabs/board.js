// One ordered, reliable channel. Each direction has its own sequence of strokes.
// At most one unacknowledged request per sender, and no replay across calls.
'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const label = 'board-v1';
  const high = 2048; // Teaching limit in application bytes, not a browser default.
  window.createStudyBoard = (pc, side, log) => {
    let channel = null;
    let closed = false;
    let pending = 0, confirmed = 0, applied = 0, arrivals = 0;
    const say = text => {
      $('board-msg').textContent = text;
      log('白板练习　' + text);
    };
    const render = () => {
      const open = !closed && channel?.readyState === 'open';
      const ready = open && channel.bufferedAmount < high;
      $('board-status').textContent = closed ? '已关闭' : (channel?.readyState || '未开启');
      $('board-count').textContent = String(applied);
      $('strokes').textContent = '│'.repeat(Math.min(applied, 16));
      $('board-requests').textContent = String(arrivals);
      $('board-confirmed').textContent = String(confirmed);
      $('board-pending').textContent = pending ? '等待第 ' + pending + ' 号确认' : '没有待确认请求';
      $('board-new').disabled = !ready || !!pending;
      $('board-retry').disabled = !ready || !pending;
      $('board-skip').disabled = !open;
    };
    const send = (kind, id) => {
      if (closed || channel?.readyState !== 'open' || channel.bufferedAmount >= high) return false;
      try {
        channel.send(JSON.stringify({kind, id}));
        return true;
      } catch {
        return false;
      }
    };
    function request(retry) {
      if (closed || retry !== Boolean(pending)) return;
      const id = pending || confirmed + 1;
      if (!send('draw', id)) {
        say('本机未能提交这次请求。先查通道状态和发送缓冲。');
      } else {
        pending = id;
        say((retry ? '重发' : '提交') + '第 ' + id + ' 号。等待对方确认。');
      }
      render();
    }
    function receive(event) {
      if (closed || event.target !== channel) return;
      let msg;
      try {
        if (typeof event.data !== 'string' || event.data.length > 128) return;
        msg = JSON.parse(event.data);
      } catch { return; }
      if (!Number.isSafeInteger(msg?.id) || msg.id < 1) return;
      if (msg.kind === 'ack') {
        if (pending !== msg.id) return;
        confirmed = pending;
        pending = 0;
        say('收到对方对第 ' + confirmed + ' 号的确认。');
      } else if (msg.kind === 'draw') {
        if (msg.id > applied + 1) return;
        arrivals++;
        const fresh = msg.id === applied + 1;
        if (fresh) applied++;
        const action = fresh ? '画了一笔。' : '这个编号已执行，不再画。';
        let result;
        if ($('board-skip').checked) {
          $('board-skip').checked = false;
          result = '按练习设定，这次不发确认。';
        } else {
          result = send('ack', msg.id) ? '已提交确认。' : '没能提交确认。可让对端重试原编号。';
        }
        say('收到第 ' + msg.id + ' 号。' + action + result);
      }
      render();
    }
    function attach(c) {
      if (closed || channel || c.label !== label || !c.ordered ||
          c.maxPacketLifeTime !== null || c.maxRetransmits !== null) {
        c.close();
        return;
      }
      channel = c;
      c.bufferedAmountLowThreshold = high / 2;
      c.onbufferedamountlow = render;
      c.onmessage = receive;
      c.onopen = () => { say('通道已打开。让对方先勾选“不回下一次确认”，再点“请对方画一笔”。'); render(); };
      c.onclose = () => { say('通道已关闭。若还有未确认的请求，仅凭本页无法确定是否已执行。'); render(); };
      c.onerror = () => { say('数据通道异常。展开状态日志查看前一步。'); render(); };
      if (c.readyState === 'open') c.onopen();
      render();
    }
    $('board-skip').checked = false;
    $('board-msg').textContent = '要练习时，在 A 页准备媒体前勾选白板。';
    $('board-new').onclick = () => request(false);
    $('board-retry').onclick = () => request(true);
    if (side === 'A' && $('board-enable').checked) {
      $('board-msg').textContent = '先把这次提议和答复传给对方。';
      attach(pc.createDataChannel(label, {ordered: true}));
    }
    pc.ondatachannel = event => attach(event.channel);
    render();
    return () => {
      closed = true;
      pc.ondatachannel = null;
      if (channel) {
        channel.onmessage = channel.onopen = channel.onbufferedamountlow = null;
        channel.onerror = channel.onclose = null;
        channel.close();
      }
      $('board-new').onclick = $('board-retry').onclick = null;
      $('board-skip').checked = false;
      $('board-msg').textContent = '本轮已结束。下一次准备时清零，旧请求不会带进新通话。';
      render();
    };
  };
})();
