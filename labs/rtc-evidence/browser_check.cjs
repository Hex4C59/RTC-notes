// Optional repeatable checks for the local lab. No device access, no saved SDP.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const testBase = 'http://127.0.0.1:8090';
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
async function status() {
  const response = await fetch(testBase + '/api/stats', {redirect:'error',signal:AbortSignal.timeout(4000)});
  assert.ok(response.ok, 'Start the local teaching server first');
  const json = await response.json();
  assert.ok(Array.isArray(json.subscribers) && typeof json.publisher === 'string','unexpected server');
  return json;
}
async function waitUntil(check, what, seconds=15) {
  const end = Date.now() + seconds * 1000;
  while(Date.now() < end) {
    const answer = await check();
    if(answer) return answer;
    await delay(200);
  }
  throw new Error('Timed out: ' + what);
}
async function frames(page, video) {
  return page.locator(video).evaluate(v => new Promise((resolve, reject) => {
    if (v.paused || v.readyState < 2) return reject(new Error('video paused or no frame'));
    const timer=setTimeout(()=>reject(new Error('missing video callback')),5000);
    v.requestVideoFrameCallback((_,meta)=>{
      clearTimeout(timer);
      resolve({width:v.videoWidth,height:v.videoHeight,presented:meta.presentedFrames});
    });
  }));
}
async function sfu(openPage, write) {
  const before = await status();
  assert.ok(!before.publisher && !before.subscribers.length, 'Use an empty local test room');
  const steps = [], pages = [];
  async function join(role) {
    const page=await openPage('/sfu/?role='+role);
    pages.push(page);
    await start(page);
    return page;
  }
  async function start(page) {
    await page.click('#start');
    await waitUntil(async()=>{
      const text=await page.innerText('#message');
      if (/409|失败|不支持|[Ee]rror/.test(text)) throw new Error(text);
      return /\bconnected\b/.test(text) && (await page.innerText('#stats')).includes('relay');
    },'connected via relay');
  }
  async function leave(page) {
    await page.click('#stop');
    await page.locator('#start:enabled').waitFor({timeout:8000});
  }
  async function progress(page,label) {
    const value=async()=>{
      const text=await page.innerText('#stats');
      const n=/framesDecoded=(\d+)/.exec(text);
      return n ? Number(n[1]) : 0;
    };
    const old=await value();
    const first=await frames(page,'#video');
    const decoded=await waitUntil(async()=>(await value())>old+2 && await value(),label);
    const second=await frames(page,'#video');
    assert.ok(second.presented>first.presented && second.width===320 && second.height===180);
    steps.push({label,old,decoded,first,second,server:await status()});
  }
  try {
    const a=await join('A');
    const pub=(await status()).publisher;
    assert.ok(pub);
    const b=await join('B');
    const id=(await status()).subscribers[0].id;
    const c=await join('C');
    await progress(b,'B joined');
    await progress(c,'C joined');
    const two=await status();
    assert.equal(two.subscribers.length,2);
    assert.ok(two.sourceRtpPackets>0 && two.subscribers.every(s=>s.rtpPacketsSubmitted>0 && s.writeErrors===0));
    const keep=two.subscribers.find(s=>s.id!==id).id;
    const duplicate=await openPage('/sfu/?role=A'); pages.push(duplicate);
    await duplicate.click('#start');
    await waitUntil(async()=>(await duplicate.innerText('#message')).includes('409'),'duplicate publisher');
    assert.equal((await status()).publisher,pub);
    await leave(b);
    await waitUntil(async()=>(await status()).subscribers.length===1,'B removed');
    assert.equal((await status()).subscribers[0].id,keep);
    await progress(c,'C alone');
    await start(b);
    const after=await status();
    assert.equal(after.subscribers.length,2);
    assert.ok(after.subscribers.every(s=>s.id!==id));
    await progress(b,'B new connection');
    await leave(a);
    const final=await waitUntil(async()=>{
      const result=await status();
      return !result.publisher && !result.subscribers.length && result;
    },'server room empty');
    write('sfu',{steps,final,duplicateRejected:409});
    console.log('PASS SFU',steps.map(s=>[s.label,s.old,s.decoded]),'409 and close');
  } finally {
    for (const page of pages.reverse()) {
      if (await page.isEnabled('#stop')) await leave(page);
      await page.close();
    }
  }
}

