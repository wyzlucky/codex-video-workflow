'use strict';
const $ = s => document.querySelector(s);
const tokenFromURL = new URLSearchParams(location.hash.slice(1)).get('token');
if (tokenFromURL) {sessionStorage.setItem('studio-token', tokenFromURL); history.replaceState(null, '', '/');}
const token = sessionStorage.getItem('studio-token') || '';
let project=null, projectHash='', step=0, dirty=false, working=false, ai={};
const labels=['素材','剪辑复核','构图','字幕','分镜','导出'];
function el(tag,text,attrs={}) {const n=document.createElement(tag);if(text!==null)n.textContent=text;Object.assign(n,attrs);return n;}
function note(text,error=false){$('#message').textContent=text;$('#message').className=error?'error':'';}
function applyBusy(){document.querySelectorAll('button,input,select,textarea').forEach(n=>n.disabled=working);}
function setWorking(value){working=value;applyBusy();}
function changed(){dirty=true;$('#dirty').textContent='有未保存的修改';}
async function api(path,data,method='POST') {
 const options={method:data===undefined?'GET':method,headers:{'X-Studio-Token':token}};
 if(data!==undefined){options.headers['Content-Type']='application/json';options.body=JSON.stringify(data);}
 const r=await fetch(path,options);const body=await r.json();if(!r.ok)throw Error(body.error||'操作未完成');return body;
}
function action(fn){return async()=>{try{await fn();}catch(e){note(e.message,true);}};}
function btn(text,fn,secondary=true){const b=el('button',text,{className:secondary?'secondary':''});b.onclick=action(fn);return b;}
function field(parent,label,input){parent.append(el('label',label,{className:'field'}),input);return input;}
function media(path){return path+'?token='+encodeURIComponent(token);}
async function refresh(){
 const r=await api('/api/projects');ai=r.ai;const list=$('#projects');list.replaceChildren();
 for(const p of r.projects){const b=btn(p.title,()=>open(p.id));b.className='project'+(project&&project.id===p.id?' active':'');list.append(b);}
 applyBusy();
}
async function open(id,force=false){
 if(dirty&&!force&&!confirm('有未保存的修改，仍要切换项目吗？'))return;
 const r=await api('/api/projects/'+id);project=r.project;projectHash=r.project_hash;dirty=false;
 $('#welcome').hidden=true;$('#studio').hidden=false;$('#title').textContent=project.title;
 $('#player').src=media('/media/'+project.id+'/source');
 $('#video-meta').textContent=`原片 ${project.source.duration.toFixed(2)} 秒 · ${project.source.width} × ${project.source.height} · ${project.source.has_audio?'有音轨':'无音轨'}`;
 $('#dirty').textContent='已保存';render();await refresh();
}
async function save(){
 if(!project)return;
 const r=await api('/api/projects/'+project.id+'/save',{edit:project.edit,project_hash:projectHash});
 project=r.project;projectHash=r.project_hash;dirty=false;$('#dirty').textContent='已保存';note('方案已保存。原片未修改。');
}
async function job(path,data,after){
 if(working)throw Error('请等待当前任务完成。');
 setWorking(true);
 try{
  const response=await api(path,data);note('正在处理，请等待；请保留启动工作台的终端。');
  while(true){
   await new Promise(r=>setTimeout(r,1000));const state=await api('/api/jobs/'+response.job_id);
   if(state.status==='failed')throw Error(state.error);
   if(state.status==='missing')throw Error('任务状态丢失，请检查启动终端。');
   if(state.status==='done'){await after(state.result);note('处理完成，请查看结果。');break;}
  }
 }finally{setWorking(false);}
}
async function demo(){if(dirty&&!confirm('当前方案尚未保存，仍要打开示例吗？'))return;await job('/api/demo',{},async id=>{step=0;await open(id,true);});}
function intro(parent,title,text){parent.append(el('h2',title),el('p',text,{className:'intro'}));}
function inputNumber(value,change){const n=el('input',null,{type:'number',min:'0',step:'0.01',value});n.oninput=()=>{change(Number(n.value));changed();};return n;}
function select(items,value,change){const n=el('select');for(const [v,t]of items)n.append(el('option',t,{value:v,selected:v===value}));n.onchange=()=>{change(n.value);changed();};return n;}
function preview(a,b){const player=$('#player');player.src=media('/media/'+project.id+'/source');player.currentTime=a;player.play().catch(()=>{});player.ontimeupdate=()=>{if(player.currentTime>=b){player.pause();player.ontimeupdate=null;}};}
function paid(parent,actionName,label){
 const check=el('input',null,{type:'checkbox'});const text=el('label',null,{className:'check'});
 text.append(check,document.createTextNode(actionName==='transcribe'?'我同意本次将原片音频发送至 OpenAI，并承担 API 费用。已有保留范围不限制转写范围。':'我同意本次将原片字幕文字发送至 OpenAI，并承担 API 费用。'));
 parent.append(text,btn(label,async()=>{
  if(!check.checked)throw Error('请先勾选本次数据传输和费用确认。');
  await save();await job('/api/projects/'+project.id+'/ai',{action:actionName,allow_paid:true},()=>open(project.id,true));
 }));
 parent.append(el('p',ai.key_configured?`已配置 API Key；文本模型：${ai.text_model||'尚未设置'}。`:'尚未配置 API Key。也可以导入 SRT 或手动填写，全程不调用 AI。',{className:'footnote'}));
}
function render(){
 const nav=$('#steps');nav.replaceChildren();labels.forEach((text,i)=>{const b=btn(`${i+1}  ${text}`,()=>{step=i;render();});b.className=i===step?'active':'';nav.append(b);});
 const panel=$('#panel');panel.replaceChildren();if(!project)return;const edit=project.edit;
 if(step===0){
  intro(panel,'先保留一份原片。','导入的视频会复制到本地素材目录。剪辑、字幕和导出另存，不覆盖原片。');
  panel.append(el('h3','原片信息'),el('p',`${project.source.duration.toFixed(2)} 秒 · ${project.source.width} × ${project.source.height}`,{className:'muted'}),el('p','SHA-256',{className:'eyebrow'}),el('code',project.source.sha256));
  panel.append(btn('下一步：复核剪辑 →',()=>{step=1;render();},false));
 } else if(step===1){
  intro(panel,'只剪掉你确认的部分。','填写需要保留的原片时间范围。系统按顺序拼接；静音分析只给建议，不会自动删片。');
  const ranges=el('div');edit.keep.forEach((range,i)=>{const row=el('div',null,{className:'range-row'});row.append(inputNumber(range[0],v=>range[0]=v),el('span','至'),inputNumber(range[1],v=>range[1]=v),el('span','秒'),btn('试听',()=>preview(...range)),btn('移除',()=>{edit.keep.splice(i,1);changed();render();}));ranges.append(row);});panel.append(ranges);
  const tools=el('div',null,{className:'toolbar'});tools.append(btn('＋ 保留范围',()=>{const last=edit.keep.at(-1);edit.keep.push([last?last[1]:0,project.source.duration]);changed();render();}),btn('恢复保留整片',()=>{edit.keep=[[0,project.source.duration]];changed();render();}),btn('分析静音候选',async()=>{await save();await job('/api/projects/'+project.id+'/analyze',{},()=>open(project.id,true));}));panel.append(tools);
  if(project.suggestions.length){panel.append(el('h3','静音候选 · 请先试听'));for(const s of project.suggestions){const row=el('div',null,{className:'scene'});row.append(el('strong',`${s.start.toFixed(2)}–${s.end.toFixed(2)} 秒`),el('p',s.reason),btn('试听附近原声',()=>preview(Math.max(0,s.start-.5),Math.min(project.source.duration,s.end+.5))));panel.append(row);}}
 } else if(step===2){
  intro(panel,'选择画幅与留白方式。','保留原始方向，不加美颜或镜像。填满画幅会居中裁切，可能裁到人物；请在成片里检查。');
  field(panel,'输出画幅',select([['original','原始画幅'],['16:9','横版 1920 × 1080'],['9:16','竖版 1080 × 1920']],edit.aspect,v=>edit.aspect=v));
  field(panel,'构图方式',select([['fit','完整保留画面，必要时加黑边'],['fill','填满画幅，居中裁切']],edit.fit,v=>edit.fit=v));
  panel.append(el('p','第一版是固定构图，不包含人脸追踪或智能扩图。',{className:'notice'}));
 } else if(step===3){
  intro(panel,'字幕与原声逐句对应。','填写原片时间；导出会同步到剪后时间。英文另存 SRT，也可选择烧录英文版。字幕不是逐字强制对齐。');
  const bar=el('div',null,{className:'toolbar'});
  for(const [language,label]of [['text','导入原文 SRT'],['english','导入英文 SRT']]){
   const file=el('input',null,{type:'file',accept:'.srt',hidden:true});
   file.onchange=action(async()=>{if(!file.files[0])return;if(dirty)await save();const r=await api('/api/projects/'+project.id+'/srt',{srt:await file.files[0].text(),language,project_hash:projectHash});project=r.project;projectHash=r.project_hash;dirty=false;render();note('字幕已导入。');});
   bar.append(file,btn(label,()=>file.click()));
  }
  bar.append(btn('＋ 添加字幕',()=>{const previous=edit.captions.at(-1);const a=previous?previous.end:0;edit.captions.push({start:a,end:Math.min(a+2,project.source.duration),text:'',english:''});changed();render();}));panel.append(bar);
  const list=el('div',null,{className:'cue-list'});
  edit.captions.forEach((cue,i)=>{const box=el('div',null,{className:'cue'}),row=el('div',null,{className:'range-row'});row.append(el('span',String(i+1).padStart(2,'0')),inputNumber(cue.start,v=>cue.start=v),el('span','至'),inputNumber(cue.end,v=>cue.end=v),btn('试听',()=>preview(cue.start,cue.end)),btn('删除',()=>{edit.captions.splice(i,1);changed();render();}));box.append(row);for(const [key,label]of [['text','原文字幕'],['english','英文翻译（可选）']]){const text=el('textarea',null,{value:cue[key],rows:2,placeholder:label});text.setAttribute('aria-label',`${label} ${i+1}`);text.oninput=()=>{cue[key]=text.value;changed();};box.append(text);}list.append(box);});panel.append(list);
  panel.append(el('h3','可选：AI 辅助'));paid(panel,'transcribe','转写原片音频（付费）');paid(panel,'translate','翻译字幕为英文（付费）');
 } else if(step===4){
  intro(panel,'先有方案，再找素材。','分镜建议基于原片字幕生成，时间仍对应原片。这一步只输出方案，不会下载素材或自动合成画面。');
  for(const scene of project.storyboard){const row=el('div',null,{className:'scene'});row.append(el('strong',`${scene.start.toFixed(2)}–${scene.end.toFixed(2)} 秒`),el('p',scene.idea),el('p','素材检索建议：'+scene.asset_hint));panel.append(row);}
  if(!project.storyboard.length)panel.append(el('p','尚无分镜。可以跳过这一步，直接导出纯人物剪辑。',{className:'notice'}));
  paid(panel,'storyboard','生成分镜方案（付费）');
 } else {
  intro(panel,'导出一份可以复查的成片。','输出包括 MP4、原文/英文 SRT、封面帧与处理记录。导出前校验原片，导出后完整解码并检查时长、尺寸和音轨。');
  const burn=select([['text','烧录原文字幕'],['english','烧录英文字幕'],['none','不烧录字幕']],edit.captions.length?'text':'none',()=>{});field(panel,'成片字幕',burn);
  const duration=edit.keep.reduce((n,r)=>n+r[1]-r[0],0);panel.append(el('p',`预计时长 ${duration.toFixed(2)} 秒 · ${edit.keep.length} 段保留范围`,{className:'muted'}));
  panel.append(btn('开始本地导出',async()=>{await save();await job('/api/projects/'+project.id+'/export',{burn:burn.value},()=>open(project.id,true));},false));
  if(project.exports.length){const last=project.exports.at(-1);panel.append(el('h3','最新成片'));const links=el('div',null,{className:'downloads'});for(const [name,label]of [['video.mp4','下载 MP4'],['captions.srt','下载原文 SRT'],['english.srt','下载英文 SRT（可能为空）'],['cover.png','下载封面帧'],['manifest.json','下载处理记录']])links.append(el('a',label,{href:media(`/media/${project.id}/exports/${last.id}/${name}`),download:name}));panel.append(links);}
 }
 $('#dirty').textContent=dirty?'有未保存的修改':'已保存';applyBusy();
}
$('#save').onclick=action(save);$('#demo').onclick=action(demo);$('#welcome-demo').onclick=action(demo);
$('#source-preview').onclick=()=>{if(project){$('#player').ontimeupdate=null;$('#player').src=media('/media/'+project.id+'/source');}};
$('#latest-preview').onclick=()=>{if(!project)return;const last=project.exports.at(-1);if(!last){note('请先导出成片。');return;}$('#player').ontimeupdate=null;$('#player').src=media(`/media/${project.id}/exports/${last.id}/video.mp4`);};
$('#upload').onchange=action(async()=>{
 if(working)throw Error('请等待当前任务完成。');const file=$('#upload').files[0];if(!file)return;
 if(file.size>2*1024**3)throw Error('文件超过 2 GiB，请先压缩。');
 if(dirty&&!confirm('当前方案尚未保存，仍要导入新视频吗？'))return;
 note('正在导入，请等待……');setWorking(true);
 try{const r=await fetch('/api/upload?name='+encodeURIComponent(file.name),{method:'POST',headers:{'X-Studio-Token':token,'Content-Type':'application/octet-stream'},body:file});const data=await r.json();if(!r.ok)throw Error(data.error);step=0;await open(data.project.id,true);note('原片已导入。');}finally{setWorking(false);$('#upload').value='';}
});
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});
refresh().catch(e=>note(e.message,true));
