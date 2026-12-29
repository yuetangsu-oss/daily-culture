"use strict";
const types = {
  film: {label: "电影", icon: '<rect x="5" y="9" width="32" height="24" rx="3"/><path d="M5 17h32M13 9l5 8M25 9l5 8M15 23l12 5-12 5z"/>'},
  book: {label: "书籍", icon: '<path d="M4 9q9-3 17 3 8-6 17-3v25q-9-3-17 3-8-6-17-3zM21 12v25M9 17q4-1 8 2M9 24q4-1 8 2M25 19q4-3 8-2M25 26q4-3 8-2"/>'},
  song: {label: "音乐", icon: '<circle cx="21" cy="21" r="17"/><circle cx="21" cy="21" r="10"/><circle cx="21" cy="21" r="3"/><path d="M12 9a15 15 0 0 0-5 9M30 33a15 15 0 0 0 5-9"/>'}
};
const storageKey = "culture-compass.experienced.v1";
const dom = {
  issues: document.querySelector("#issues"), search: document.querySelector("#search-input"),
  filters: Array.from(document.querySelectorAll("[data-filter]")),
  results: document.querySelector("#results-label"), issueTotal: document.querySelector("#issue-total"),
  workTotal: document.querySelector("#work-total"), doneTotal: document.querySelector("#done-total"),
  undone: document.querySelector("#undone-only")
};
let allIssues = [], category = "all", experienced = readProgress();
function readProgress(){
  try {const value=JSON.parse(localStorage.getItem(storageKey)||"[]");return new Set(Array.isArray(value)?value.filter(x=>typeof x==="string"):[]);} catch {return new Set();}
}
function saveProgress(){try {localStorage.setItem(storageKey,JSON.stringify([...experienced]));} catch {/* browser may deny persistent storage */}}
function make(tag,cls,text){const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;}
function idFor(issue,item){return issue.date+":"+item.type;}
function safeAsset(path){if(typeof path!=="string"||!/^assets\/(covers|posters)\/[a-zA-Z0-9_./-]+\.(jpg|jpeg|png|webp)$/i.test(path)||path.includes(".."))return null;return "./"+path;}
function safeSource(url){try {const parsed=new URL(url);return ["http:","https:"].includes(parsed.protocol)?parsed.href:null;}catch{return null;}}
function matches(issue,item,query){return [issue.date,issue.theme,item.title,item.original,item.creator,item.region,item.year,item.reason,types[item.type].label].join(" ").toLocaleLowerCase().includes(query);}
function card(issue,item){
  const card=make("article","card"); card.dataset.type=item.type;
  const banner=make("div","card-banner");banner.append(make("span","",types[item.type].label));
  const icon=document.createElementNS("http://www.w3.org/2000/svg","svg");
  icon.setAttribute("viewBox","0 0 42 42");icon.setAttribute("fill","none");icon.setAttribute("stroke","currentColor");icon.setAttribute("stroke-width","1.7");icon.setAttribute("stroke-linecap","round");icon.setAttribute("stroke-linejoin","round");icon.setAttribute("aria-hidden","true");icon.innerHTML=types[item.type].icon;banner.append(icon);
  const coverPath=safeAsset(item.cover);
  const body=make("div","card-body");
  if(coverPath){const cover=make("figure","work-cover");const img=make("img");img.src=coverPath;img.alt=item.coverAlt||item.title+" 封面";img.loading="lazy";img.decoding="async";img.width=480;img.height=720;cover.append(img);if(item.coverCredit)cover.append(make("figcaption","cover-credit",item.coverCredit));card.append(banner,cover);}
  body.append(make("h4","","《"+item.title+"》"),make("div","original",item.original||""),make("p","metadata",[item.creator,item.year,item.region].filter(Boolean).join(" · ")),make("p","card-reason",item.reason));
  const footer=make("div","card-footer");
  const url=safeSource(item.source);
  if(url){const link=make("a","source",item.sourceLabel||"作品介绍");link.href=url;link.target="_blank";link.rel="noopener noreferrer";footer.append(link);}
  const key=idFor(issue,item), isDone=experienced.has(key);
  const progress=make("button","progress"); progress.type="button";progress.setAttribute("aria-pressed",String(isDone));progress.setAttribute("aria-label",item.title+"："+(isDone?"已体验，取消标记":"标记为已体验"));
  progress.append(make("span","tick",isDone?"✓":""),make("span","",isDone?"已体验":"标记已体验"));
  progress.addEventListener("click",()=>{if(experienced.has(key))experienced.delete(key);else experienced.add(key);saveProgress();render();const replacement=document.querySelector('[data-progress-key="'+CSS.escape(key)+'"]');if(replacement)replacement.focus({preventScroll:true});});
  progress.dataset.progressKey=key;footer.append(progress);body.append(footer);if(!coverPath)card.append(banner);card.append(body);return card;
}
function render(){
  dom.issues.replaceChildren();
  const query=dom.search.value.trim().toLocaleLowerCase(), onlyUndone=dom.undone.checked;
  const total=allIssues.reduce((sum,issue)=>sum+issue.items.length,0);
  const done=allIssues.reduce((sum,issue)=>sum+issue.items.filter(item=>experienced.has(idFor(issue,item))).length,0);
  dom.issueTotal.textContent=allIssues.length;dom.workTotal.textContent=total;dom.doneTotal.textContent=done;
  let count=0, issueCount=0;
  for(const issue of allIssues){
    const items=issue.items.filter(item=>(category==="all"||item.type===category)&&(!onlyUndone||!experienced.has(idFor(issue,item)))&&matches(issue,item,query));
    if(!items.length)continue;count+=items.length;issueCount++;
    const section=make("section","issue"),head=make("div","issue-heading");
    const block=make("div");block.append(make("h3","",issue.theme));
    const date=make("time","issue-date",issue.date.replaceAll("-"," / "));date.dateTime=issue.date;block.append(date);
    head.append(make("span","issue-number","第 "+String(issue.number).padStart(3,"0")+" 期"),block);
    const posterPath=safeAsset(issue.poster); if(posterPath){const actions=make("div","poster-actions");const view=make("a","poster-button","查看海报");view.href=posterPath;view.target="_blank";view.rel="noopener";const save=make("a","poster-button poster-download","保存图片");save.href=posterPath;save.download="每日精神旅行-"+issue.date+".jpg";actions.append(view,save);head.append(actions);}
    const cards=make("div","cards");for(const item of items)cards.append(card(issue,item));section.append(head,cards);dom.issues.append(section);
  }
  dom.results.textContent= "共 "+issueCount+" 期 · "+count+" 件作品";
  if(!count){const empty=make("div","empty");empty.append(make("strong","","暂时没有匹配的作品"),make("span","","试试其他关键词，或切换筛选条件。"));dom.issues.append(empty);}
  dom.issues.setAttribute("aria-busy","false");
}
function validate(data){
  if(!data||!Array.isArray(data.issues))throw new Error("档案格式错误");
  const dates=new Set();
  for(const issue of data.issues){
    if(!/^\d{4}-\d{2}-\d{2}$/.test(issue.date)||dates.has(issue.date)||!Number.isInteger(issue.number)||!issue.theme||!Array.isArray(issue.items)||issue.items.length!==3)throw new Error("推荐期次格式错误");
    dates.add(issue.date); const keys=new Set();
    for(const item of issue.items){
      if(!Object.hasOwn(types,item.type)||keys.has(item.type)||typeof item.title!=="string"||!item.title||typeof item.reason!=="string"||!item.reason)throw new Error("作品格式错误");
      keys.add(item.type);
    }
  }
  return data.issues.slice().sort((a,b)=>b.date.localeCompare(a.date));
}
async function initialize(){
  dom.results.textContent="正在读取档案…";dom.issues.setAttribute("aria-busy","true");
  try{
    const response=await fetch("./data/recommendations.json",{cache:"no-cache"});
    if(!response.ok)throw new Error("无法载入档案"); allIssues=validate(await response.json());render();
  }catch{
    dom.issues.replaceChildren();dom.issues.setAttribute("aria-busy","false");dom.results.textContent="档案暂时无法读取";
    const empty=make("div","empty");empty.append(make("strong","","加载失败"),make("span","","请检查网络连接后重试。"));
    const retry=make("button","error-button","重新加载");retry.addEventListener("click",initialize);empty.append(retry);dom.issues.append(empty);
  }
}
for(const button of dom.filters)button.addEventListener("click",()=>{category=button.dataset.filter;for(const b of dom.filters){const on=b===button;b.classList.toggle("active",on);b.setAttribute("aria-pressed",String(on));}render();});
dom.search.addEventListener("input",render);dom.undone.addEventListener("change",render);initialize();
