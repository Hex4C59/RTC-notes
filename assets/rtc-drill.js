'use strict';
(() => {
const drills = {
  1: {
    ask: '你问“到哪了”，朋友听到后立刻回答。只算两句声音各自从说出到被听到的延迟，不计说话和反应时间。去程要 1 秒，什么时候能听见回复？',
    label:'让回复走得快一些或慢一些',
    choices: ['回来要 2 秒','回来要 1 秒','回来要 4 秒'],
    solve: i => {
      const back = [2,1,4][i];
      return ['1 ＋ ' + back + ' ＝ ' + (1 + back) + ' 秒', '你等到了两段时间。对方先等你的问题，你再等回复。每个字都听得清楚，接话也可能费劲。'];
    }
  },
  2: {
    ask:'三个包按 7、8、9 发出。先收到 7、9，假设第 8 包必须在电脑时钟 40 毫秒之前到达才能用。第 9 包已经到了，要提前播吗？',
    label:'第 8 包什么时候到',
    choices:['第 25 毫秒','第 40 毫秒','第 58 毫秒'],
    solve: i => {
      const t = [25,40,58][i];
      return [t < 40 ? '还剩 ' + (40 - t) + ' 毫秒，可以按 7、8、9 播' : '第 8 包没有在第 40 毫秒之前到达',
        (t < 40 ? '先到的 9 可以暂存。' : '本题把边界定为严格早于。缺的这一段要另作处理。') + '不能因为 9 到得早，就把它的声音提前到 8 的位置。'];
    }
  },
  3: {
    ask:'同一条连续发包的流，收到 80、82。下一次记录多了一个包。还缺 81 吗？只讨论眼前这段记录。',
    label:'下一次又收到',
    choices:['82 号包','81 号包','84 号包'],
    solve: i => [
      ['收到 80、82、82，还缺 81。','收到 80、82、81，缺口补齐。','收到 80、82、84，缺 81 和 83。'][i],
      ['又来一个 82 是重复。三个到达记录只有两个不同的编号。','81 比 82 晚到。还要查播放截止时间，才能判断用没用上它。','缺两个编号，原因还不清楚。接着看是晚到、被丢弃，还是一直没收到。'][i]
    ]
  },
  4: {
    ask:'电脑里截到一块声音数据。只看它本身，能按 RTP 的规则读出序列号吗？假设每步都只保存本步输出。',
    label:'在哪一步保存',
    choices:['刚采集的 PCM','编码出的 Opus packet','打包好的 RTP 包'],
    solve: i => [
      ['还没有序列号。','还没有 RTP 序列号。','有，在 RTP 头里。'][i],
      ['PCM 是表示声音大小的一串采样值，还没编码。','Opus 把采样值压缩。名称中的 packet 指一份编码结果。','打包器给编码结果加上 RTP 头，接收端用序列号辨认包的顺序。'][i]
    ]
  },
  5: {
    ask:'沿用课里的五段耗时。原来合计 220 毫秒，只改发送前排队这一段，现在从采完到听见要多久？',
    label:'发送端等多久',
    choices:['20 毫秒','80 毫秒','100 毫秒'],
    solve: i => {
      const t = [20,80,100][i];
      return ['220 − 80 ＋ ' + t + ' ＝ ' + (140 + t) + ' 毫秒',
        '先去掉原来的 80 毫秒。其他四段合计 30 ＋ 25 ＋ 70 ＋ 15 ＝ 140 毫秒。不要再加上一次网络往返。'];
    }
  },
  6: {
    ask:'现在排着 2 个包。每 20 毫秒先入队，再最多发走 3 个，一共走三步。每一步结束后还剩多少包？',
    label:'每步新到多少',
    choices:['1 个','3 个','5 个'],
    solve: i => {
      let queue = 2;
      const rows = [], sent = [];
      for (let j=0; j<3; j++) {
        queue += [1,3,5][i];
        const take = Math.min(3,queue);
        queue -= take;
        rows.push(queue);
        sent.push(take);
      }
      return ['每步剩余 ' + rows.join('、') + ' 个包','三步分别发走 ' + sent.join('、') + ' 个。队列不够 3 个时只能发走实际有的包。'];
    }
  },
  7: {
    ask:'301 在第 35 毫秒到达，处理要 4 毫秒。若允许刚好准备好就播放，最早可用的时刻是多少？',
    label:'301 计划何时开始播放',
    choices:['第 38 毫秒','第 39 毫秒','第 55 毫秒'],
    solve: i => deadline(35,4,[38,39,55][i])
  },
  8: {
    ask:'第 50 毫秒要开始播 301。只在没及时收到时使用 PLC，没有其他恢复方式。假设处理瞬间完成且允许恰好赶上。那一段的声音从哪来？',
    label:'301 何时到',
    choices:['第 45 毫秒','第 50 毫秒','第 65 毫秒'],
    solve: i => [i < 2 ? '可以使用 301 自己的数据。' : '使用 PLC 生成替代声音。',
      i < 2 ? '本题允许在第 50 毫秒收到就用。现实里要提前留足解码和输出时间。' : '第 50 毫秒还拿不到原包。即使后来听上去很连贯，也不能证明那一段正常解码了。']
  },
  9: {
    ask:'发现缺口时记作 0 毫秒。请求过去要 15 毫秒，手机处理 10 毫秒，数据回来要 25 毫秒，电脑准备 5 毫秒。第 60 毫秒要用，恰好赶上也算。来得及吗？',
    label:'电脑发现缺口后等多久才发请求',
    choices:['等 5 毫秒','立即请求','等 6 毫秒'],
    solve: i => {
      const wait = [5,0,6][i];
      const [a,b] = deadline(wait + 50,5,60);
      return [a,'到达时刻是 ' + wait + ' ＋ 15 ＋ 10 ＋ 25 ＝ ' + (wait+50) + ' 毫秒。' + b];
    }
  },
  10: {
    ask:'301 没到。第 60 毫秒要播它，恢复需 5 毫秒，允许刚好赶上。302 能帮上忙吗？',
    label:'后一个包的情况',
    choices:['没带恢复信息，提前到','带了，第 55 毫秒到','带了，第 56 毫秒到'],
    solve: i => i === 0 ? ['仅靠这个包，无法用带内 FEC 恢复。','到得早只满足时间条件。先确认编码器确实给 301 留了恢复信息。'] : deadline(54+i,5,60)
  },
  11: {
    ask:'起初积压 10 kbit。每秒总共最多发 40 kbit，其他开销占 8 kbit。新来数据均匀、没有丢弃。两秒后还剩多少？',
    label:'每秒新加入的编码数据',
    choices:['24 kbit','32 kbit','36 kbit'],
    solve: i => {
      const x = [24,32,36][i];
      const end = Math.max(0,10 + 2*(x+8-40));
      return ['每秒新来 ' + x + ' ＋ 8 ＝ ' + (x+8) + ' kbit。两秒后剩 ' + end + ' kbit。',
        ['每秒能多发 8 kbit，10 ÷ 8 ＝ 1.25 秒就清完旧积压，队列不会变成负数。','每秒发 40 kbit 的同时又新来 40 kbit。旧包走了，新包仍在等。','每秒多 4 kbit，两秒又多 8 kbit。记得加回一开始的 10 kbit。'][i]];
    }
  },
  12: {
    ask:'同样是收到了 6000 字节。按同一范围统计，平均接收吞吐率是多少？能看出网络上限吗？',
    label:'收这批数据花了多久',
    choices:['1 秒','2 秒','半秒'],
    solve: i => {
      const seconds = [1,2,0.5][i];
      return ['6000 × 8 ÷ ' + seconds + ' ÷ 1000 ＝ ' + (48 / seconds) + ' kbit/s',
        '每字节有 8 bit。先换成 bit，再除以秒数，最后把 bit/s 换成 kbit/s。还要查发送量、排队和后续反馈，不能从这批接收量认定上限。'];
    }
  },
  13: {
    ask:'两个包隔 20 毫秒发。接收端先后读到 200、230 毫秒，时钟走速相同。现在只把接收端的每个读数整体平移，后一包多花多久？',
    label:'接收端两次读数',
    choices:['200 和 230 毫秒','1200 和 1230 毫秒','80 和 110 毫秒'],
    solve: i => {
      const x = [200,1200,80][i];
      return ['(' + (x + 30) + ' − ' + x + ') − 20 ＝ 10 毫秒','两次读数一起加上或减去同样长的时间，不会改变它们的间隔。这里只比较两包的耗时，不知道每包的绝对耗时。'];
    }
  },
  14: {
    ask:'五个包相隔 20 毫秒发出，按顺序收到，沿用上面的时钟条件。每个包和第一个比，多花了几毫秒？',
    label:'四个到达间隔，单位为毫秒',
    choices:['24、16、24、16','24、24、24、24','24、20、20、20'],
    solve: i => {
      const steps = [[24,16,24,16],[24,24,24,24],[24,20,20,20]][i];
      const timeline = [0];
      for (const t of steps) timeline.push(timeline[timeline.length-1] + t - 20);
      return ['相对第一个包变化 ' + timeline.join('、') + ' 毫秒。',
        '每步用到达间隔减 20，再加到前面的结果上。' + ['两次增加随后都抵消了。','每步都多花 4 毫秒。要继续查哪里在等。','只在第一步多花 4 毫秒，之后保持在这个水平，没有继续变慢。'][i]];
    }
  }
};

function deadline(arrival, process, due) {
  const finish = arrival + process;
  const answer = finish > due ? '晚了 ' + (finish-due) + ' 毫秒，赶不上。'
    : finish === due ? '恰好赶上，没有多余时间。' : '能赶上，还剩 ' + (due-finish) + ' 毫秒。';
  return ['第 ' + arrival + ' 毫秒到达。' + arrival + ' ＋ ' + process + ' ＝ ' + finish + ' 毫秒时可用。', '计划在第 ' + due + ' 毫秒播放。' + answer];
}

document.querySelectorAll('[data-change]').forEach(box => {
  const drill = drills[box.dataset.change];
  const select = box.querySelector('select');
  const out = box.querySelector('output');
  box.querySelector('[data-question]').textContent = drill.ask;
  box.querySelector('label').textContent = drill.label;
  drill.choices.forEach((choice,i) => select.add(new Option(choice, String(i))));
  select.addEventListener('change', () => out.replaceChildren());
  box.querySelector('button').addEventListener('click', () => {
    const [result, why] = drill.solve(Number(select.value));
    const numbers = document.createElement('strong');
    numbers.dataset.numbers = '';
    numbers.textContent = result;
    out.replaceChildren(numbers, document.createTextNode(why));
  });
  box.hidden = false;
});
})();