async function connect(openPage, raw, impaired) {
  const peers=[];
  try {
    for (const side of ['A','B']) {
      const page=await openPage('/two-tabs/?side='+side);
      peers.push(page);
      await page.selectOption('#source',raw && side==='A' ? 'raw':'synthetic');
      await page.selectOption('#path',impaired?'impaired':'relay');
      await page.click('#prepare');
      await waitUntil(async()=>{
        const error=await page.locator('#message').getAttribute('data-error');
        if (error==='true') throw new Error(await page.innerText('#message'));
        return (await page.innerText('#signaling'))==='stable';
      },'prepare media');
    }
    const [a,b]=peers;
    async function exchange(from,to,key) {
      await from.click(key);
      const text=await waitUntil(()=>from.inputValue('#outgoing'),'full local description',20);
      // Use the complete description only in memory. Never save it in the result.
      const lines=JSON.parse(text).description.sdp.split(/\r?\n/).filter(s=>s.startsWith('a=candidate:'));
      assert.ok(lines.length>0 && lines.every(s=>s.includes(' typ relay') && s.split(/\s+/)[4]==='127.0.0.1'),
                'expected only local relay candidates');
      await to.fill('#incoming',text);
    }
    await exchange(a,b,'#offer');
    await exchange(b,a,'#answer');
    await a.click('#accept');
    for (const page of peers) {
      await waitUntil(async()=>(await page.innerText('#connection'))==='connected' &&
          /relay\s*→\s*relay/.test(await page.innerText('#stats')),'selected relay pair');
      await frames(page,'#remote');
    }
    return peers;
  } catch(e) {
    for (const page of peers) await page.close();
    throw e;
  }
}

async function profile(name) {
  const status=name==='status';
  const args=status?{}:{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({profile:name,direction:'up'})};
  const response=await fetch('http://127.0.0.1:3481/'+(status?'status':'profile'),
      {...args,redirect:'error',signal:AbortSignal.timeout(4000)});
  assert.ok(response.ok,'start the local proxy for the weak network exercise');
  const data=await response.json();
  assert.ok(typeof data.generation==='number' && data.counts);
  return data;
}

async function twoTabs(openPage,write,mode) {
  const weak=mode==='weak';
  const sync=mode==='sync';
  if (weak) {
    const current=await profile('status');
    assert.equal(current.profile,'baseline','start with a clean local proxy');
    assert.equal(current.flows,0,'use a private proxy with no existing clients');
  }
  const peers=await connect(openPage,sync,weak);
  const page=peers[1];
  const snapshot=()=>page.evaluate(()=>window.rtcStudyEvidence());
  async function sample() {
    const data=await snapshot(), last=data.snapshots.at(-1);
    if (!last) return null;
    const video=last.stats.find(s=>s.type==='inbound-rtp' && s.kind==='video');
    const audio=last.stats.find(s=>s.type==='inbound-rtp' && s.kind==='audio');
    if(!video || !audio || video.framesDecoded==null) return null;
    return {ms:last.tMs,id:video.id,bytes:video.bytesReceived,decoded:video.framesDecoded,
            audio:audio.bytesReceived,paused:last.player.paused};
  }
  const mark=text=>page.evaluate(note=>{ window.rtcStudyMark(note); return performance.now(); },text);
  const observations=[];
  const stage=async(label,seconds)=>{
    const marked=await mark(label);
    // The first snapshot must be NEWER than the phase boundary, even when the last poll
    // before the change happens to be only a few milliseconds old.
    const first=await waitUntil(async()=>{
      const row=await sample();
      return row && row.ms>=marked && row;
    },'new initial stats');
    await delay(seconds*1000);
    const last=await waitUntil(async()=>{
      const end=await sample();
      return end && end.ms>first.ms && end;
    },label+' second stats');
    assert.equal(last.id,first.id,'track changed during '+label);
    observations.push({label,marked,first,last});
    console.log(label,'video bytes +',last.bytes-first.bytes,'decoded +',last.decoded-first.decoded,
                'paused',last.paused);
    return {first,last};
  };
  try {
    const {first,last}=await stage('baseline',2.5);
    assert.ok(last.bytes>first.bytes && last.audio>first.audio && last.decoded>first.decoded);
    if (sync) {
      await page.click('#av-probe');
      await stage('observe',9);
      await page.click('#av-probe');
      const events=(await snapshot()).events;
      for (const name of ['av_audio_edge','av_video_edge']) {
        const count=events.filter(e=>e.name===name).length;
        console.log(name,count);
        assert.ok(count>=3,'not enough edges for comparison');
      }
    } else if (weak) {
      for (const name of ['delay','jitter','loss','rate','blackhole']) {
        const started=await profile(name);
        const during=await stage(name,4);
        const active=await profile('status');
        observations.at(-1).proxy=active;
        assert.ok(active.counts.up_carried>started.counts.up_carried);
        if (name==='blackhole') {
          assert.ok((active.counts.up_loss_drop||0)>(started.counts.up_loss_drop||0));
          const samples=(await snapshot()).snapshots.filter(r=>r.tMs>=during.first.ms && r.tMs<=during.last.ms);
          const bytes=samples.map(r=>r.stats.find(s=>s.id===during.first.id)?.bytesReceived);
          assert.ok(bytes.length>=3 && bytes.at(-1)!=null && bytes.at(-1)===bytes.at(-2),
                    'need one complete window with no new video bytes');
        }
        const reset=await profile('baseline');
        assert.equal(reset.profile,'baseline');
        const recovery=await stage('recover-'+name,2.5);
        const resume=await waitUntil(async()=>{
          const result=await sample();
          return result && result.id===during.last.id && result.bytes>during.last.bytes &&
                result.decoded>recovery.first.decoded && result;
        },'decode resumed after '+name,18);
        observations.at(-1).confirmed=resume;
        observations.at(-1).displayCallback=await frames(page,'#remote');
        console.log(name,'recovery confirmed in sample',Math.round(resume.ms),'ms from page start');
      }
    } else {
      await page.click('#pause-remote');
      await waitUntil(async()=>(await sample())?.paused,'pause');
      const stopped=await stage('paused',3);
      assert.ok(stopped.last.paused && stopped.last.bytes>stopped.first.bytes);
      await page.click('#pause-remote');
      await waitUntil(async()=>(await sample())?.paused===false,'resume');
      await frames(page,'#remote');
      const replay=await stage('resumed',2.5);
      assert.ok(replay.last.decoded>replay.first.decoded);
    }
    console.log('PASS',mode);
  } finally {
    if (weak) await profile('baseline');
    for(const item of peers) {
      await item.click('#stop');
      await waitUntil(async()=>(await item.innerText('#connection'))==='未创建','stop');
    }
    write(mode+'-b',await snapshot());
    write(mode+'-stages',observations);
    await Promise.all(peers.map(p=>p.close()));
  }
}

