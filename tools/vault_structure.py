#!/usr/bin/env python3
"""Sync and verify the RTC vault's route views using only Python's standard library."""
from pathlib import Path
from collections import Counter
from urllib.parse import unquote,urlsplit
from html.parser import HTMLParser
import argparse,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'00-知识地图/学习路线/阅读路线.json'
START='<!-- vault-nav:start -->';END='<!-- vault-nav:end -->'
def stem(path):return Path(path).stem
def link(path,label=None):
 target=path[:-3] if path.endswith('.md') else path
 return '[['+target+(('|'+label) if label else '')+']]'
def front(title,kind='moc'):
 return f'---\ntags: [rtc/learning, rtc/moc]\ntype: {kind}\nstatus: growing\n---\n\n# {title}\n\n'
def navigation(text,body):
 section='## 阅读导航\n\n'+START+'\n'+body.strip()+'\n'+END+'\n\n'
 if re.search(r'^## 阅读导航\n',text,re.M):return re.sub(r'^## 阅读导航\n.*?(?=^## |\Z)',lambda m:section,text,count=1,flags=re.M|re.S)
 m=re.search(r'^## (图谱关系|参考资料)\n',text,re.M)
 return text[:m.start()]+section+text[m.start():] if m else text.rstrip()+'\n\n'+section

