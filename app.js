"use strict";
const types = {film:{label:"电影",role:"导演"},book:{label:"书籍",role:"作者"},song:{label:"音乐",role:"演唱"}};
const storageKey="culture-compass.experienced.v1";
const dom={issues:document.querySelector("#issues"),search:document.querySelector("#search-input"),filters:[...document.querySelectorAll("[data-filter]")],results:document.querySelector("#results-label"),undone:document.querySelector("#undone-only"),jump:document.querySelector("#archive-jump"),tools:document.querySelector("#archive-tools"),archiveLink:document.querySelector("#archive-link")};
let allIssues=[],category="all",experienced=readProgress();
function readProgress(){try{const v=JSON.parse(localStorage.getItem(storageKey)||"[]");return new Set(Array.isArray(v)?v.filter(x=>typeof x==="string"):[]);}catch{return new Set();}}
function saveProgress(){try{localStorage.setItem(storageKey,JSON.stringify([...experienced]));}catch{}}
function make(tag,cls,value){const el=document.createElement(tag);if(cls)el.className=cls;if(value!==undefined)el.textContent=value;return el;}
function idFor(issue,item){return issue.date+":"+item.type;}
function safeAsset(path){if(typeof path!=="string"||!/^assets\/(covers|posters)\/[a-zA-Z0-9_./-]+\.(jpg|jpeg|png|webp)$/i.test(path)||path.includes(".."))return null;return "./"+path;}
function safeSource(url){try{const parsed=new URL(url);return ["http:","https:"].includes(parsed.protocol)?parsed.href:null;}catch{return null;}}
function matches(issue,item,query){return [issue.date,issue.theme,item.title,item.original,item.creator,item.region,item.year,item.reason,types[item.type].label].join(" ").toLocaleLowerCase().includes(query);}
function dateLabel(date){const [y,m,d]=date.split("-");return y+"年"+Number(m)+"月"+Number(d)+"日";}
function setFilter(next){category=next;for(const b of dom.filters){const on=b.dataset.filter===next;b.classList.toggle("active",on);b.setAttribute("aria-pressed",String(on));}}
function card(issue,item){
 const article=make("article","card"), kind=types[item.type];article.dataset.type=item.type;
 const cover=safeAsset(item.cover);
 if(cover){const figure=make("figure","work-cover"),img=make("img");img.src=cover;img.alt=item.coverAlt||item.title+" 封面";img.loading=issue===allIssues[0]&&item.type==="film"?"eager":"lazy";img.decoding="async";img.width=960;img.height=540;figure.append(img);article.append(figure);}else article.classList.add("no-cover");
 const body=make("div","card-body");
 body.append(make("p","work-category",kind.label),make("h3","",item.title));
 if(item.original)body.append(make("p","original",item.original));
 if(item.creator)body.append(make("p","creator",kind.role+" "+item.creator));
 const meta=make("div","metadata");if(item.year)meta.append(make("span","",String(item.year)+"年"));if(item.region)meta.append(make("span","",item.region));if(meta.childElementCount)body.append(meta);
 body.append(make("p","card-reason",item.reason));
 const footer=make("div","card-footer"),url=safeSource(item.source);
 if(url){const link=make("a","source",item.sourceLabel||"作品介绍");link.href=url;link.target="_blank";link.rel="noopener noreferrer";footer.append(link);}
 const key=idFor(issue,item),isDone=experienced.has(key),progress=make("button","progress");progress.type="button";progress.setAttribute("aria-pressed",String(isDone));progress.setAttribute("aria-label",item.title+"："+(isDone?"已体验，取消标记":"标记为已体验"));
 const tick=make("span","tick",isDone?"✓":"");tick.setAttribute("aria-hidden","true");progress.append(tick,make("span","",isDone?"已体验":"标记已体验"));
 progress.dataset.progressKey=key;progress.addEventListener("click",()=>{if(experienced.has(key))experienced.delete(key);else experienced.add(key);saveProgress();render();const btn=document.querySelector('[data-progress-key="'+CSS.escape(key)+'"]');if(btn)btn.focus({preventScroll:true});});
 footer.append(progress);body.append(footer);article.append(body);return article;
}
function render(){
 dom.issues.replaceChildren();dom.jump.replaceChildren();
 const query=dom.search.value.trim().toLocaleLowerCase(),onlyUndone=dom.undone.checked;
 let count=0,issueCount=0;
 for(const issue of allIssues){
  const items=issue.items.filter(item=>(category==="all"||item.type===category)&&(!onlyUndone||!experienced.has(idFor(issue,item)))&&matches(issue,item,query));
  const link=make("a","",dateLabel(issue.date)+"　"+issue.theme);link.href="#issue-"+issue.date;
  link.addEventListener("click",()=>{if(!document.getElementById("issue-"+issue.date)){dom.search.value="";dom.undone.checked=false;setFilter("all");render();}});dom.jump.append(link);
  if(!items.length)continue;count+=items.length;issueCount++;
  const section=make("section","issue");section.id="issue-"+issue.date;
  const head=make("header","issue-heading"),block=make("div"),line=make("div","issue-topline");
  const number=make("span","issue-number","第 "+String(issue.number).padStart(3,"0")+" 期");const date=make("time","issue-date",dateLabel(issue.date));date.dateTime=issue.date;
  line.append(number,date);block.append(line,make("h2","",issue.theme));head.append(block);
  const posterPath=safeAsset(issue.poster);
  if(posterPath){const actions=make("div","poster-actions"),view=make("a","poster-button","本期海报"),save=make("a","poster-button poster-download","保存图片");view.href=posterPath+"?v=color-1";view.target="_blank";view.rel="noopener";save.href=view.href;save.download="人间拾光-"+issue.date+".jpg";actions.append(view,save);head.append(actions);}
  const articles=make("div","cards");for(const item of items)articles.append(card(issue,item));section.append(head,articles);dom.issues.append(section);
 }
 dom.results.textContent="共 "+issueCount+" 期，"+count+" 件作品";
 if(!count){const empty=make("div","empty");empty.append(make("strong","","没有找到匹配的作品"),make("span","","试试其他关键词，或切换筛选条件。"));dom.issues.append(empty);}
 dom.issues.setAttribute("aria-busy","false");
}
function validate(data){
 if(!data||!Array.isArray(data.issues))throw Error("档案格式错误");
 const dates=new Set();
 for(const issue of data.issues){
  if(!/^\d{4}-\d{2}-\d{2}$/.test(issue.date)||dates.has(issue.date)||!Number.isInteger(issue.number)||!issue.theme||!Array.isArray(issue.items)||issue.items.length!==3)throw Error("推荐期次格式错误");
  dates.add(issue.date);const keys=new Set();for(const item of issue.items){if(!Object.hasOwn(types,item.type)||keys.has(item.type)||typeof item.title!=="string"||!item.title||typeof item.reason!=="string"||!item.reason)throw Error("作品格式错误");keys.add(item.type);}
 }
 return data.issues.slice().sort((a,b)=>b.date.localeCompare(a.date));
}
async function initialize(){
 dom.results.textContent="正在读取档案…";dom.issues.setAttribute("aria-busy","true");
 try{const res=await fetch("./data/recommendations.json?v=color-1",{cache:"no-cache"});if(!res.ok)throw Error("无法载入档案");allIssues=validate(await res.json());render();}
 catch{dom.issues.replaceChildren();dom.issues.setAttribute("aria-busy","false");dom.results.textContent="档案暂时无法读取";const empty=make("div","empty");empty.append(make("strong","","加载失败"),make("span","","请检查网络连接后重试。"));const retry=make("button","error-button","重新加载");retry.addEventListener("click",initialize);empty.append(retry);dom.issues.append(empty);}
}
for(const b of dom.filters)b.addEventListener("click",()=>{setFilter(b.dataset.filter);render();});
dom.search.addEventListener("input",render);dom.undone.addEventListener("change",render);dom.archiveLink.addEventListener("click",()=>{dom.tools.open=true;});initialize();
