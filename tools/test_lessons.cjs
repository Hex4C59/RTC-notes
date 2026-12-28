// Run in the vault root. Uses a fresh, offline Chromium context with no device permissions.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');
const file = name => pathToFileURL(path.resolve(name)).href;
const target = process.argv[2];
if (!target || !process.env.BROWSER_BIN)
    throw Error('请指定一个全新的仓外报告目录，并用 BROWSER_BIN 指定本机浏览器程序。');
const report = path.resolve(target);
if (!fs.existsSync('lessons/index.html') || !path.relative('.',report).match(/^(\.\.([/\\]|$)|[A-Za-z]:)/))
    throw Error('请在知识库根目录运行，报告放在仓库外。');
fs.mkdirSync(report);
async function run() {
 const browser = await chromium.launch({
   headless:true, executablePath:process.env.BROWSER_BIN,
   args:['--disable-background-networking','--disable-component-update','--disable-sync','--mute-audio','--disable-default-apps','--no-first-run']
 });
 try {
 const ctx = await browser.newContext({offline:true,locale:'zh-CN'});
 const page = await ctx.newPage();
 const errors = [];
 page.on('pageerror', e=>errors.push(e.message));
 page.on('requestfailed', r=>errors.push(r.url()+' '+r.failure().errorText));
 page.setDefaultTimeout(6000);

 const assert = require('node:assert/strict');
 const all = ['lessons/index.html','lessons/first-room.html'];
 for (const name of ['lessons','teaching-cards']) all.push(...fs.readdirSync(name).filter(n=>/^\d{4}-.*\.html$/.test(n)).sort().map(n=>name+'/'+n));
 assert.equal(all.length,29);
 const expected = [
  ['3 秒','2 秒','5 秒'],['15 毫秒','没有在','没有在'],['还缺 81','缺口补齐','81 和 83'],
  ['还没有','还没有','有，在 RTP 头里'],['160 毫秒','220 毫秒','240 毫秒'],['0、0、0','2、2、2','4、6、8'],
  ['晚了 1 毫秒','恰好赶上','剩 16 毫秒'],['可以使用','可以使用','使用 PLC'],['恰好赶上','还剩 5 毫秒','晚了 1 毫秒'],
  ['无法','恰好赶上','晚了 1 毫秒'],['剩 0 kbit','剩 10 kbit','剩 18 kbit'],['48 kbit/s','24 kbit/s','96 kbit/s'],
  ['10 毫秒','10 毫秒','10 毫秒'],['0、4、0、4、0','0、4、8、12、16','0、4、4、4、4']
 ];
 let answers=[], widths=[320,390,768,1280],nQuiz=0;
 for(const width of widths){
  await page.setViewportSize({width,height:850});
  await page.emulateMedia({colorScheme:width===320||width===768?'dark':'light'});
  for(const p of all) {
    await page.goto(file(p));
    if (p.includes('first-room')){
      const states=[];
      for (let step=0;step<6;step++){
        const allowed = step===2||step===3;
        assert.equal(await page.locator('#permission').innerText(),allowed?'允许发言':'拦住新声音');
        assert.equal(await page.locator('#arrow').innerText(),allowed?'→':'×');
        if(step===3||step===4) assert((await page.locator('#notice').innerText()).includes('正在下麦'));
        await page.locator('#probe').press('Enter');
        const msg = await page.locator('#heard').innerText();
        assert(msg.includes(allowed?'主播听到了':'主播没听到')&&msg.includes('仍然能听见主播'));
        states.push(msg);
        if(step===4&&(width===320||width===1280)) await page.screenshot({path:path.join(report,'first-'+width+'.png'),fullPage:true});
        await page.locator('#advance').press('Space');
      }
      assert.equal(await page.locator('#record li').count(),1);
      await page.locator('#advance').press('Enter');
      await page.locator('#reset').press('Enter');
      assert.equal(await page.locator('#stage').innerText(),'我在看直播');
      await page.locator('#cover').press('Enter');
      assert(await page.locator('#demo').isHidden());
      await page.locator('#cover').press('Enter');
      assert(await page.locator('#demo').isVisible());
      if(width===320)answers.push(states);
    }else if(p.startsWith('teaching-')){
      assert.equal(await page.locator('.card-recall details[open]').count(),0);
      await page.locator('.card-recall summary').press('Enter');
      assert.equal(await page.locator('.card-recall details[open]').count(),1);
    }else if(!p.includes('index')) {
      const n=Number(path.basename(p).slice(0,4));
      assert.equal(await page.locator('#self-study details[open]').count(),0);
      if(width===320){
       const detail = await page.evaluate(()=>{
         const replies=[];
         for (const quiz of document.querySelectorAll('[data-quiz]')){
           const choices = [...quiz.querySelectorAll('[data-correct]')];
           if(choices.filter(x=>x.dataset.correct==='true').length!==1) throw Error('单选条件错误');
           for (const btn of choices) {
             btn.click();
             const msg=quiz.querySelector('[data-feedback]');
             const mark=btn.dataset.correct==='true'?'right':'wrong';
             if(msg.dataset.result!==mark||!msg.innerText||quiz.querySelectorAll('[aria-pressed=true]').length!==1||btn.getAttribute('aria-pressed')!=='true') throw Error('选项反馈错误');
           }
           replies.push(choices.find(x=>x.dataset.correct==='true').innerText);
         }
         return replies;
       });
       nQuiz+=detail.length;
       answers.push([n,detail]);
       if(n===6) {
        for (const [rate,steps,want,sent] of [[4,3,3,9],[3,2,3,15],[2,3,0,24]]) {
          await page.selectOption('[data-arrivals]',String(rate));
          for(let step=0;step<steps;step++)await page.locator('[data-step]').press('Enter');
          assert.equal(await page.locator('[data-queued]').innerText(),String(want));
          assert.equal(await page.locator('[data-sent-total]').innerText(),String(sent));
        }
        await page.locator('[data-reset]').click();
        assert.equal(await page.locator('[data-elapsed]').innerText(),'0');
       }
      }
      const results=await page.evaluate(()=>{
        const select=document.querySelector('#choice');
        const text=document.querySelector('.change-case output');
        return [0,1,2].map(i=>{
          select.value=i;
          select.dispatchEvent(new Event('change'));
          if(text.textContent!=='')throw Error('残留答案');
          document.querySelector('.change-case button').click();
          return text.innerText;
        });
      });
      for(let i=0;i<3;i++)assert(results[i].includes(expected[n-1][i]),[n,i,results[i]].join(' '));
      if(width===320) answers.push(results);
      if(n===11&&width===390)await page.locator('.change-case').screenshot({path:path.join(report,'drill.png')});
    }
    const span=await page.evaluate(()=>{
      for(const details of document.querySelectorAll('details'))details.open=true;
      return document.documentElement.scrollWidth;
    });
    assert(span<=width,p+' '+width+': '+span);
  }
  console.log(width,all.length,'pages OK');
 }
 assert.equal(nQuiz,16);
 fs.writeFileSync(path.join(report,'first-lessons.json'), JSON.stringify({browser:browser.version(),all,widths,nQuiz,answers,errors},null,2));
 console.log(browser.version(),nQuiz,'existing; 42 new');

 {
 await page.emulateMedia({colorScheme:'light'});
 const ok=(v,t)=>{if(!v)throw Error(t)};
 const src="lessons/incidents.html";
 await page.goto(file(src));
 page.setDefaultTimeout(4500);
 const count=await page.locator("#cases option").count();ok(count===20,"count "+count);
 await page.setViewportSize({width:1280,height:960});
 await page.locator("#notes").fill("排查 / do not persist");
 await page.screenshot({path:report+"/cases-start.png",fullPage:true});
 for (const id of await page.locator("#cases option").evaluateAll(items=>items.map(x=>x.value))){
  await page.selectOption("#cases",id);
  const expected=await page.evaluate(id=>RTC_CASES.find(x=>x.id===id),id);
  ok(await page.locator("#title").innerText()===expected.title,"title "+id);
  ok(await page.locator("#decisions").isHidden(),"hint "+id);
  ok(fs.existsSync(path.resolve(expected.path)),expected.path);
  const evidence=page.locator("#evidence p");
  const buttons=page.locator("#choices button");
  for(let i of [2,0,1]){await buttons.nth(i).click();ok(await evidence.last().textContent()===expected.choices[i][1],"evidence "+id);}
  await buttons.nth(0).click();ok(await evidence.count()===2,"toggle");
  ok(await evidence.last().textContent()===expected.choices[1][1],"last");
  await page.locator("#reveal").click();
  ok(await page.locator("#decisions p").count()===7,"actions");
  await page.locator("summary").click();
  ok(await page.locator("#solution").isVisible(),"answer");
  for(const width of [320,375,768,1280]){
  await page.setViewportSize({width,height:900});
  const actual=await page.evaluate(()=>document.documentElement.scrollWidth);
  ok(actual<=width,"overflow "+id+" "+width+":"+actual);
  if(id==="14" && [375,1280].includes(width))await page.screenshot({path:report+"/cases-"+width+".png",fullPage:true});
  }
  await page.locator("#reset").click();
  ok(await evidence.count()===0 && await page.locator("#decisions").isHidden() && await page.locator("#solution").isHidden(),"reset");
 }
 await page.selectOption("#cases","01");ok((await page.locator("textarea").inputValue()).endsWith("persist"),"memory");
 await page.locator("#select-note").click();ok(await page.locator("#notes").evaluate(el=>el.selectionEnd===el.value.length),"select");
 for(const choice of await page.locator("#area option").allTextContents()){
  await page.selectOption("#area",{label:choice});
  const amount=await page.locator("#cases option").count();
  ok(amount>0,"filter "+choice);console.log(choice,amount);
  if(amount>1){let chosen=await page.locator("#cases").inputValue();await page.locator("#next").click();await page.locator("#prev").click();ok(chosen===await page.locator("#cases").inputValue(),"navigation");}
 }
 await page.goto(file(src)+"#07");await page.reload();ok(await page.locator("#cases").inputValue()==="07","anchor");
 await page.selectOption("#cases","01");ok((await page.locator("textarea").inputValue())==="","memory cleared");
 await page.emulateMedia({colorScheme:'dark'});await page.screenshot({path:report+"/cases-dark.png"});
 let colors=await page.locator("#next").evaluate(x=>[getComputedStyle(x).color,getComputedStyle(x).backgroundColor]);console.log(colors);
 ok(colors[1]==="rgb(25, 40, 47)", "night background");
 await page.setViewportSize({width:375,height:820});
 await page.selectOption("#cases","14");await page.screenshot({path:report+"/cases-balance.png"});
 console.log("PASS 20 cases, 3 choices each, partial evidence, 7 details each, reset, 4 widths, notes, topic selection");
 }
 {
 await page.goto(file("lessons/queue-and-clock.html"));
 await page.locator("#next").click();
 assert((await page.locator("#why").innerText()).includes("17 号"));
 const data=await page.evaluate(()=>plans.map(p=>p.rows.map(r=>[r.t,r.submitted,r.gap,r.full,r.shown,r.after.length])));
 fs.writeFileSync(path.join(report,"player-browser.json"),JSON.stringify(data));
 assert.deepEqual(data.map(x=>x.at(-1).slice(2)), [[1320,30,20,0],[120,0,50,0],[120,0,50,0]]);
 for (const w of widths){
   await page.setViewportSize({width:w,height:845});
   assert(await page.evaluate(()=>document.documentElement.scrollWidth) <= w);
 }
 await page.locator('[data-t="2160"]').click();
 assert((await page.locator('.stat').first().innerText()).includes("1320"));
 console.log("PASS 3 schedules x 106 steps",browser.version());
 }
 assert.deepEqual(errors,[]);
 fs.writeFileSync(path.join(report,'passed.json'),JSON.stringify({browser:browser.version(),widths,errors},null,2));
 } finally { await browser.close(); }
}
run().catch(err=>{ console.error(err); process.exitCode=1; });