async function boardExercise(openPage, write) {
  // Reuse both tabs across calls to check that stale messages cannot advance a new whiteboard.
  const peers = [], results = [];
  const state = page => page.evaluate(() => {
    const text = id => document.getElementById('board-'+id).textContent;
    const disabled = id => document.getElementById('board-'+id).disabled;
    return {received:Number(text('requests')),drawn:Number(text('count')),
            last:Number(text('confirmed')),state:text('status'),
            request:!disabled('new'),retry:!disabled('retry')};
  });
  try {
    for(let round=1; round<=2; round++) {
      let i=0;
      const start = async url => {
        const page = round===1 ? await openPage(url) : peers[i];
        if(round===1) peers.push(page);
        if(i++===0) await page.check('#board-enable');
        else assert.ok(await page.isHidden('#board-option'));
        return page;
      };
      const [a,b] = await connect(start,false,false);
      for (const page of [a,b]) {
        await waitUntil(async()=> (await state(page)).state === 'open', 'data channel');
        assert.deepEqual(await state(page), {received:0,drawn:0,last:0,state:'open',request:true,retry:false});
      }
      const first = await frames(b,'#remote');
      await b.check('#board-skip');
      await a.click('#board-new');
      await waitUntil(async()=> (await state(b)).drawn===1,'receiver applied once');
      assert.ok(!await b.isChecked('#board-skip'));
      const missing = [await state(a),await state(b)];
      assert.ok(!missing[0].request && missing[0].retry && missing[0].last===0);
      assert.equal(missing[1].received,1);
      await a.click('#board-retry');
      await waitUntil(async()=> (await state(a)).last===1,'duplicate acknowledged');
      const repeated = [await state(a),await state(b)];
      assert.equal(repeated[1].drawn,1);
      assert.equal(repeated[1].received,2);
      assert.ok(repeated[0].request && !repeated[0].retry);
      assert.equal(await b.locator('#strokes').innerText(),'│');
      await Promise.all([a.click('#board-new'),b.click('#board-new')]);
      await waitUntil(async()=> (await state(a)).last===2 && (await state(b)).last===1,
                      'independent numbering');
      const both = [await state(a),await state(b)];
      assert.ok(both[0].drawn===1 && both[1].drawn===2);
      const again = await frames(b,'#remote');
      assert.ok(again.presented > first.presented);
      for(const width of [320,390,1280]) {
        await a.setViewportSize({width,height:835});
        const actual = await a.evaluate(()=>document.documentElement.scrollWidth);
        assert.ok(actual<=width, 'page '+actual+' overflows '+width);
      }
      for (const page of [a,b]) {
        await page.click('#stop');
        await waitUntil(async()=> (await page.innerText('#connection'))==='未创建','stop');
        assert.equal((await state(page)).state,'已关闭');
        assert.ok(await page.isDisabled('#board-retry') && await page.isDisabled('#board-new'));
        assert.equal(await page.inputValue('#outgoing'),'');
        assert.equal(await page.inputValue('#incoming'),'');
      }
      results.push({round,missing,repeated,both,first,again});
      console.log('PASS board round',round, '2 requests, 1 effect. Final receipts',both.map(x=>x.last));
    }
    write('board',results);
  } finally {
    await Promise.all(peers.map(p=>p.close()));
  }
}