def build_views(d):
 views={};topics={t['id']:t for t in d['topics']};order=d['concept_order'];first=d['first_concepts'];progress=link('00-知识地图/学习路线/学习进度模板.md','创建本地学习记录')
 for i,path in enumerate(order):
  t=topics[d['concept_owner'][path]];lines=[]
  lines.append('- **上一篇：** '+(link(order[i-1]) if i else link('00-知识地图/RTC 知识总览.md'))+'（概念主链）')
  lines.append('- **下一篇：** '+(link(order[i+1]) if i+1<len(order) else link('11-工程实验/实验目录.md'))+'（概念主链）')
  lines += ['- **所属专题：** '+link(t['overview']),'- **按课程学习：** '+link(t['lesson'],'返回本专题讲义，继续当前知识点'),'- **回看：** '+link('00-知识地图/RTC 知识总览.md')+' · '+progress+' · '+link('00-知识地图/学习路线/概念阅读导航链.md')]
  if path in first:
   j=first.index(path);lines.append('- **第一次阅读下一站：** '+link(first[j+1] if j+1<len(first) else d['topics'][0]['lesson']))
  lines += ['','> 从专题讲义回看本篇时，读完返回该讲义继续；上面的“下一篇”只表示概念主链顺序。']
  views[path]=navigation((ROOT/path).read_text(),'\n'.join(lines))
 for i,t in enumerate(d['topics']):
  # Scope page navigation and concept list are projections of the same route data.
  body='\n'.join(['- **上一专题：** '+link(d['topics'][i-1]['overview'] if i else '00-知识地图/RTC 知识总览.md'),'- **下一专题：** '+link(d['topics'][i+1]['overview'] if i+1<len(d['topics']) else '11-工程实验/实验目录.md'),'- **开始本专题课程：** '+link(t['lesson']),'- **本专题建议阅读顺序（配套详解）：** '+' → '.join(link(p,stem(p)) for p in t['concepts']),'- **读法：** 先在讲义按知识点学习；概念笔记用于深入与查阅，读完回到当前讲义。','- **回看：** '+link('RTC 知识总览')+' · '+progress])
  views[t['overview']]=navigation((ROOT/t['overview']).read_text(),body)
  body='\n'.join(['- **上一专题课程：** '+link(d['topics'][i-1]['lesson'] if i else d['beginner_route'][-1]),'- **下一专题课程：** '+link(d['topics'][i+1]['lesson'] if i+1<len(d['topics']) else '11-工程实验/分阶段独立验收与综合练习.md'),'- **本专题范围：** '+link(t['overview']),'- **分级练习：** '+link('10-课程/音视频与RTC/练习与总结/专题分级练习与参考答案.md')+'；工程练习与验收：'+link('10-课程/音视频与RTC/练习与总结/专题工程练习与验收.md'),'- **配套概念：** '+' · '.join(link(p,stem(p)) for p in t['concepts']),'- **相关实验：** '+(' · '.join(link(p,stem(p)) for p in t['experiments']) if t['experiments'] else link('11-工程实验/实验目录.md')),'- **返回：** '+link('10-课程/音视频与RTC/专题学习入口.md')+' · '+link('RTC 知识总览')])
  views[t['lesson']]=navigation((ROOT/t['lesson']).read_text(),body)
 for i,path in enumerate(d['beginner_route']):
  body='\n'.join(['- **上一站：** '+link(d['beginner_route'][i-1] if i else '10-课程/音视频与RTC/零基础自学指南.md'),'- **下一站：** '+link(d['beginner_route'][i+1] if i+1<len(d['beginner_route']) else d['topics'][0]['lesson']),'- **课程目录：** '+link('10-课程/音视频与RTC/零基础自学指南.md'),'- **返回：** '+link('RTC 知识总览')+' · '+progress])
  views[path]=navigation((ROOT/path).read_text(),body)
 for g in d['experiment_groups']:
  for path in g['items']:
   if path in d['beginner_route']:continue
   relevant=[t for t in d['topics'] if path in t['experiments']]
   body='- **实验目录：** '+link('11-工程实验/实验目录.md')+'\n- **前置与顺序：** '+g['prerequisites']+'具体条件以本页正文为准。\n- **相关课程：** '+(' · '.join(link(t['lesson'],t['title']) for t in relevant) if relevant else link('10-课程/音视频与RTC/专题学习入口.md'))+'\n- **验证记录：** '+link('12-验证记录/验证记录索引.md')+'\n- **返回：** '+link('RTC 知识总览')
   views[path]=navigation((ROOT/path).read_text(),body)
 # Reader-facing concept route, not an independently edited copy of the order.
 text=front('概念阅读导航链')+'本页由 `阅读路线.json` 生成，用于查阅概念主链与各专题配套概念。日常学习从 '+link('10-课程/音视频与RTC/零基础自学指南.md')+' 或 '+link('10-课程/音视频与RTC/专题学习入口.md')+' 进入。\n\n## 第一次阅读（最短闭环）\n\n'+' → '.join(link(p,stem(p)) for p in first)+'\n\n## 按专题串联的配套详解\n\n'
 for t in d['topics']:
  text+='### '+t['title']+'\n\n'+link(t['overview'],'专题范围')+' · '+link(t['lesson'],'专题课程')+'\n\n'+'\n'.join(f'{i+1}. {link(p,stem(p))}' for i,p in enumerate(t['concepts']))+'\n\n'
 text+='## 全局去重主链（生成导航时的先后）\n\n本链给出每篇概念唯一的默认前后关系；课程中的回看不改变本链。基础六篇先形成闭环，再按专题首次纳入的概念继续。所属专题说明知识归属，课程下一步由讲义导航承担。\n\n'
 text+='\n'.join(f'{i+1}. {link(p,stem(p))} · 所属专题：{topics[d["concept_owner"][p]]["title"]}' for i,p in enumerate(order))+'\n\n## 维护说明\n\n调整 `00-知识地图/学习路线/阅读路线.json` 后运行 `python3 tools/vault_structure.py --sync --check`。生成视图包括本页、课程与概念导航、实验目录和课程路线 Canvas。具体机制仍在各笔记中维护。\n'
 views['00-知识地图/学习路线/概念阅读导航链.md']=text
 text=front('专题学习入口')+'完成 '+link('10-课程/音视频与RTC/零基础自学指南.md','入门课程')+' 与 '+link('11-工程实验/浏览器双端通话实验.md')+' 后，按下表进入专题讲义。每个知识点先看场景与推导，再独立作答；深入机制从讲义链接进入概念笔记，读完返回原讲义。\n\n'
 text+=f'当前为 {len(d["topics"])} 个专题、{sum(t["knowledge_points"] for t in d["topics"])} 个学习条目。条目数、概念数、课程文件数与个人完成情况分别理解。\n\n| 顺序 | 专题课程 | 范围与概念索引 | 条目数 |\n| --- | --- | --- | --- |\n'
 for t in d['topics']:text+=f'| {t["id"]} | {link(t["lesson"],t["title"])} | {link(t["overview"],"专题范围")} | {t["knowledge_points"]} |\n'
 text+='\n## 三条开发路线\n\n'
 for route in d.get('development_routes',{}).values():
  text+='- '+link(route['path'],route['title'])+'：必学专题 '+ '、'.join(route.get('must',[]))+'\n'
 text+='\n## 每个专题怎样完成\n\n1. 按讲义逐点阅读、推导并独立回答问题。\n2. 需要深入时进入配套概念，返回讲义继续当前路线。\n3. 做 '+link('10-课程/音视频与RTC/练习与总结/专题分级练习与参考答案.md')+'，再按 '+link('10-课程/音视频与RTC/练习与总结/专题工程练习与验收.md')+' 进入工程练习。\n4. 操作教程统一从 '+link('11-工程实验/实验目录.md')+' 选择，先核对前置与版本；实际运行结果与纸面推导分别记录。\n\n## 学习记录\n\n'+link('00-知识地图/学习路线/学习进度模板.md','复制空白模板创建本地进度页')+'。创建课程、读过答案或查看旧验证记录，不表示已掌握。每十节总结按实际已讲授课次生成。\n\n'+link('RTC 知识总览','返回首页')+' · '+link('00-知识地图/学习路线/课程阅读路线.canvas','查看课程路线')+'\n'
 views['10-课程/音视频与RTC/专题学习入口.md']=text
 text=front('实验目录')+'这里是操作教程与框架案例的完整目录。按前置条件选择一组，不要求先构建 Native 才能进行所有实验。实验步骤与预期在教程中；历史运行证据单独存放于 '+link('12-验证记录/验证记录索引.md')+'。\n'
 for g in d['experiment_groups']:
  text+='\n## '+g['title']+'\n\n'+g['prerequisites']+'\n\n'+'\n'.join(f'{i+1}. {link(p,stem(p))}' for i,p in enumerate(g['items']))+'\n'
 text+='\n## 框架对象案例\n\n以下解释对象与消息顺序，按正文版本阅读，不构成新运行通过记录。\n\n'+'\n'.join('- '+link(p,stem(p)) for p in d['framework_cases'])+'\n\n## 怎样保留证据\n\n每次记录版本与环境、输入与参数、命令和操作、实际观察及尚未覆盖条件。分别记录教学模型、同机真实连接、固定源码官方测试与产品行为；看到 connected 不替代媒体解码与呈现。具体边界以各页和对应验证记录为准。\n\n'+link('10-课程/音视频与RTC/专题学习入口.md','回到专题学习')+' · '+link('RTC 知识总览')+'\n'
 views['11-工程实验/实验目录.md']=text
 text=front('验证记录索引')+'本目录保存带日期的历史校验与运行记录。记录只支持其注明的源码、环境、输入与范围；迁移目录不新增运行结果，不把旧记录当作当前环境通过证据。重新操作从 '+link('11-工程实验/实验目录.md')+' 进入。\n\n'
 for p in d['validation_records']:text+='- '+link(p,stem(p))+'\n'
 text+='\n读记录时分别确认：源码与依赖版本、真实连接或模型条件、实际命令与观测、失败路径及未覆盖范围。个人实际学习和作答仍保留本地。\n';views['12-验证记录/验证记录索引.md']=text
 nodes=[{'id':'beginner','type':'file','file':'10-课程/音视频与RTC/零基础自学指南.md','x':0,'y':0,'width':380,'height':100},{'id':'browser','type':'file','file':'11-工程实验/浏览器双端通话实验.md','x':450,'y':0,'width':380,'height':100}];edges=[{'id':'entry','fromNode':'beginner','toNode':'browser','fromSide':'right','toSide':'left'}]
 prev='browser'
 for i,t in enumerate(d['topics']):
  row,col=divmod(i,4);col=col if row%2==0 else 3-col;ident='topic-'+t['id'];nodes.append({'id':ident,'type':'file','file':t['lesson'],'x':col*450,'y':200+row*180,'width':380,'height':120});edges.append({'id':'to-'+ident,'fromNode':prev,'toNode':ident});prev=ident
 nodes.append({'id':'practice','type':'file','file':'11-工程实验/实验目录.md','x':0,'y':960,'width':380,'height':100});edges.append({'id':'to-practice','fromNode':prev,'toNode':'practice'})
 views['00-知识地图/学习路线/课程阅读路线.canvas']=json.dumps({'nodes':nodes,'edges':edges},ensure_ascii=False,indent=2)+'\n'
 return views
