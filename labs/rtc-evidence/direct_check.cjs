// Optional direct browser test. Serve only synthetic lab files on an ephemeral loopback port.
// No SDP, account information, or ICE credential is written to the report.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const assert = require('node:assert/strict');
const {chromium} = require('playwright-core');
const seen = [], errors = [];
const target = process.argv[2];
if (!target || fs.existsSync(target)) throw Error('请指定一个尚不存在的报告文件名。');
const publicFiles = new Map();
for (const [name, files] of [
  ['rtc-two-tabs',['index.html','app.js','board.js','style.css','evidence.js']],
  ['rtc-basics',['index.html','browser_observe.js']]
]) {
  for (const file of files) {
    const bytes = fs.readFileSync(path.join(__dirname,'..',name,file));
    const mime = {'.html':'text/html','.css':'text/css','.js':'text/javascript'}[path.extname(file)];
    publicFiles.set('/labs/'+name+'/'+(file==='index.html' ? '' : file),{bytes,mime});
  }
}
const server = http.createServer((req,res)=>{
  const item = publicFiles.get(req.url.split('?')[0]);
  if (req.method!=='GET' || !item) return res.writeHead(404).end();
  res.writeHead(200,{'Content-Type':item.mime+'; charset=UTF-8','Cache-Control':'no-store'});
  res.end(item.bytes);
});
(async()=>{
 await new Promise((resolve,reject)=>server.listen(0,'127.0.0.1',resolve).once('error',reject));
 const base = 'http://127.0.0.1:'+server.address().port;
 const bin = process.env.RTC_CHROME;
 const browser=await chromium.launch({
   ...(bin?{executablePath:bin}:{channel:'chrome'}),headless:true,chromiumSandbox:true,
   args:['--disable-background-networking','--disable-component-update','--disable-sync','--mute-audio',
         '--disable-default-apps','--no-first-run','--use-fake-device-for-media-stream',
         '--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-proxy-server']
 });
 try {
 console.log(browser.version());
 const ctx=await browser.newContext({locale:'zh-CN',permissions:[],serviceWorkers:'block'});
 await ctx.route('**/*',r=>new URL(r.request().url()).origin===base?r.continue():r.abort());
 const open=async url=>{
   const p=await ctx.newPage();
   p.on('pageerror',e=>errors.push(e.message));
   p.setDefaultTimeout(22000);
   const response=await p.goto(base+'/labs/'+url);
   assert(response.ok());
   return p;
 };

 const A=await open('rtc-two-tabs/?side=A'), B=await open('rtc-two-tabs/?side=B');
 for(const round of [1,2]) {
  const data={round, media:[]};
  for(const p of [A,B]) {
   assert.equal(await p.inputValue('#source'),'synthetic');
   assert.equal(await p.inputValue('#path'),'direct');
   assert(!await p.isChecked('#board-enable'));
   await p.click('#prepare');
   await p.waitForFunction(()=>document.querySelector('#signaling').innerText==='stable');
  }
  await A.click('#offer');
  await A.waitForFunction(()=>document.querySelector('#outgoing').value.length>100);
  const offer=await A.inputValue('#outgoing');
  assert.equal(await A.innerText('#signaling'),'have-local-offer');
  if(round===1){
   await B.fill('#incoming','bad json');await B.click('#answer');
   await B.waitForFunction(()=>document.querySelector('#message').textContent.includes('完整 JSON'));
   assert.equal(await B.innerText('#signaling'),'stable');
   await A.fill('#incoming',offer);await A.click('#accept');
   await A.waitForFunction(()=>document.querySelector('#message').textContent.includes('answer 描述'));
   data.invalid=['JSON','wrong_type'];
  }
  await B.fill('#incoming',offer);
  await B.click('#answer');
  await B.waitForFunction(()=>document.querySelector('#outgoing').value.length>100);
  const answer=await B.inputValue('#outgoing');
  for(const s of [answer,offer]){
   const media=JSON.parse(s).description.sdp;
   const fields=media.split(/\r?\n/).filter(l=>l.startsWith('a=candidate:'));
   assert(fields.length&&fields.every(l=>l.includes(' typ host')));
   assert(!media.includes('m=application'));
  }
  await A.fill('#incoming',answer);
  await A.click('#accept');
  for(const p of [A,B]){
   await p.waitForFunction(()=>/host → host/.test(document.querySelector('#stats').innerText)&&document.querySelector('#connection').innerText==='connected');
   await p.waitForFunction(currentRound=> {
    const rec=window.rtcStudyEvidence(),s=rec.snapshots;let last=s.at(-1),prev=s.at(-2);
    if(!prev||prev.generation!==last.generation||last.generation!==currentRound) return false;
    const ok=k=> {
     let now=last.stats.find(x=>x.type==='inbound-rtp'&&x.kind===k);
     if(!now)return false;
     const old=prev.stats.find(x=>now.id===x.id);
     return old && old.bytesReceived>0 && now.bytesReceived>old.bytesReceived && (k==='audio'||now.framesDecoded>old.framesDecoded);
    };
    return ok('audio')&&ok('video');
   },round);
   const get=()=>p.locator('#remote').evaluate(v=>({muted:v.muted,width:v.videoWidth,t:v.currentTime}));
   const old=await get();
   assert(old.muted && old.width===640);
   await p.click('#listen');assert(!(await get()).muted);
   await p.click('#listen');assert((await get()).muted);
   await p.waitForFunction(t=>document.querySelector('#remote').currentTime>t+.08,old.t);
   data.media.push({pair:await p.innerText('#stats'),old,last:await get()});
  }
  for(const p of [A,B]){
   await p.click('#stop');
   await p.waitForFunction(()=>document.querySelector('#connection').textContent==='未创建');
   const event=(await p.textContent('#log')).trim().split('\n').at(-1);
   assert(event.includes('video=ended')&&event.includes('audio=ended'),event);
   assert(!(await p.inputValue('#outgoing'))&&!(await p.inputValue('#incoming')));
  }
  seen.push(data);console.log('PASS direct',round);
 }
 const app=await open('rtc-basics/');
 for(const round of [1,2]){
   await app.click('#run');
   await app.locator('#run:enabled').waitFor({timeout:20000});
   const result=await app.textContent('#output');
   if(!result.startsWith('{'))throw Error(result);
   const {exchange,collision,errors:cases,media,cleanup}=JSON.parse(result);
   assert.deepEqual(exchange.map(x=>x.A),['stable','stable','have-local-offer','have-local-offer','have-local-offer','have-local-offer','stable','closed']);
   assert.deepEqual(collision.map(x=>x.B),['have-local-offer','have-local-offer','stable','have-remote-offer','stable']);
   assert.deepEqual(cases.map(x=>x.name),['InvalidStateError','InvalidStateError']);
   assert(cleanup.all_pcs_closed&&cleanup.all_source_tracks_ended);
   assert.deepEqual(media.candidate_errors,[]);assert.equal(media.local_track_after_pc_close,'live');assert.equal(media.local_track_after_explicit_stop,'ended');
   seen.push({exchange,collision,cases,media,cleanup});
   assert(media.red_pixel[0] > 180 && media.blue_pixel[2] > 180 && media.same_receiver_track);
   assert.equal(media.ontrack_events,1);
   assert.equal(media.old_track_after_replace,'live');
   assert.equal(media.signaling_after_replace,'stable');
   console.log('PASS negotiation, replacement',round);
 }

 assert.deepEqual(errors,[]);
 fs.writeFileSync(target,JSON.stringify({browser:browser.version(),seen,errors},null,2),{flag:"wx"});
 }finally{await browser.close()}
})().catch(e=>{console.error(String(e).slice(0,1600),e.stack?.split('\n').slice(-4));process.exitCode=1}).finally(()=>server.close());