async function rawExercise(openPage, write) {
  // In these two checks only, emulate the file response in the isolated test page.
  const errors = [];
  for (const reason of ['missing', 'truncated']) {
    const page=await openPage('/two-tabs/?side=A');
    try {
      await page.route(testBase+'/raw/sample.yuv', async route=>{
        if (reason==='missing') return route.fulfill({status:404,body:'no example'});
        const response=await route.fetch();
        const data=await response.body();
        assert.equal(data.length,1728000,'expected generated YUV');
        return route.fulfill({status:200,contentType:'application/octet-stream',body:data.subarray(0,864000)});
      });
      await page.selectOption('#source','raw');
      await page.selectOption('#path','relay');
      await page.click('#prepare');
      await waitUntil(async()=>(await page.locator('#message').getAttribute('data-error'))==='true',
                      'reject '+reason+' input',6);
      const detail=await page.innerText('#message');
      assert.match(detail,reason==='missing'?/sample.yuv.*404/:/长度不符合/);
      assert.equal(await page.locator('#local').evaluate(v=>v.srcObject==null),true);
      assert.equal(await page.locator('#offer').isDisabled(),true);
      errors.push({injected:reason,detail});
    } finally { await page.close(); }
  }
  const peers=await connect(openPage,true,false);
  try {
    const [a,b]=peers;
    const read=async () => {
      const stats=await b.innerText('#stats');
      const detail=await frames(b,'#remote');
      assert.equal(detail.width,320);
      assert.equal(detail.height,180);
      const count=/视频累计解码帧：(\d+)/.exec(stats);
      assert.ok(count && /relay\s*→\s*relay/.test(stats), 'waiting for the video decoder');
      return {...detail, decoded:Number(count[1])};
    };
    const before=await read();
    await delay(2650);
    const after=await read();
    assert.ok(after.decoded>before.decoded && after.presented>before.presented);
    for (const page of [a,b]) await page.click('#stop');
    for (const page of [a,b]) {
      await page.locator('#prepare:enabled').waitFor({timeout:5000});
      assert.equal(await page.locator('#local').evaluate(v=>v.srcObject==null), true);
    }
    const result={errors,before,after,scope:'A file source, B synthetic; callbacks only; no physical display'};
    write('raw',result);
    console.log('PASS raw',JSON.stringify(result));
  } finally { for(const page of peers) await page.close(); }
}

async function main() {
  const [mode,folder] = process.argv.slice(2);
  if (!folder || !['sfu','pause','sync','weak','board','raw'].includes(mode))
    throw new Error('usage: node browser_check.cjs {sfu|pause|sync|weak|board|raw} NEW_DIRECTORY');
  const {chromium}=require('playwright-core');
  const dir=path.resolve(folder);
  const write=(name,data)=>fs.writeFileSync(path.join(dir,name+'.json'),JSON.stringify(data,null,2),
        {encoding:'utf8',flag:'wx'});
  await status();
  fs.mkdirSync(dir,{recursive:false});
  const executablePath=process.env.RTC_CHROME;
  const browser=await chromium.launch({
    ...(executablePath ? {executablePath} : {channel:'chrome'}),
    headless:true,
    args:['--disable-background-networking','--disable-component-update','--disable-sync',
          '--mute-audio','--disable-default-apps','--no-first-run','--use-fake-device-for-media-stream',
          '--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-proxy-server']
  });
  try {
    const ctx=await browser.newContext({permissions:[],locale:'zh-CN',serviceWorkers:'block'});
    await ctx.route('**/*',route=>new URL(route.request().url()).origin===testBase?
          route.continue():route.abort());
    const errors=[];
    const openPage=async suffix=>{
      const page=await ctx.newPage();
      page.setDefaultTimeout(12000);
      page.on('pageerror',e=>errors.push(e.message));
      const response=await page.goto(testBase+suffix);
      assert.ok(response.ok(),'missing local lab page');
      return page;
    };
    console.log('Chrome',browser.version());
    write('environment',{mode,chrome:browser.version(),node:process.version,platform:process.platform,
          scope:'generated video, local relay, no physical device'});
    if(mode==='sfu') await sfu(openPage,write);
    else if(mode==='board') await boardExercise(openPage,write);
    else if(mode==='raw') await rawExercise(openPage,write);
    else await twoTabs(openPage,write,mode);
    assert.deepEqual(errors,[]);
  } finally {
    await browser.close();
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