class HTMLLinks(HTMLParser):
 def __init__(self):super().__init__();self.urls=[]
 def handle_starttag(self,t,a):
  for k,v in a:
   if k in ('href','src') and v:self.urls.append(v)
def validate(d,views):
 errors=[];count=0;anchors=0;htmlcount=0;canvascount=0;optional_local_references=0
 for path,text in views.items():
  p=ROOT/path
  if not p.is_file() or p.read_text()!=text:errors.append('Generated view differs; run --sync: '+path)
 assert len(d['concept_order'])==len(set(d['concept_order']))
 actual={p.relative_to(ROOT).as_posix() for folder in ROOT.iterdir() if re.match(r'0[1-9]-',folder.name) for p in folder.rglob('*.md')}
 if actual!=set(d['concept_order']):
  diff=sorted(actual^set(d['concept_order']))
  errors.append('Concept route does not cover core notes exactly: '+', '.join(diff[:10]))
 manifest_path=ROOT/'lessons/demos/manifest.json'
 demo_count=0
 if not manifest_path.is_file():
  errors.append('Missing demo manifest: lessons/demos/manifest.json')
 else:
  manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
  valid_tracks={t.get('id') for t in manifest.get('tracks',[]) if isinstance(t,dict)}
  seen_demos=set()
  for demo in manifest.get('demos',[]):
   did=demo.get('id','');demo_count+=1
   if not did or did in seen_demos:errors.append(f'Duplicate or empty demo id: {did}')
   seen_demos.add(did)
   if demo.get('track') not in valid_tracks:errors.append(f'Invalid track in manifest: {did} -> {demo.get("track")}')
   html_file=ROOT/'lessons/demos'/f'{did}.html'
   if not html_file.is_file():errors.append(f'Missing demo HTML: {did} -> {html_file.relative_to(ROOT).as_posix()}')
   concept_rel=demo.get('concept','')
   if not concept_rel or not (ROOT/concept_rel).is_file():errors.append(f'Missing demo concept: {did} -> {concept_rel}')
   for rdoc in demo.get('related_docs',[]):
    if not (ROOT/rdoc).is_file():errors.append(f'Missing demo related_doc: {did} -> {rdoc}')
 files=[p for p in ROOT.rglob('*') if p.is_file() and not any(x in p.parts for x in ('.git','.obsidian','.agents','.codex-recovery','.dsh-local-fixes','node_modules','__pycache__'))]
 names={}
 for p in files:
  if p.suffix=='.md':names.setdefault(p.stem,[]).append(p)
 def resolve(name,current):
  if not name:return current
  for q in [ROOT/name,ROOT/(name+'.md')]:
   if q.is_file():return q
  hits=names.get(name,[]);return hits[0] if len(hits)==1 else None
 def local(url,p):
  nonlocal htmlcount
  u=urlsplit(url)
  if u.scheme or u.netloc or not u.path:return
  htmlcount+=1;q=ROOT/unquote(u.path).lstrip('/') if u.path.startswith('/') else p.parent/unquote(u.path)
  if not (q.is_file() or (q.is_dir() and (q/'index.html').is_file())):errors.append('Broken local URL: '+str(p.relative_to(ROOT))+' -> '+url)
 for p in files:
  rel=p.relative_to(ROOT).as_posix()
  # Original downloads and private teaching records have independent integrity rules.
  if rel.startswith(('90-参考资料/','learning-records/')) or rel in ('MISSION.md','NOTES.md'):continue
  if p.suffix=='.md':
   s=p.read_text();clean=re.sub(r'```.*?```','',s,flags=re.S);clean=re.sub(r'`[^`\n]*`','',clean)
   for entry in re.findall(r'\[\[([^\]]+)\]\]',clean):
    count+=1;target=entry.replace('\\|','|').split('|',1)[0];name,sep,a=target.partition('#');q=resolve(name,p)
    if not q:
     if name.startswith('90-参考资料/') or name in ('音视频与 WebRTC 书库','av_core_sources_v1','参考资料索引'):
      optional_local_references+=1;continue
     errors.append('Broken wiki link: '+rel+' -> '+target);continue
    if sep and q.suffix=='.md':
     anchors+=1;hs=[h.replace('`','').strip().strip('*').strip() for h in re.findall(r'^#{1,6} (.+)$',q.read_text(),re.M)]
     if a.startswith('^'):
      if a not in q.read_text():errors.append('Broken block link: '+rel+' -> '+target)
     elif not all(v in hs for v in a.split('#')):errors.append('Broken heading link: '+rel+' -> '+target)
   for u in re.findall(r'!?\[[^\]\n]*\]\(([^\n)]+)\)',clean):local(u.strip('<>'),p)
   if len(re.findall(r'^```',s,re.M))%2:errors.append('Unbalanced code fence: '+rel)
  elif p.suffix=='.html' and rel.startswith(('lessons/','teaching-cards/','labs/')):
   h=HTMLLinks();h.feed(p.read_text())
   for u in h.urls:local(u,p)
  elif p.suffix=='.canvas':
   canvascount+=1;j=json.loads(p.read_text());ids={n['id'] for n in j.get('nodes',[])}
   if len(ids)!=len(j.get('nodes',[])):errors.append('Duplicate Canvas node: '+rel)
   for n in j.get('nodes',[]):
    if n.get('type')=='file' and not (ROOT/n['file']).is_file():errors.append('Missing Canvas file: '+rel+' -> '+n['file'])
   for e in j.get('edges',[]):
    if e['fromNode'] not in ids or e['toNode'] not in ids:errors.append('Broken Canvas edge: '+rel)
 return {'status':'passed' if not errors else 'failed','concepts':len(d['concept_order']),'topics':len(d['topics']),'demos':demo_count,'beginner_route_pages':len(d['beginner_route']),'experiment_pages':sum(len(g['items']) for g in d['experiment_groups']),'generated_views':len(views),'wiki_links_checked':count,'heading_links_checked':anchors,'local_urls_checked':htmlcount,'canvas_files_checked':canvascount,'optional_local_reference_links_missing':optional_local_references,'errors':errors}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sync',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--report',type=Path);args=p.parse_args();d=json.loads(DATA.read_text());views=build_views(d)
 if args.sync:
  for path,text in views.items():q=ROOT/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(text)
 report=validate(d,views)
 if args.report:
  args.report.parent.mkdir(parents=True,exist_ok=True)
  with args.report.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps(report,ensure_ascii=False,indent=2));return bool(report['errors'])
if __name__=='__main__':raise SystemExit(main())
