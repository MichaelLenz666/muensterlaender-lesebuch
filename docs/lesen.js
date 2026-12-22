'use strict';
const main = document.querySelector('#main');
const viewer = document.querySelector('#viewer');
const stage = viewer.querySelector('.picturestage');
const scale = document.querySelector('#scale');
const cache = new Map();
const positions = new Map();
const pack = window.LESEBUCH;
let chronik = null, catalog = [], currentDay = '', viewKey = '', searchQuery = '', archiveMode = '', activePictures = [], revision = 0;
const dayFormat = new Intl.DateTimeFormat('de-DE',{weekday:'long'});
const monthFormat = new Intl.DateTimeFormat('de-DE',{month:'long',year:'numeric'});
const shortDay = new Intl.DateTimeFormat('de-DE',{weekday:'short'});
const longDay = new Intl.DateTimeFormat('de-DE',{day:'numeric', month:'long', year:'numeric'});
const todayLink = document.querySelector('#today');
const archiveLink = document.querySelector('#archive');
const welcomeLink = document.querySelector('#welcome');
history.scrollRestoration = 'manual';
const testDay=(()=>{try{const q=new URLSearchParams(location.search).get('datum');return /^\d{4}-\d\d-\d\d$/.test(q||'')?q:(new URLSearchParams(location.search).has('test')?'2026-12-24':'')}catch(e){return ''}})();
let testDayNow=testDay;
function isoTodayReal(){const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
function isoToday(){
  if(testDayNow)return testDayNow;
  const d=new Date(); const iso=[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
  // Vor dem ersten Blatt zeigt die App den ersten Tag komplett, damit man alles vorab ansehen kann
  return catalog.length&&iso<catalog[0].date?catalog[0].date:iso;
}
function dateOf(item){const [y,m,d]=item.date.split('-').map(Number);return new Date(y,m-1,d,12)}
function released(){return catalog.filter(x=>x.date<=currentDay)}
function featured(){const done=released();return done.length?done[done.length-1]:catalog[0]}
function route(){
  const parts=(location.hash.slice(1)||'heute').split('/');
  const archived=parts[0]==='archiv';
  if(parts[0]==='willkommen')return {archived:false,intro:true,item:featured(),extra:false,feast:false,picture:0,base:'willkommen',key:'willkommen'};
  const candidate=catalog.find(x=>x.id===Number(parts[1]) && x.date<=currentDay);
  const feast=parts[0]==='brauch' && Boolean(candidate?.feastTitle);
  const extra=feast || (parts[0]==='exkurs' && Boolean(candidate?.extraTitle));
  const explicit=(parts[0]==='blatt' && Boolean(candidate)) || extra;
  const item=explicit?candidate:featured();
  const i=parts.indexOf('bild');
  const key=archived?'archiv':(feast?'brauch/':extra?'exkurs/':explicit?'blatt/':'heute/')+item.id;
  return {archived,item,extra,feast,picture:i>-1?Number(parts[i+1]):0,base:archived||explicit?key:'heute',key};
}
function node(tag,text,cls){
  const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n;
}
function link(text,url,cls){
  const a=node('a',text,cls);a.href=url;
  if(/^https?:\/\//.test(url) && location.hostname!=='lesebuch.invalid'){a.target='_blank';a.rel='noopener noreferrer'}
  return a;
}
function asset(path){return pack?pack.media[path]:path}
async function loadJSON(name){
  const r=await fetch('content/'+name+'.json');if(!r.ok)throw new Error('Das Kalenderblatt konnte nicht geladen werden.');return r.json();
}
async function getEntry(id,extra=false,feast=false){
  if(extra){
    const key=(feast?'feast-':'extra-')+String(id).padStart(2,'0');
    if(!cache.has(key))cache.set(key,pack?(feast?pack.feasts:pack.extras)[id]:await loadJSON(key));
    return cache.get(key);
  }
  if(!cache.has(id)){const data=pack?pack.articles[id-1]:await loadJSON(String(id).padStart(2,'0'));cache.set(id,data)}
  return cache.get(id);
}
function creditBlock(f){
  const c=node('span','','credit');
  for(const a of f.credits){if(c.childNodes.length)c.append(' · ');c.append(link(a.label,a.url))}
  if(f.creditText){if(c.childNodes.length)c.append(' · ');c.append(f.creditText)}
  return c;
}
function caption(f,tag){
  const box=node(tag);if(f.kind)box.append(node('span',f.kind,'kind'));
  box.append(document.createTextNode(f.caption),creditBlock(f));return box;
}
function fig(f,index,base){
  const box=node('figure'),btn=node('button','','imgbutton');
  btn.type='button';btn.dataset.picture=String(index);btn.setAttribute('aria-label','Bild vergrößern: '+f.alt);
  const im=node('img');im.src=asset(f.image);im.alt=f.alt;im.width=f.width;im.height=f.height;
  const icon=node('span','⤢','magnify');icon.setAttribute('aria-hidden','true');
  btn.append(im,icon);btn.onclick=()=>{history.pushState({viewer:true},'','#'+route().base+'/bild/'+index);render()};
  // Abbildungen aus geschützten Drucken liegen nur in der App, nicht auf der öffentlichen Leseseite.
  im.onerror=()=>{const note=node('p','Diese Abbildung ist nur in der App enthalten. Das Original steht in der Quelle unten.','imgmissing');btn.replaceWith(note)};
  box.append(btn,caption(f,'figcaption'));return box;
}
function renderArticle(entry,base,extra,feast){
  const art=node('article'),dt=dateOf(entry);
  const bar=node('div','','datebar'),num=node('span',String(dt.getDate()).padStart(2,'0'),'num');
  const dateLabel=node('time','','datetext');dateLabel.dateTime=entry.date;dateLabel.append(node('b',dayFormat.format(dt)),document.createTextNode(monthFormat.format(dt)));
  const info=node('span','','leaf');const flag=entry.date>currentDay?'Vorschau':entry.date===currentDay?'Heute':currentDay>catalog[catalog.length-1].date&&entry.id===catalog[catalog.length-1].id?'Letztes Blatt':'';
  if(extra){info.append(node('strong',feast?'Festgeschichte':'Vertiefung'),link('Zu Blatt '+entry.id,'#blatt/'+entry.id))}
  else{if(flag)info.append(node('strong',flag));info.append('Blatt '+entry.id+' von '+catalog.length)}
  bar.append(num,dateLabel,info);art.append(bar,node('p',entry.context,'context'),node('h1',entry.title));
  const body=node('div','','prose');activePictures=[];
  const price=!extra?chronik?.preise?.[entry.id]:null;
  entry.blocks.forEach((b,i)=>{
    if(b.type==='figure'){activePictures.push(b);body.append(fig(b,activePictures.length,base))}
    else body.append(node(b.type==='heading'?'h2':'p',b.text));
    if(price&&i===price.nach)body.append(priceBox(price));
  });
  const feastTitle=catalog[entry.id-1].feastTitle;
  if(!extra && feastTitle){
    const companion=link('','#brauch/'+entry.id,'feast-link');
    companion.append(node('span','Woher kommt der Brauch?'),node('strong',feastTitle+' →'));
    const firstParagraph=body.querySelector('p');
    if(firstParagraph)firstParagraph.after(companion);
    else body.prepend(companion);
  }
  art.append(body);
  const more=node('section','','further');more.append(node('h2','Mehr zum Thema'));
  for(const f of entry.further)more.append(link(f.label+' ↗',f.url),node('p',f.description));
  if(entry.further.length)art.append(more);
  const refs=node('details','','refs');refs.append(node('summary','Quellen zum Blatt'));
  for(const s of entry.sources)refs.append(s.url?link(s.label+' ↗',s.url):node('span',s.label));art.append(refs);
  const related=node('section','','related');related.append(node('h2','Im Lesebuch'));
  
  for(const id of entry.related){
    if(!extra && Math.abs(entry.id-id)===1)continue;
    const item=catalog[id-1];
    if(!item||item.date>currentDay)continue;
    const original=!entry.fest && item.extraTitle;
    related.append(link((original?item.extraTitle:item.title)+' →',(original?'#exkurs/':'#blatt/')+id));
  }
  if(feast) {
    const group=[[1,2,3],[8,9]].find(ids=>ids.includes(entry.id))||[];
    for(const id of group.filter(id=>id!==entry.id)){
      const item=catalog[id-1];
      if(item?.feastTitle&&item.date<=currentDay)related.append(link(item.feastTitle+' →','#brauch/'+id));
    }
    if(entry.id===9&&catalog[7].date<=currentDay)related.append(link(catalog[7].title+' →','#blatt/8'));
    if(entry.id===41&&catalog[3].date<=currentDay)related.append(link(catalog[3].title+' →','#blatt/4'));
  }
  if(related.querySelector('a'))art.append(related);
  const nav=node('nav','','stepnav');nav.setAttribute('aria-label','Blättern');
  if(extra)nav.append(link('← Zum Kalenderblatt','#blatt/'+entry.id));
  nav.append(link('Zum Archiv','#archiv'));
  if(false){
    const next=catalog[entry.id];
    const nextLink=link('','#blatt/'+next.id,'nextleaf');
    nextLink.append(node('small','Nächstes Kalenderblatt · '+new Intl.DateTimeFormat('de-DE',{day:'numeric',month:'long'}).format(dateOf(next))),node('span',next.title+' →'));
    nav.append(nextLink);
  }
  art.append(nav);return art;
}
function fold(s){return s.toLocaleLowerCase('de-DE').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss')}
let archivePlace='';
function matchesArchive(item, extra, query, date=''){
  const places=extra?item.extraPlaces:item.places;
  const title=extra?item.extraTitle:item.title;
  const context=extra?item.extraContext:item.context;
  if(!title || (archivePlace && !places?.includes(archivePlace)))return false;
  return !query || fold([title,context,date,...(places||[])].join(' ')).includes(query);
}
function displayList(container, supplements){
  container.replaceChildren();let month='',count=0;
  const items=archiveMode==='released'?released():catalog;
  const query=fold(searchQuery.trim());
  for(const item of items){
    const d=dateOf(item);
    const match=matchesArchive(item,false,query,longDay.format(d));
    const extraMatch=query && matchesArchive(item,true,query);

    if(!match && !extraMatch)continue;
    count++;if(month!==item.date.slice(0,7)){month=item.date.slice(0,7);container.append(node('h2',monthFormat.format(d),'mhead'))}
    const showExtra=extraMatch && !match;
    const row=link('',(showExtra?'#exkurs/':'#blatt/')+item.id,'row');row.dataset.entry=String(item.id);
    const date=node('span',String(d.getDate()).padStart(2,'0'),'rowdate');date.append(node('small',shortDay.format(d)));
    const copy=node('span');copy.append(node('span',showExtra?item.extraTitle:item.title,'rtitle'),node('span',showExtra?'Vertiefung · '+item.extraContext:item.context,'rcontext'));
    const th=showExtra?item.extraThumb:item.thumb;row.append(date,copy);if(th){const img=node('img');img.src=asset(th);img.alt='';img.loading='lazy';img.onerror=()=>img.remove();row.append(img)}container.append(row);
  }
  const additional=catalog.filter(item=>matchesArchive(item,true,query) &&
    (!query || !items.includes(item) || matchesArchive(item,false,query,longDay.format(dateOf(item)))));
  supplements.hidden=!additional.length;
  supplements.replaceChildren(node('summary','Weitere Artikel'));
  for(const item of additional)supplements.append(link(item.extraTitle,'#exkurs/'+item.id));
  if(!count)container.append(node('p',searchQuery||archivePlace?'Keine passenden Kalenderblätter in dieser Ansicht.':('Das erste Blatt erscheint am '+longDay.format(dateOf(catalog[0]))+'.'),'empty'));
}
function archivePage(){
  const box=node('section','','archivepage');box.append(node('h1','Archiv'));const done=released().length;
  box.append(node('p',done===0?'Die Ausgabe beginnt am '+longDay.format(dateOf(catalog[0]))+'. Hier kannst du bereits alle Blätter lesen.':done===catalog.length?'Alle '+catalog.length+' Kalenderblätter dieser Ausgabe.':done+' von '+catalog.length+' Kalenderblättern sind bis heute erschienen.','archintro'));
  const search=node('label','','search'),inp=node('input');inp.type='search';inp.value=searchQuery;inp.placeholder='Ort, Thema oder Datum suchen';inp.setAttribute('aria-label',inp.placeholder);search.append(inp);box.append(search);
  const list=node('div');const modes=node('div','','controls');
  const extraList=node('details','','related');
  const feastList=node('details','','related');
  const update=()=>{
    displayList(list,extraList);
    const query=fold(searchQuery.trim());
    const entries=catalog.filter(item=>item.feastTitle &&
      (!archivePlace || item.places?.includes(archivePlace)) &&
      (!query || fold(item.feastTitle+' '+item.feastContext).includes(query)));
    feastList.hidden=!entries.length;
    feastList.open=Boolean(query);
    feastList.replaceChildren(node('summary','Woher kommt der Brauch?'));
    for(const item of entries)feastList.append(link(item.feastTitle,'#brauch/'+item.id));
  };
  const placeLabel=node('label','','archive-place');
  const placeTitle=node('span','Ort');placeTitle.id='archive-place-title';
  const placeSelect=node('select');placeSelect.setAttribute('aria-labelledby',placeTitle.id);
  const options=new Set(catalog.flatMap(item=>[...(item.places||[]),...(item.extraPlaces||[])]));
  for(const place of ['',...Array.from(options).sort((a,b)=>a.localeCompare(b,'de'))]){
    const option=node('option',place||'Alle Orte');option.value=place;placeSelect.append(option);
  }
  placeSelect.value=archivePlace;
  placeSelect.onchange=()=>{archivePlace=placeSelect.value;update();};
  placeLabel.append(placeTitle,placeSelect);box.append(placeLabel);
  if(!archiveMode)archiveMode=done?'released':'all';
  const buttons=[];for(const [id,title] of [['released','Bis heute'],['all','Alle '+catalog.length+' Blätter']]){
    const b=node('button',title);b.type='button';b.setAttribute('aria-pressed',String(archiveMode===id));b.onclick=()=>{archiveMode=id;buttons.forEach(([key,button])=>button.setAttribute('aria-pressed',String(key===id)));update()};buttons.push([id,b]);modes.append(b);
  }
  if(done<catalog.length)box.append(modes);
  box.append(feastList,list,extraList);update();
  inp.addEventListener('input',()=>{searchQuery=inp.value;update()});
  return box;
}
function zoomState(large){
  stage.classList.toggle('large',large);scale.setAttribute('aria-pressed',String(large));scale.textContent=large?'Einpassen':'Vergrößern';if(!large)stage.scrollTo(0,0);
}
function showPic(i){
  const f=activePictures[i-1];if(!f)return;
  const im=stage.querySelector('img');im.src=asset(f.image);im.alt=f.alt;
  viewer.querySelector('.picturecap').replaceChildren(caption(f,'div'));zoomState(false);
  if(!viewer.open){document.body.classList.add('modal');viewer.showModal();document.querySelector('#close').focus({preventScroll:true})}
}
function hidePic(){
  if(!viewer.open)return;const y=window.scrollY;viewer.close();document.body.classList.remove('modal');window.scrollTo(0,y);
}
function requestClose(){
  if(history.state&&history.state.viewer){history.back();return}
  history.replaceState(null,'','#'+route().base);render();
}
viewer.addEventListener('cancel',e=>{e.preventDefault();requestClose()});
document.querySelector('#close').onclick=requestClose;scale.onclick=()=>zoomState(!stage.classList.contains('large'));
stage.querySelector('img').onclick=scale.onclick;
async function render(){
  const serial=++revision;const r=route();
  if(!r.picture)hidePic();
  if(r.key!==viewKey){
    const prev=viewKey;if(prev)positions.set(prev,window.scrollY);
    if(r.intro){
      main.replaceChildren(introPage());viewKey=r.key;document.title='Willkommen · Münsterländer Lesebuch';
      for(const l of [todayLink,archiveLink])l.removeAttribute('aria-current');welcomeLink.setAttribute('aria-current','page');
      window.scrollTo(0,0);return;
    }
    const entry=r.archived?null:await getEntry(r.item.id,r.extra,r.feast);
    if(serial!==revision)return;
    const content=r.archived?archivePage():renderArticle(entry,r.base,r.extra,r.feast);
    main.replaceChildren(r.base==='heute'?todayPage(content,entry):r.archived?content:storyWrap(content));
    viewKey=r.key;
    document.title=(r.archived?'Archiv':entry.title)+' · Münsterländer Lesebuch';
    const active=r.archived?archiveLink:todayLink, inactive=r.archived?todayLink:archiveLink;
    active.setAttribute('aria-current','page');inactive.removeAttribute('aria-current');welcomeLink.removeAttribute('aria-current');
    if(prev)main.focus({preventScroll:true});window.scrollTo(0,positions.get(r.key)||0);
  }
  if(r.picture&&!r.archived)showPic(r.picture);
}
function refreshDay(){
  const next=isoToday();if(currentDay===next)return;
  currentDay=next;viewKey='';if(catalog.length)render();
}
async function start(){
  catalog=pack?pack.index:await loadJSON('index');
  chronik=pack?.history||await loadJSON('historie').catch(()=>null);
  currentDay=isoToday();
  let introSeen=null;try{introSeen=localStorage.getItem('lesebuch-willkommen')}catch(e){introSeen=currentDay>catalog[0].date?'1':null}
  if(!introSeen&&!location.hash)location.hash='#willkommen';
  await render();
  window.addEventListener('hashchange',()=>render());
  function refreshWeather(){
    const card=main.querySelector('.weather');
    if(card && currentDay===isoToday() && Date.now()-forecastRequest?.time>=900000) card.replaceWith(weatherCard(currentDay));
  }
  window.addEventListener('focus',()=>{refreshDay();refreshWeather()});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden){refreshDay();refreshWeather()}});
  setInterval(()=>{if(!document.hidden)refreshWeather()},60000);setInterval(refreshDay,30000);
}
const weatherStations = ['Münster', 'Ahaus', 'Münster/Osnabrück', 'Bocholt-Liedern', 'Borken'];
const weatherNumber = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 1 });
const degrees = value => weatherNumber.format(value) + ' °C';
const weatherUrl = 'https://api.open-meteo.com/v1/forecast?latitude=52.21&longitude=7.19&current=temperature_2m,weather_code,is_day&hourly=temperature_2m,weather_code,is_day,precipitation_probability&daily=weather_code,temperature_2m_min,temperature_2m_max,precipitation_probability_max&timezone=Europe%2FBerlin&forecast_days=1';
let forecastRequest;
let weatherArchive;
let weatherExpanded = false;
function forecastFor(day) {
  if (forecastRequest?.day === day && Date.now() - forecastRequest.time < 900000) return forecastRequest.result;
  const result = fetch(weatherUrl, { credentials: 'omit', signal: AbortSignal.timeout(9000) })
    .then(response => { if (!response.ok) throw Error(); return response.json(); })
    .then(data => (data.daily.time[0] === day || testDay) && [data.current.temperature_2m, data.daily.temperature_2m_min[0], data.daily.temperature_2m_max[0]].every(Number.isFinite) ? data : null)
    .catch(() => null);
  forecastRequest = {day, time: Date.now(), result};
  return result;
}
function weatherCondition(code, daylight) {
  if (!Number.isFinite(code)) return ['unknown','Keine Angabe','·'];
  if (code <= 1) return daylight === 0 ? ['night','Klar','☾'] : ['sun','Sonnig','☀︎'];
  if (code === 2) return ['mixed','Teilweise bewölkt',daylight === 0 ? '☾' : '☀︎'];
  if (code === 3) return ['cloud','Bedeckt','☁︎'];
  if (code <= 48) return ['fog','Nebel','≋'];
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) return ['snow','Schnee','❄︎'];
  if (code >= 95) return ['storm','Gewitter','ϟ'];
  if ([56,57,66,67].includes(code)) return ['rain','Gefrierender Niederschlag','╱╱'];
  return ['rain','Regen','╱╱'];
}
function weatherIcon(code, daylight) {
  const [kind,label,glyph] = weatherCondition(code,daylight);
  const icon = node('span',glyph,'weather-icon '+kind);
  icon.setAttribute('role','img');
  icon.setAttribute('aria-label',label);
  icon.title=label;
  return icon;
}
function hourlyForecast(live) {
  const h=live.hourly;
  if (!h?.time?.length) return null;
  const start=live.current.time.slice(0,13);
  const rows=h.time.map((time,i)=>({time,temp:h.temperature_2m?.[i],code:h.weather_code?.[i],day:h.is_day?.[i],rain:h.precipitation_probability?.[i]}))
    .filter(row=>row.time.slice(0,13)>=start && Number.isFinite(row.temp));
  if (!rows.length) return null;
  const group=node('section','','weather-hourly');
  const title=node('h3','Heute Stunde für Stunde');
  title.id='hourly-heading'; group.setAttribute('aria-labelledby',title.id);
  const strip=node('ul','','weather-strip');
  strip.tabIndex=0;
  strip.setAttribute('aria-label','Stundenwerte, horizontal scrollbar');
  for (const hour of rows) {
    const time=hour.time.slice(11,16);
    const item=node('li','','weather-hour');
    item.append(node('span',time,'weather-hour-time'),weatherIcon(hour.code,hour.day),node('strong',degrees(hour.temp)));
    if (Number.isFinite(hour.rain)) {
      const rain=node('span',hour.rain+' %','weather-hour-rain');
      rain.setAttribute('aria-label',hour.rain+' Prozent Niederschlagswahrscheinlichkeit');
      item.append(rain);
    }
    strip.append(item);
  }
  group.append(title,strip);
  if (rows.some(hour=>Number.isFinite(hour.rain))) group.append(node('p','% = Niederschlagswahrscheinlichkeit','weather-legend'));
  return group;
}
function plattForecast(code) {
  if (!Number.isFinite(code)) return '';
  if (code === 0 || code === 1) return 'De Sünne schient.';
  if (code <= 3) return 'Et is wulkig.';
  if (code <= 48) return 'Et is niäwelig.';
  if ((code >= 71 && code <= 77) || code === 85 || code === 86) return 'Et sniggt.';
  if (code >= 95) return 'Et giff Gewitter.';
  if ([56,57,66,67].includes(code)) return 'Et riägent, un et kann glatt wäern.';
  return 'Et giff Riägen.';
}
function historicalSelection(rows, today) {
  if (!today) return {row: rows[0], column: 2};
  let best;
  for (const row of rows) {
    for (const column of [2,3]) {
      const delta = Math.round((row[column] - today[column-2]) * 10) / 10;
      if (!best || Math.abs(delta) > Math.abs(best.delta)) best = {row,column,delta};
    }
  }
  return best;
}
const weatherWordsSource='https://www.dat-moensterlaenner-platt.de/home/buecher/das-riesenbecker-platt-dokumentation/dat-riesenbieckske-platt-un-dat-wiaer-sprichwoerter-redensarten-wortgebrauch/';
function regionalWeatherNote(day, live) {
  const date=day.slice(5);
  const [kind]=weatherCondition(live?.current.weather_code,live?.current.is_day);
  const codes=live?.hourly?.weather_code || [];
  const hours=live?.hourly?.time || [];
  const upcoming=codes.filter((code,i)=>hours[i]?.slice(0,13)>=live.current.time.slice(0,13));
  let note;
  if(date==='02-02'){
    note=['Bauernregel','Lechmiss hell un klaor, giff ’n guet (Roggen)jaohr.','Ein heller Lichtmesstag galt als Zeichen für ein gutes Roggenjahr.'];
  } else if(date==='11-01'){
    note=['Wetterrede','Te Allerhillgen gaff ’t oft all ’n Schniäk.','Zu Allerheiligen erinnerte man sich in Riesenbeck an frühe Wintereinbrüche.'];
  } else if(date==='06-24'){
    note=['Bauernregel','Sünte Janns rüset gärne.','Zum Johannistag am 24. Juni rechnete man in Riesenbeck mit ungemütlichem Wetter.'];
  } else if(date.startsWith('05-') && (kind==='rain' || upcoming.some(code=>weatherCondition(code)[0]==='rain'))){
    note=['Bauernregel','Mairiängen breng Siängen.','Mairegen bringt Segen. Der Spruch verbindet den Frühlingsregen mit der Hoffnung auf gutes Wachstum.'];
  } else if(upcoming.some(code=>[0,1].includes(code)) && upcoming.some(code=>[80,81,82].includes(code))){
    note=['Bauernregel','Sonne auf dem nassen Zweig','In Riesenbeck deutete man Sonnenschein auf nassen Zweigen als Zeichen dafür, dass bald wieder ein Schauer kommt.'];
  } else if(kind==='fog'){
    note=['Wetterwort','Niëwel','So heißt Nebel im dokumentierten Riesenbecker Platt.'];
  } else if(kind==='rain' && live.current.temperature_2m<=6){
    note=['Wetterwort','schudderig Wiär','So bezeichnete man nasskaltes Wetter.'];
  }
  if(!note)return null;
  const [label,word,description]=note;
  const section=node('details','','regional-weather');
  const summary=node('summary');
  summary.append(node('span',label+' · Riesenbeck','weather-history-title'),node('strong',word));
  section.append(summary,node('p',description),link('Wetterreden im Riesenbecker Platt ↗',weatherWordsSource));
  return section;
}
function weatherCard(day) {
  const box = node('section','','weather');
  box.setAttribute('aria-label','Wetter in Ochtrup');
  const current = node('div','','weather-current');
  const details = node('details','','weather-history');
  const summary = node('summary','Wetter am selben Tag früher');
  details.open = weatherExpanded;
  details.ontoggle = () => { if (details.isConnected) weatherExpanded = details.open; };
  details.append(summary);
  current.append(node('h2','Wetter in Ochtrup'),node('p','Wetter wird geladen …'));
  box.append(current,details);
  const saying=daySaying(day);
  if(saying)details.before(saying);
  weatherArchive ??= pack?.weather ? Promise.resolve(pack.weather) : loadJSON('wetter').catch(() => null);
  const archive = weatherArchive.then(data => {
    if (!data) weatherArchive = undefined;
    return data;
  });
  let data, live;
  function showHistory() {
    const rows = data?.days[day.slice(5).replace('-','')];
    if (!rows?.length) {
      if (data === null) summary.textContent = 'Wetterarchiv derzeit nicht verfügbar';
      return;
    }
    const daily = live?.daily;
    const match = historicalSelection(rows, daily && [daily.temperature_2m_min[0],daily.temperature_2m_max[0]]);
    const [year,station,low,high,rain,snow] = match.row;
    const date = longDay.format(dateOf({date: year+'-'+day.slice(5)}));
    const label = match.column === 2 ? 'Tief' : 'Hoch';
    const value = degrees(match.row[match.column]);
    summary.replaceChildren(
      node('span','Wetter am selben Tag früher','weather-history-title'),
      node('span',date+' · '+weatherStations[station],'weather-date'),
      node('strong',value+' '+label));
    if (match.delta) summary.append(node('span',degrees(Math.abs(match.delta))+(match.delta < 0 ? ' kälter' : ' wärmer')+' als das heutige '+label,'weather-compare'));
    else if (match.delta === 0) summary.append(node('span','Entspricht dem heutigen '+label,'weather-compare'));
    const metrics = node('dl','','weather-metrics');
    const values = [['Tief',degrees(low)],['Hoch',degrees(high)],['Niederschlag',weatherNumber.format(rain)+' mm']];
    if (snow !== null) values.push(['Schneehöhe',weatherNumber.format(snow)+' cm']);
    for (const [title,value] of values) {
      const item = node('div');item.append(node('dt',title),node('dd',value));metrics.append(item);
    }
    const detail = node('div','','weather-detail');
    detail.append(metrics,link('DWD-Tageswerte · '+weatherStations[station]+' ↗',data.sources[station]));
    details.replaceChildren(summary,detail);
  }
  archive.then(result => { data = result; showHistory(); });
  forecastFor(day).then(result => {
    live = result;
    const title = current.querySelector('h2');
    current.replaceChildren(title);
    if (!live) {
      current.append(node('p','Aktuelle Vorhersage nicht verfügbar.'));
    } else {
      const d = live.daily;
      const [kind]=weatherCondition(live.current.weather_code,live.current.is_day);
      box.dataset.sky=live.current.is_day === 0 ? 'night' : kind;
      const date=new Intl.DateTimeFormat('de-DE',{day:'numeric',month:'long'}).format(dateOf({date:day}));
      title.append(node('span',date,'weather-today'));
      const hero=node('div','','weather-hero');
      const now=node('div');
      now.append(node('strong',degrees(live.current.temperature_2m),'weather-temp'),
        node('span','Stand '+live.current.time.slice(11,16)+' Uhr','weather-time'));
      hero.append(now,weatherIcon(live.current.weather_code,live.current.is_day));
      current.append(hero);
      const platt=plattForecast(d.weather_code[0]);
      if (platt) current.append(node('p',platt,'weather-platt'));
      current.append(node('p','Tief '+degrees(d.temperature_2m_min[0])+' · Hoch '+degrees(d.temperature_2m_max[0]),'weather-range'));
      const hourly=hourlyForecast(live);
      if (hourly) current.append(hourly);
      current.append(link('Vorhersage: Open-Meteo ↗','https://open-meteo.com/'));
      if (testDay) current.append(node('p','Testansicht: Vorhersage von heute als Platzhalter','weather-time'));
    }
    const note=daySaying(day)?null:regionalWeatherNote(day,live);
    if(note)details.before(note);
    showHistory();
  });
  return box;
}

// ---- Heute-Seite im Kartenlayout: Kopf mit Namenstag, Wetter, Blatt, Gedenkportal ----
const inApp = location.hostname === 'lesebuch.invalid';
const fullDate = new Intl.DateTimeFormat('de-DE',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
let namedays;
function greeting(){const h=new Date().getHours();return (h<11?'Guten Morgen':h<18?'Guten Tag':'Guten Abend')+', Ludger!'}
function cardHead(icon,label,id){
  const h=node('h2');if(id)h.id=id;
  const i=node('span',icon,'ico');i.setAttribute('aria-hidden','true');
  h.append(i,node('span',label,'label'));return h;
}
function namedayBadge(){
  const p=node('p','','nameday-badge');
  const flower=node('span','🌸 ');flower.setAttribute('aria-hidden','true');
  const names=node('span','','names');
  const more=link('Wer hat heute Namenstag? ↗','https://namenstage.katholisch.de/');
  p.append(flower,names,more);
  namedays ??= (pack?.namedays ? Promise.resolve(pack.namedays) : loadJSON('namenstage')).catch(()=>null);
  namedays.then(data=>{
    const list=data?.tage?.[currentDay.slice(5).replace('-','')];
    if(!list?.length)return;
    names.textContent='Namenstag: '+list.slice(0,4).join(', ')+' · ';
    more.textContent='mehr ↗';
  });
  return p;
}

const SKYLINE=`<svg viewBox="0 0 400 130" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
<g fill="#0b1c30">
<path d="M0 130V96l14-10 14 10v-6h10V80l16-14 16 14v50z"/>
<g transform="translate(70 44)"><path d="M6 86 12 22h16l6 64z"/><path d="M10 22 20 10l10 12z"/><g stroke="#0b1c30" stroke-width="3"><path d="M20 12 2-8M20 12l18 20M20 12 38-6M20 12 2 32"/></g><g stroke="#0b1c30" stroke-width="1" fill="none" opacity=".9"><path d="M3-7 8-12M37 31l5-5M37-5l5 5M3 31l-5-5"/></g><circle cx="20" cy="12" r="3"/></g>
<path d="M104 130V92l18-16 18 16v-4h22V82l13-11 13 11v48z"/>
<path d="M186 130V88h10V70l8-7 8 7v18h8v42z"/>
<path d="M236 130V64h6V38h4V8l5-14 5 14v30h4v26h6v66z"/>
<path d="M268 130V90l16-14 16 14v-6h24V74l14-12 14 12v56z"/>
<path d="M352 130V94l12-10 12 10v-4h24v40z"/>
</g>
<g fill="#ffd98a"><rect x="20" y="104" width="5" height="6"/><rect x="58" y="92" width="5" height="6"/><rect x="118" y="100" width="5" height="6"/><rect x="128" y="100" width="5" height="6"/><rect x="168" y="96" width="5" height="6"/><rect x="200" y="98" width="4" height="6"/><rect x="249" y="72" width="4" height="7" opacity=".8"/><rect x="280" y="102" width="5" height="6"/><rect x="314" y="96" width="5" height="6"/><rect x="336" y="90" width="5" height="6"/><rect x="366" y="104" width="5" height="6"/></g>
<g fill="#f6fbff"><path d="M0 97 14 87l14 10-2 1-12-8L2 98z"/><path d="M38 81 54 67l16 14-2 1-14-12-14 12z"/><path d="M104 93l18-16 18 16-2 1-16-14-16 14z"/><path d="M162 83l13-11 13 11-2 1-11-9-11 9z"/><path d="M268 91l16-14 16 14-2 1-14-12-14 12z"/><path d="M324 75l14-12 14 12-2 1-12-10-12 10z"/><path d="M352 95l12-10 12 10-2 1-10-8-10 8z"/><path d="M80 66h20l-1 2H81z"/></g>
<path d="M0 124q50-10 100-2t100-3 100 4 100-6v13H0z" fill="#f3f8fc"/>
</svg>`;
function introPage(){
  const seen=()=>{try{localStorage.setItem('lesebuch-willkommen','1')}catch(e){}};
  const el=(t,c,txt)=>node(t,txt||'',c);
  const page=el('div','intro');
  const stars=el('div','intro-stars');stars.setAttribute('aria-hidden','true');
  for(let i=0;i<26;i++){const s=el('i');s.style.left=((i*53)%97)+'%';s.style.top=((i*29)%42)+'%';s.style.animationDelay=(-(i%7))+'s';stars.append(s)}
  const moon=el('div','intro-moon');moon.setAttribute('aria-hidden','true');
  const flakes=el('div','intro-flakes');flakes.setAttribute('aria-hidden','true');
  for(let i=0;i<46;i++){const f=el('i','','❄');f.style.left=((i*37)%100)+'%';f.style.fontSize=(8+(i*7)%14)+'px';f.style.animationDuration=(11+(i*5)%11)+'s';f.style.animationDelay=(-((i*3)%18))+'s';f.style.opacity=(.35+((i*13)%6)/10).toFixed(2);flakes.append(f)}
  const town=el('div','intro-town');town.setAttribute('aria-hidden','true');town.innerHTML=SKYLINE;
  page.append(stars,moon,flakes,town);
  // 1. Abreißblatt
  const brand=el('div','intro-brand');brand.append(el('span','ib-small','Münsterländer'),el('span','ib-big','Lesebuch'),el('span','ib-line','Heimatkalender für Ochtrup und das Münsterland'));
  const pad=el('div','tearpad');
  const mk=(day,week,top)=>{const s=el(top?'button':'div','tearsheet'+(top?'':' under'));s.append(el('span','ts-head','Heimatkalender'),el('span','ts-month','Dezember 2026'),el('span','ts-day',day),el('span','ts-week',week),el('span','ts-foot','Münsterländer Lesebuch'));return s};
  const under=mk('25','1. Weihnachtstag',false);
  const sheet=mk('24','Heiligabend',true);sheet.type='button';sheet.setAttribute('aria-label','Kalenderblatt abreißen');
  pad.append(el('div','ts-nail'),el('div','ts-ring'),under,sheet);
  const hint=el('p','tear-hint','Blatt abreißen: nach unten wischen oder antippen');
  const stage1=el('section','intro-stage stage-tear');
  stage1.append(brand,pad,hint);
  // 2. Tour
  const img=(p,c)=>{const i=document.createElement('img');i.src=asset(p);i.alt='';if(c)i.className=c;return i};
  const mock={
    wetter:()=>{const w=el('div','mk-row');const m=el('div','mk-weather');m.append(el('small','','Ochtrup'),el('b','','2 °C'),el('span','mk-w-ico','❄︎ Schneefall'));const mo=el('div','mk-moon');mo.append(el('span','mk-moon-disc'),el('small','','Vollmond am 22.'));w.append(m,mo);const box=el('div','mk-wrap');const sp=el('div','mk-platt');sp.append(el('b','','„Lechtmiss hell un klaor, giff ’n guet Roggenjaohr.“'),el('small','','Bauernregel op Platt'));box.append(w,sp);return box},
    heute:()=>{const w=el('div','mk-stack');const z=el('div','mk-paper');z.append(el('span','mk-paper-head','Münsterländische Volkszeitung'),el('span','mk-paper-date','Ochtrup, 1927'),el('span','mk-lines'));const h=el('div','mk-heute');h.append(el('small','mk-label','Heute vor …'),el('b','mk-year','1599'),el('span','','Blitz und Feuer in Ochtrup'));w.append(z,h);return w},
    blatt:()=>{const m=el('figure','mk-photo');m.append(img('bilder/foto-254.jpg'),el('figcaption','','Blick auf Langenhorst, Gemälde von Georg Hacker'));return m},
    woche:()=>{const m=el('div','mk-week');for(const [d,i,t] of [['Mo','🏡','Hof'],['Di','📜','1498'],['Mi','🪙','Preise'],['Do','🏛️','Denkmal'],['Fr','🗺️','Rätsel'],['Sa','📰','Zeitung'],['So','❓','Frage']]){const c=el('div','mk-day');c.append(el('small','',d),el('span','mk-day-ico',i),el('small','',t));m.append(c)}return m},
    blick:()=>{const m=el('div','mk-glance');for(const [i,k,v] of [['🌅','Sonne','8:39 – 16:22'],['🌕','Mond','Vollmond'],['🌱','Bauernmond','Blatttag'],['🌸','Namenstag','Adam, Eva']]){const t=el('div','mk-gt');t.append(el('span','mk-gi',i),el('small','',k),el('b','',v));m.append(t)}return m},
    extra:()=>{const w=el('div','mk-stack');const tv=el('div','mk-tv');tv.append(el('small','mk-tv-k','📺 Heute im Fernsehen'),el('b','','🤾 Deutschland – Serbien'),el('span','','20:30 Uhr · frei bei ProSieben/Sat.1'));const sk=el('div','mk-sky');sk.append(el('small','','✨ Heute am Himmel'),el('span','','Sternschnuppen: die Quadrantiden'));const bg=el('div','mk-fest');bg.append(el('small','','🕯️ Hintergrund zum Fest'),el('span','','Drei Könige, die keine waren'));w.append(tv,sk,bg);return w},
    archiv:()=>{const m=el('div','mk-arch');m.append(el('div','mk-archhead','Archiv · alle bisherigen Blätter'));for(const [d,t] of [['14.3.','Die Holzschuhmacher'],['13.6.','Als Ochtrup 1599 abbrannte'],['25.7.','Wie Ochtrup ein Wigbold wurde']]){const r=el('div','mk-arow');r.append(el('b','',d),el('span','',t));m.append(r)}return m},
  };
  const slides=[
    ['Wetter, Mond & Platt','Jeden Morgen das Wetter für Ochtrup, der Mond und ein Spruch op Platt.','wetter'],
    ['Auf einen Blick','Sonne, Mond, Bauernmond und Namenstag in vier Kacheln.','blick'],
    ['Was damals geschah','„Heute vor …“ und die Zeitung von vor 100 Jahren.','heute'],
    ['Heimatgeschichte','Jeden Tag eine Geschichte aus Ochtrup und dem Münsterland.','blatt'],
    ['Jeder Tag hat etwas','Hof, Denkmal, Rätsel – und sonntags eine Frage.','woche'],
    ['Besondere Tage','Wenn BVB oder die Nationalmannschaft frei im Fernsehen läuft, Sternschnuppen fallen oder ein Fest ansteht, steht es auf dem Blatt.','extra'],
    ['Nichts vorblättern','Jedes Blatt gehört seinem Tag. Das Archiv bewahrt alle auf.','archiv'],
  ];
  const track=el('div','tour');
  slides.forEach(([t,s,k],i)=>{const sl=el('section','tour-slide');const card=el('div','tour-card');const top=el('div','tc-top');top.append(el('span','','Heimatkalender'),el('span','tc-num',String(i+1)+' / '+slides.length));card.append(top,el('div','tc-mock'),el('h2','',t),el('p','',s));card.querySelector('.tc-mock').append(mock[k]());sl.append(card);track.append(sl)});
  const last=el('section','tour-slide tour-final');const lc=el('div','tour-end');
  const go=link('Zum ersten Blatt','#heute','intro-go');go.addEventListener('click',seen);
  lc.append(el('p','te-kicker','Münsterländer Lesebuch'),el('h2','','Frohe Weihnachten'),el('p','intro-sign','und ein gutes neues Jahr\nwünscht dir deine Familie'),go);
  last.append(lc);track.append(last);
  const n=slides.length+1;
  const dots=el('div','tour-dots');for(let i=0;i<n;i++)dots.append(el('span'));
  const next=el('button','tour-next','Weiter');next.type='button';
  const nav=el('div','tour-nav');nav.append(dots,next);
  const stage2=el('section','intro-stage stage-tour');stage2.append(track,nav);
  const idx=()=>Math.round(track.scrollLeft/Math.max(1,track.clientWidth));
  const mark=()=>{const i=idx();[...dots.children].forEach((d,j)=>d.classList.toggle('on',j===i));next.hidden=i>=n-1};
  track.addEventListener('scroll',()=>requestAnimationFrame(mark),{passive:true});
  next.onclick=()=>track.scrollTo({left:(idx()+1)*track.clientWidth,behavior:'smooth'});
  page.append(stage1,stage2);
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  let done=false;
  const tear=()=>{if(done)return;done=true;sheet.classList.add('torn');hint.hidden=true;setTimeout(()=>{page.classList.add('touring');mark();track.scrollLeft=0},reduce?50:950)};
  sheet.addEventListener('click',tear);
  let y0=null;sheet.addEventListener('pointerdown',e=>{y0=e.clientY});
  sheet.addEventListener('pointermove',e=>{if(y0!==null&&e.clientY-y0>40){y0=null;tear()}});
  seen();
  return page;
}
function todayPage(article, entry){
  const page=node('div','','todaypage');
  const head=node('header','','dayhead');
  const d=dateOf({date:currentDay});
  const sheet=node('div','','kalblatt');sheet.setAttribute('aria-label',fullDate.format(d));
  const rings=node('div','','kal-rings');rings.setAttribute('aria-hidden','true');
  const big=node('span',String(d.getDate()),'kal-num');
  const side=node('div','','kal-side');
  side.append(node('span',d.toLocaleDateString('de-DE',{weekday:'long'}),'kal-wd'),node('span',d.toLocaleDateString('de-DE',{month:'long',year:'numeric'}),'kal-month'),node('span','Münsterländer Heimatkalender','kal-brand'));
  const h1=node('h1',fullDate.format(d),'sr-only');
  sheet.append(rings,big,side);
  const first=catalog[0].date, last=catalog[catalog.length-1].date;
  head.append(h1,sheet,node('p',greeting(),'greeting'));
  if(currentDay>last)head.append(node('p','Das letzte Blatt dieser Ausgabe · Alle Blätter stehen im Archiv.','leafnote'));
  const past=pastToday(currentDay);
  const story=node('section','','story-card');
  story.setAttribute('aria-label','Das Blatt für heute');
  const label=node('p','','story-label');
  const ico=node('span','📖','ico');ico.setAttribute('aria-hidden','true');
  label.append(ico,node('span',entry.date===currentDay?'Das Blatt für heute':entry.date>currentDay?'Vorschau auf Blatt '+entry.id:'Blatt '+entry.id,'label'));
  const bar=article.querySelector('.datebar');
  if(bar){if(entry.date===currentDay)bar.remove();else bar.replaceWith(node('p',longDay.format(dateOf(entry)),'story-date'))}
  story.append(label,article);
  const sky=skyNote(currentDay);
  page.append(head,weatherCard(currentDay),glanceTiles(currentDay));
  const tv=sportCard(currentDay);if(tv)page.append(tv);
  if(sky)page.append(sky);
  page.append(moonCard(currentDay));
  if(past)page.append(past);
  const band=(t,cls)=>{const b=node('h2',t,'band '+cls);return b};
  page.append(band('Zum Lesen','band-read'),story);
  const bg=backgroundCard(currentDay);if(bg)page.append(bg);
  for(const f of [newspaperCard,nameCard,plattCard,card1498,hofCard,denkmalCard,thenAndNow]){const c=f(currentDay);if(c)page.append(c)}
  const play=[raetselCard(currentDay),weekQuestion(currentDay)].filter(Boolean);
  if(play.length)page.append(band('Zum Mitmachen','band-play'),...play);
  page.append(band('Aus Ochtrup','band-region'),memorialCard());
  const end=node('div','','dayend');
  end.append(node('span','❦','dayend-orn'),node('p','Das war dein Blatt für heute.','dayend-title'),node('p',currentDay>=last?'Alle Blätter findest du im Archiv.':'Morgen früh liegt das nächste Blatt bereit. Bis dahin findest du alle bisherigen Blätter im Archiv.','dayend-text'));
  page.append(end,creditsBox());
  return page;
}
// ---- Auf einen Blick ----
function sunTimes(day){
  const n=Math.round((new Date(day+'T12:00:00Z')-new Date(day.slice(0,4)+'-01-01T00:00:00Z'))/86400000)+1;
  const g=2*Math.PI/365*(n-1);
  const eq=229.18*(0.000075+0.001868*Math.cos(g)-0.032077*Math.sin(g)-0.014615*Math.cos(2*g)-0.040849*Math.sin(2*g));
  const dec=0.006918-0.399912*Math.cos(g)+0.070257*Math.sin(g)-0.006758*Math.cos(2*g)+0.000907*Math.sin(2*g)-0.002697*Math.cos(3*g)+0.00148*Math.sin(3*g);
  const phi=MOON_LAT*RAD;
  const ha=Math.acos(Math.cos(90.833*RAD)/(Math.cos(phi)*Math.cos(dec))-Math.tan(phi)*Math.tan(dec))/RAD;
  const utc=m=>new Date(Date.parse(day+'T00:00:00Z')+m*60000);
  return {rise:utc(720-4*(MOON_LON+ha)-eq),set:utc(720-4*(MOON_LON-ha)-eq),len:8*ha};
}
function glanceTiles(day){
  const box=node('section','','glance');box.setAttribute('aria-label','Auf einen Blick');
  box.append(node('h2','Auf einen Blick','glance-head'));
  const grid=node('div','','glance-grid');
  const tile=(icon,k,v,s)=>{const t=node('div','','glance-tile');const i=node('span',icon,'glance-ico');i.setAttribute('aria-hidden','true');t.append(i,node('span',k,'glance-k'),node('strong',v,'glance-v'));if(s)t.append(node('span',s,'glance-s'));grid.append(t)};
  const fmt=new Intl.DateTimeFormat('de-DE',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/Berlin'});
  const s=sunTimes(day);
  const prev=sunTimes(new Date(Date.parse(day+'T12:00:00Z')-86400000).toISOString().slice(0,10));
  const diff=Math.round(s.len-prev.len);
  tile('🌅','Sonne',fmt.format(s.rise)+' – '+fmt.format(s.set),Math.floor(s.len/60)+' Std. '+Math.round(s.len%60)+' Min. hell'+(diff?(diff>0?' · +':' · −')+Math.abs(diff)+' Min.':''));
  const t=new Date(day+'T21:00:00').getTime(),age=moonAge(t);
  const names=[[1.2,'Neumond','🌑'],[6.4,'Zunehm. Sichel','🌒'],[8.4,'Erstes Viertel','🌓'],[13.8,'Zunehmend','🌔'],[15.8,'Vollmond','🌕'],[21.1,'Abnehmend','🌖'],[23.1,'Letztes Viertel','🌗'],[28.3,'Abnehm. Sichel','🌘'],[99,'Neumond','🌑']];
  const [,mn,mi]=names.find(x=>age<x[0]);
  tile(mi,'Mond',mn,Math.round(moonIllum(t)*100)+' % beleuchtet');
  const z=ZODIAC[Math.floor(moonPos(new Date(day+'T12:00:00').getTime()).lon/30)];
  tile('🌱','Bauernmond',z[1],'Mond '+z[0]);
  const nt=node('div','','glance-tile glance-names');const ni=node('span','🌸','glance-ico');ni.setAttribute('aria-hidden','true');
  const nv=node('strong','…','glance-v');nt.append(ni,node('span','Namenstag','glance-k'),nv);grid.append(nt);
  namedays ??= (pack?.namedays ? Promise.resolve(pack.namedays) : loadJSON('namenstage')).catch(()=>null);
  namedays.then(data=>{const l=data?.tage?.[day.slice(5).replace('-','')];nv.textContent=l?.length?l.slice(0,2).join(', '):'heute keiner'});
  box.append(grid);return box;
}
// ---- Sport im TV ----
function sportCard(day){
  const l=chronik?.sport?.[day];if(!l?.length)return null;
  const box=node('aside','','sportcard');
  box.append(cardHead('📺','Heute im Fernsehen'));
  for(const g of l){const r=node('div','','sport-row'+(g.frei?' sport-free':''));
    const i=node('span',g.i,'sport-ico');i.setAttribute('aria-hidden','true');
    const t=node('div');t.append(node('strong',g.t,'sport-t'),node('span',g.tv,'sport-tv'));
    r.append(i,t,node('span',g.z?g.z+' Uhr':'','sport-z'));box.append(r)}
  return box;
}
// ---- Am Himmel ----
function skyNote(day){
  const h=chronik?.himmel;if(!h)return null;
  const next=new Date(Date.parse(day+'T12:00:00Z')+86400000).toISOString().slice(0,10);
  let text=h[day]?.text,src=h[day]?.src,pre=false;
  if(!text&&h[next]?.pre){text=h[next].pre;src=h[next].src;pre=true}
  if(!text)return null;
  const box=node('aside','','skynote');
  box.append(cardHead('✨',pre?'Morgen am Himmel':'Heute am Himmel'),node('p',text));
  if(src){const s=node('p','','hist-source');s.append('Quelle: ',link(new URL(src).hostname.replace(/^www\./,'')+' ↗',src));box.append(s)}
  return box;
}
// ---- Hintergrund zum Tag (Feiertage) ----
function backgroundCard(day){
  const t=chronik?.hintergrund?.[day];if(!t?.title)return null;
  const box=node('section','','bgcard');
  box.append(cardHead('🕯️','Hintergrund zum Fest'),node('h3',t.title,'bg-title'));
  if(t.intro)box.append(node('p',t.intro,'bg-intro'));
  if(t.sections?.length){
    const more=node('details','','bg-more');more.append(node('summary','Weiterlesen'));
    for(const [hd,tx] of t.sections){more.append(node('h4',hd),node('p',tx))}
    box.append(more);
  }
  if(t.myth){const m=node('div','','bg-myth');m.append(node('p','Stimmt das?','bg-myth-k'),node('p',t.myth[0],'bg-myth-q'),node('p',t.myth[1],'bg-myth-a'));box.append(m)}
  if(t.read){const r=node('div','','bg-read');r.append(node('p','Lesetipp','bg-myth-k'));r.append(link(t.read[0]+' ↗',t.read[2],'bg-read-t'),node('small',t.read[1],'bg-read-src'));
    if(t.read[3]){const det=node('details');det.append(node('summary','Worum geht es?'),node('p',t.read[3]));r.append(det)}box.append(r)}
  if(t.src?.length){const s=node('p','','hist-source');s.append('Quellen: ');t.src.forEach(([n,u],i)=>{if(i)s.append(' · ');s.append(link(n,u))});box.append(s)}
  return box;
}

// ---- Gedenkportal (Volkery Bestattungen, Ochtrup) ----
const memorialBase='https://gemeinsam-trauern.volkery-bestattungen.de';
function memorialCard(){
  const box=node('aside','','memorial');
  box.append(cardHead('🕯️','Gedenkportal'),node('p','Gedenkseiten bei Volkery Bestattungen'));
  const list=node('ul'),status=node('small','Wird geladen …','memorial-status');
  box.append(list,status,link('Zum Gedenkportal von Volkery ↗',memorialBase+'/'));
  (async()=>{
    try{
      if(!inApp)throw Error();
      const r=await fetch('/gedenken.json',{cache:'no-store'});if(!r.ok)throw Error();
      const data=await r.json();if(!Array.isArray(data.orders))throw Error();
      const entries=data.orders.filter(x=>x.fullName&&/^\/begleiten\/[a-z0-9_%.-]+$/i.test(x.relativeUri)).slice(0,6);
      const li=x=>{const l=node('li');l.append(link(x.fullName,memorialBase+x.relativeUri));if(x.dateOfDeath)l.append(node('small','Gestorben am '+x.dateOfDeath));return l};
      list.replaceChildren(...entries.slice(0,1).map(li));
      if(entries.length>1){const more=node('details','','memorial-more');more.append(node('summary',(entries.length-1)+' weitere'));const ul=node('ul');ul.append(...entries.slice(1).map(li));more.append(ul);list.after(more)}
      status.textContent=entries.length?'Stand '+new Date().toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'})+' Uhr':'Keine Einträge verfügbar.';
    }catch{status.textContent='Abruf derzeit nicht möglich. Die Übersicht findest du bei Volkery.'}
  })();
  return box;
}
function creditsBox(){
  const box=node('details','','credits');box.append(node('summary','Quellen und Hinweise'));
  const ul=node('ul');
  const item=(label,...parts)=>{const li=node('li');li.append(node('b',label+': '),...parts);ul.append(li)};
  item('Wetter',link('Open-Meteo','https://open-meteo.com/'),' · Rückblick: ',link('Deutscher Wetterdienst','https://www.dwd.de/'));
  item('Namenstage','Liste nach dem katholischen Heiligenkalender, ohne Gewähr · ',link('katholisch.de','https://namenstage.katholisch.de/'));
  item('Heute vor …','Münsterscher Geschichtskalender, Wikipedia, Heimatverein Ochtrup u. a., jeweils am Eintrag verlinkt');
  item('Sprüche','Karl Wagenfeld (1911/12), ',link('Riesenbecker Platt',weatherWordsSource),', Lostagsregeln nach Wikipedia');
  item('Karten','Geobasis NRW, Preußische Uraufnahme und DTK, Datenlizenz Deutschland – Zero');
  item('Platt-Wort','Karl Wagenfeld, Pflanzennamen im Plattdeutschen des Münsterlandes (1911/12)');
  item('1498','Joachim Hartig (Hg.), Register der Willkommschatzung, Historische Kommission für Westfalen');
  item('Denkmäler','Denkmalliste der Stadt Ochtrup nach Wikipedia, Fotos von Wikimedia Commons mit Urheber am Bild');
  item('Zeitung','Deutsches Zeitungsportal (Digitalisate der ULB Münster u. a.), jeweils mit Link zur Ausgabe');
  item('Mond','eigene Berechnung nach Jean Meeus, Astronomical Algorithms (vereinfacht), Uhrzeiten auf wenige Minuten genau');
  item('Namensherkunft','Westfälisches Ortsnamenbuch (Bände 13 und 17), Pfeifer/DWDS u. a., jeweils am Eintrag genannt');
  item('Am Himmel','sterngucker.de, Star Walk u. a., jeweils am Eintrag verlinkt');
  item('Sonnenzeiten','eigene Berechnung (NOAA-Näherung) für Ochtrup, auf wenige Minuten genau');
  item('Hintergrund zum Fest','Wikipedia, LWL, Vatican News u. a., jeweils am Eintrag verlinkt');
  item('Gedenkseiten',link('Volkery Bestattungen',memorialBase+'/'));
  box.append(ul);
  return box;
}

start().catch(e=>{console.error(e);main.replaceChildren(node('h1','Lesebuch nicht verfügbar'),node('p','Bitte öffne die App erneut.'))});
function storyWrap(article){const s=node('section','','story-card single');s.append(article);return s}

// ---- Historischer Teil: Heute vor …, Sprüche, Preis-Kasten, Wochenfrage ----
function segments(parts){
  const p=node('p','','hist-source');
  for(const x of parts||[])p.append(typeof x==='string'?x:link(x.t+(x.u.startsWith('#')?' →':' ↗'),x.u));
  return p;
}
function churchDate(day){
  const d=dateOf({date:day});
  const month=['Januar','Februar','März','April','Mai','Junius','Julius','August','September','October','November','December'][d.getMonth()];
  return dayFormat.format(d)+', den '+d.getDate()+'. '+month+' '+d.getFullYear();
}
function pastToday(day){
  const e=chronik?.tage?.[day]?.heute;if(!e?.text)return null;
  const year=Number(day.slice(0,4))-e.jahr;
  const box=node('details','','pastday');
  const sum=node('summary');
  const glass=node('span','⏳','ico');glass.setAttribute('aria-hidden','true');
  const when=e.datum?'Vor '+year+' Jahren, am '+e.datum:'Heute vor '+year+' Jahren';
  const head=node('span','','pastday-head');head.append(node('b',when),node('span',' · '+e.ort+' · '+e.jahr,'pastday-place'));
  sum.append(glass,head,node('span',e.kurz,'pastday-short'),node('span','Weiterlesen','pastday-more'));
  box.append(sum);
  const body=node('div','','pastday-body');
  body.append(node('h3',e.titel),node('p',e.text),segments(e.quelle));
  if(e.extra)body.append(segments(['Mehr dazu: ',e.extra]));
  box.append(body);return box;
}
function daySaying(day){
  const s=chronik?.tage?.[day]?.spruch;if(!s)return null;
  const box=node('figure','','saying');
  const tag=node('span',s.art==='Lostag'?'Lostag':s.art==='Wetterwort'?'Wetterwort · Platt':'Platt','saying-tag');
  const q=node('blockquote',s.text);
  const cap=node('figcaption');cap.append(node('span',s.deutsch),' ');
  cap.append(typeof s.quelle==='string'?node('small',s.quelle):link(s.quelle.t+' ↗',s.quelle.u));
  box.append(tag,q,cap);return box;
}
function priceBox(p){
  const box=node('aside','','pricebox');
  box.append(node('p','Was kostete das damals?','pricebox-label'),node('h3',p.titel),node('p',p.text));
  if(p.heute)box.append(node('p',p.heute,'pricebox-now'));
  box.append(typeof p.quelle==='string'?node('small',p.quelle==='aus dem Blatt'?'Zahlen aus diesem Blatt':p.quelle):segments(['Quelle: ',p.quelle]));
  return box;
}
function weekQuestion(day){
  const q=(chronik?.fragen||[]).filter(f=>f.ab<=day&&(dateOf({date:day})-dateOf({date:f.ab}))/864e5<7).pop();
  if(!q)return null;
  const box=node('section','','quizcard');
  box.append(cardHead('❓','Frage der Woche'),node('p',q.frage,'quiz-question'));
  const d=node('details');d.append(node('summary','Auflösung zeigen'),node('p',q.antwort,'quiz-answer'),segments(['Quelle: ',q.quelle]));
  box.append(d);
  const when=dateOf({date:q.ab});const next=new Date(when.getTime()+7*864e5);
  if((chronik.fragen||[]).some(f=>f.ab>q.ab))box.append(node('small','Die nächste Frage kommt am Sonntag, '+longDay.format(next).replace(/ \d{4}$/,'')+'.','quiz-next'));
  return box;
}
function thenAndNow(day){
  const k=chronik?.tage?.[day]?.karte;if(!k)return null;
  const box=node('section','','mapcard');
  box.append(cardHead('🗺️','Damals und heute'),node('p',k.text,'map-text'));
  const stage=node('div','','map-stage');
  const now=node('img');now.src=asset('bilder/karte-'+k.ort+'-heute.jpg');now.alt='Heutige Karte';
  const old=node('img','','map-old');old.src=asset('bilder/karte-'+k.ort+'-damals.jpg');old.alt='Karte um 1840';
  const l1=node('span','um 1840','map-tag map-tag-old'),l2=node('span','heute','map-tag map-tag-now');
  const handle=node('span','','map-handle');handle.setAttribute('aria-hidden','true');
  stage.append(now,old,handle,l1,l2);
  const range=node('input');range.type='range';range.min='0';range.max='100';range.value='50';range.setAttribute('aria-label','Zwischen alter und heutiger Karte wechseln');
  const set=v=>{old.style.clipPath='inset(0 '+(100-v)+'% 0 0)';handle.style.left=v+'%'};
  range.oninput=()=>set(Number(range.value));set(50);
  box.append(stage,range,node('p','Regler nach links: heute · nach rechts: um 1840','map-hint'));
  const src=node('p','','hist-source');src.append('Karten: Geobasis NRW, Preußische Uraufnahme (1836–1850) und Digitale Topographische Karte, ',link('Datenlizenz Deutschland – Zero ↗','https://www.govdata.de/dl-de/zero-2-0'));
  box.append(src);return box;
}

function compareStage(oldSrc,newSrc,oldTag,newTag){
  const stage=node('div','','map-stage');
  const now=node('img');now.src=asset(newSrc);now.alt='Heutige Karte';
  const old=node('img','','map-old');old.src=asset(oldSrc);old.alt='Karte um 1840';
  const handle=node('span','','map-handle');handle.setAttribute('aria-hidden','true');
  stage.append(now,old,handle,node('span',oldTag,'map-tag map-tag-old'),node('span',newTag,'map-tag map-tag-now'));
  const range=node('input');range.type='range';range.min='0';range.max='100';range.value='50';range.setAttribute('aria-label','Zwischen alter und heutiger Karte wechseln');
  const set=v=>{old.style.clipPath='inset(0 '+(100-v)+'% 0 0)';handle.style.left=v+'%'};
  range.oninput=()=>set(Number(range.value));set(50);
  return [stage,range];
}
function mapSource(){
  const src=node('p','','hist-source');
  src.append('Karten: Geobasis NRW, Preußische Uraufnahme (1836–1850) und Digitale Topographische Karte, ',link('Datenlizenz Deutschland – Zero ↗','https://www.govdata.de/dl-de/zero-2-0'));
  return src;
}
/* Mond: vereinfachte Formeln nach Meeus, Ort Ochtrup */
const MOON_LAT=52.207,MOON_LON=7.19,RAD=Math.PI/180;
function jdOf(t){return t/86400000+2440587.5}
function moonPos(t){
  const d=jdOf(t)-2451545.0,T=d/36525;
  const L=218.316+13.176396*d,M=134.963+13.064993*d,F=93.272+13.229350*d,D=297.850+12.190749*d,Ms=357.529+0.98560028*d;
  const lon=L+6.289*Math.sin(M*RAD)+1.274*Math.sin((2*D-M)*RAD)+0.658*Math.sin(2*D*RAD)+0.214*Math.sin(2*M*RAD)-0.186*Math.sin(Ms*RAD)-0.114*Math.sin(2*F*RAD);
  const lat=5.128*Math.sin(F*RAD);
  const eps=(23.439-0.0000004*d)*RAD,l=lon*RAD,b=lat*RAD;
  const ra=Math.atan2(Math.sin(l)*Math.cos(eps)-Math.tan(b)*Math.sin(eps),Math.cos(l));
  const dec=Math.asin(Math.sin(b)*Math.cos(eps)+Math.cos(b)*Math.sin(eps)*Math.sin(l));
  return {ra,dec,T,d,lon:((lon%360)+360)%360};
}
function moonDist(t){const d=jdOf(t)-2451545.0,D=(297.850+12.190749*d)*RAD,Mm=(134.963+13.064993*d)*RAD,M=(357.529+0.98560028*d)*RAD;
  return 385000.56-20905.355*Math.cos(Mm)-3699.111*Math.cos(2*D-Mm)-2955.968*Math.cos(2*D)-569.925*Math.cos(2*Mm)+48.888*Math.cos(M)-3.149*Math.cos(2*D-2*Mm)}
const MOON_EVENTS={
 '2027-02-20':'Halbschatten-Mondfinsternis: In der Nacht auf den 21. Februar, gegen 0:13 Uhr, streift der Vollmond den Halbschatten der Erde. Mit bloßem Auge sieht man höchstens eine leichte Abdunklung am Mondrand.',
 '2027-08-02':'Sonnenfinsternis: Über Ägypten wird es heute für Minuten Nacht. In Ochtrup schiebt sich der Mond um die Mittagszeit nur teilweise vor die Sonne. Nur mit Finsternisbrille hinschauen!'
};
const ZODIAC=[['im Widder','Fruchttag','Früchte und Samen'],['im Stier','Wurzeltag','Wurzelgemüse wie Möhren und Kartoffeln'],['in den Zwillingen','Blütentag','Blumen'],['im Krebs','Blatttag','Salat und Kohl'],['im Löwen','Fruchttag','Früchte und Samen'],['in der Jungfrau','Wurzeltag','Wurzelgemüse wie Möhren und Kartoffeln'],['in der Waage','Blütentag','Blumen'],['im Skorpion','Blatttag','Salat und Kohl'],['im Schützen','Fruchttag','Früchte und Samen'],['im Steinbock','Wurzeltag','Wurzelgemüse wie Möhren und Kartoffeln'],['im Wassermann','Blütentag','Blumen'],['in den Fischen','Blatttag','Salat und Kohl']];
function moonAlt(t){
  const {ra,dec,d}=moonPos(t);
  const gmst=(280.46061837+360.98564736629*d)*RAD,ha=gmst+MOON_LON*RAD-ra,phi=MOON_LAT*RAD;
  return Math.asin(Math.sin(phi)*Math.sin(dec)+Math.cos(phi)*Math.cos(dec)*Math.cos(ha))/RAD;
}
function moonIllum(t){
  const d=jdOf(t)-2451545.0;
  const D=(297.850+12.190749*d)*RAD,M=(357.529+0.98560028*d)*RAD,Mm=(134.963+13.064993*d)*RAD;
  const i=Math.PI-D-6.289*RAD*Math.sin(Mm)+2.100*RAD*Math.sin(M)-1.274*RAD*Math.sin(2*D-Mm)-0.658*RAD*Math.sin(2*D)-0.214*RAD*Math.sin(2*Mm)-0.110*RAD*Math.sin(D);
  return (1+Math.cos(i))/2;
}
const SYN=29.530588853;
function moonAge(t){const ref=Date.UTC(2000,0,6,18,14);let a=((t-ref)/86400000)%SYN;return a<0?a+SYN:a}
function nextPhase(t,target){/* target: 0 Neumond, 0.5 Vollmond – grob über Alter, dann über Beleuchtung verfeinern */
  let age=moonAge(t),dt=((target*SYN-age)%SYN+SYN)%SYN;if(dt<0.5)dt+=SYN;
  let best=t+dt*86400000,bv=null;
  for(let h=-30;h<=30;h++){const x=best+h*3600000,v=moonIllum(x);if(bv===null||(target?v>bv:v<bv)){bv=v;var bx=x}}
  return bx;
}
function riseSet(day){
  const start=new Date(day+'T00:00:00').getTime();let rise=null,set=null,prev=moonAlt(start)+0.3;
  for(let m=10;m<=1440;m+=10){const t=start+m*60000,a=moonAlt(t)+0.3;
    if(prev<0&&a>=0&&!rise)rise=t-10*60000*a/(a-prev);if(prev>=0&&a<0&&!set)set=t-10*60000*a/(a-prev);prev=a}
  return {rise,set};
}
function moonCard(day){
  const now=Date.now(),real=day===isoTodayReal();
  const t=real?now:new Date(day+'T21:00:00').getTime();
  const age=moonAge(t),ill=moonIllum(t),waxing=age<SYN/2;
  const names=[[1.2,'Neumond','🌑'],[6.4,'Zunehmende Sichel','🌒'],[8.4,'Erstes Viertel','🌓'],[13.8,'Zunehmender Mond','🌔'],[15.8,'Vollmond','🌕'],[21.1,'Abnehmender Mond','🌖'],[23.1,'Letztes Viertel','🌗'],[28.3,'Abnehmende Sichel','🌘'],[99,'Neumond','🌑']];
  const [,name,icon]=names.find(n=>age<n[0]);
  const box=node('section','','mooncard');
  box.append(cardHead('🌙','Der Mond über Ochtrup'));
  const hero=node('div','','moon-hero');
  hero.append(node('span',icon,'moon-big'));
  const txt=node('div');txt.append(node('p',name,'moon-name'),node('p',Math.round(ill*100)+' % beleuchtet · '+(waxing?'zunehmend':'abnehmend')+' · '+Math.round(age)+' Tage alt','moon-sub'));
  hero.append(txt);box.append(hero);
  const fmt=new Intl.DateTimeFormat('de-DE',{hour:'2-digit',minute:'2-digit'});
  const fd=new Intl.DateTimeFormat('de-DE',{weekday:'short',day:'numeric',month:'long'});
  const {rise,set}=riseSet(day);
  const dl=node('dl','','moon-facts');
  const row=(k,v)=>{dl.append(node('dt',k),node('dd',v))};
  row('Mondaufgang',rise?fmt.format(rise)+' Uhr':'heute keiner');
  row('Monduntergang',set?fmt.format(set)+' Uhr':'heute keiner');
  const base=new Date(day+'T00:00:00').getTime();
  row('Nächster Vollmond',fd.format(nextPhase(base,0.5)));
  row('Nächster Neumond',fd.format(nextPhase(base,0)));
  box.append(dl);
  const noon=new Date(day+'T12:00:00').getTime();
  const pos=moonPos(noon),z=ZODIAC[Math.floor(pos.lon/30)];
  const up=moonPos(noon+12*3600000).dec>moonPos(noon-12*3600000).dec;
  const farm=node('div','','moon-farm');
  farm.append(node('p','Mond '+z[0]+' · '+z[1]+' · '+(up?'aufsteigend':'absteigend'),'moon-farm-head'));
  farm.append(node('p','Nach altem Bauern- und Gärtnerbrauch ein guter Tag für '+z[2]+'. '+(up?'Aufsteigender Mond galt als Erntezeit: Was über der Erde wächst, wird jetzt gepflückt.':'Absteigender Mond galt als Pflanzzeit: Setzen, Umpflanzen und Düngen.'),'moon-farm-text'));
  farm.append(node('p','Volksbrauch, keine Wissenschaft.','moon-farm-note'));
  box.append(farm);
  const ds=[];for(let h=-36;h<=60;h++)ds.push(moonDist(new Date(day+'T00:00:00').getTime()+h*3600000));
  let mi=0,ma=0;ds.forEach((v,i)=>{if(v<ds[mi])mi=i;if(v>ds[ma])ma=i});
  const inDay=i=>i>=36&&i<60&&i>0&&i<ds.length-1;
  const notes=[];
  if(inDay(mi))notes.push(moonIllum(noon)>0.9&&ds[mi]<362000?'Supermond: Der Mond steht heute nah an der Erde, nur rund '+(Math.round(ds[mi]/1000)*1000).toLocaleString('de-DE')+' km entfernt, und wirkt als fast voller Mond etwas größer und heller.':'Erdnähe: Der Mond kommt der Erde heute besonders nahe, rund '+(Math.round(ds[mi]/1000)*1000).toLocaleString('de-DE')+' km.');
  if(inDay(ma))notes.push('Erdferne: Heute ist der Mond am weitesten weg, rund '+(Math.round(ds[ma]/1000)*1000).toLocaleString('de-DE')+' km.');
  if(MOON_EVENTS[day]&&!chronik?.himmel?.[day])notes.push(MOON_EVENTS[day]);
  for(const n of notes)box.append(node('p',n,'moon-event'));
  box.append(node('p','Zeiten für Ochtrup, auf wenige Minuten genau berechnet.','hist-source'));
  return box;
}
function nameCard(day){
  const n=chronik?.tage?.[day]?.name;if(!n)return null;
  const box=node('section','','plattcard namecard');
  box.append(cardHead('🔤','Woher kommt der Name?'));
  box.append(node('p',n.titel,'platt-word'),node('p',n.text,'platt-expl'));
  const src=node('p','','hist-source');src.append((n.sicher?'Deutung: '+n.sicher+'. ':'')+'Quelle: '+n.quelle);box.append(src);
  return box;
}
function plattCard(day){
  const w=chronik?.tage?.[day]?.plattwort;if(!w)return null;
  const box=node('section','','plattcard');
  box.append(cardHead('🗣️','Platt-Wort des Tages'));
  const h=node('p','','platt-word');h.append(node('strong',w.wort),' ',node('span','· '+w.deutsch,'platt-de'));box.append(h);
  if(w.spruch)box.append(node('blockquote',w.spruch,'platt-quote'));
  if(w.erkl)box.append(node('p',w.erkl,'platt-expl'));
  const q=w.quelle||chronik.plattquelle;const src=node('p','','hist-source');src.append('Aus: ',link(q.t+' ↗',q.u));box.append(src);
  return box;
}
function card1498(day){
  const n=chronik?.tage?.[day]?.n1498;if(!n)return null;
  const box=node('section','','card1498');
  box.append(cardHead('📜','Ochtruper von 1498'));
  const e=node('p','','reg-entry');e.append(node('span',n.name,'reg-name'));if(n.zusatz)e.append(node('span',n.zusatz,'reg-add'));box.append(e);
  box.append(node('p',n.text));
  const g=node('details');g.append(node('summary','Was heißen die Kürzel?'),node('p','„c. uxore“ heißt „mit Ehefrau“, „c. filia“ „mit Tochter“, „c. filio“ „mit Sohn“, „c. famula“ „mit Magd“. Eine Zahl allein steht oft ohne Erklärung. Die Liste entstand für die Willkommschatzung des Bischofs Konrad von Rietberg.'));box.append(g);
  const src=node('p','','hist-source');src.append('Quelle: Joachim Hartig (Hg.), Die Register der Willkommschatzung von 1498 und 1499 im Fürstbistum Münster, Teil 1, ',link('S. '+n.seite+' ↗',n.url));box.append(src);
  return box;
}
function hofCard(day){
  const h=chronik?.tage?.[day]?.hof;if(!h)return null;
  const box=node('section','','mapcard hofcard');
  box.append(cardHead('🏡','Hof der Woche: '+h.name),node('p',h.text,'map-text'));
  box.append(...compareStage('bilder/hof-'+h.bild+'-damals.jpg','bilder/hof-'+h.bild+'-heute.jpg','um 1840','heute'));
  box.append(node('p','Der Hof steht in der Mitte des Ausschnitts.','map-hint'),mapSource());return box;
}
function raetselCard(day){
  const r=chronik?.tage?.[day]?.raetsel;if(!r)return null;
  const box=node('section','','mapcard raetselcard');
  box.append(cardHead('🔎','Wo ist das?'),node('p','Ein Ort aus der Gegend auf der Karte um 1840. Erkennst du ihn? Manchmal verrät die alte Schrift schon den Namen.','map-text'));
  const img=node('img','','raetsel-img');img.src=asset('bilder/raetsel-'+r.bild+'-damals.jpg');img.alt='Kartenausschnitt um 1840';box.append(img);
  const d=node('details');d.append(node('summary','Auflösung zeigen'),node('p',r.text,'quiz-answer'));
  const now=node('img','','raetsel-img');now.src=asset('bilder/raetsel-'+r.bild+'-heute.jpg');now.alt=r.antwort+' heute';d.append(now);
  box.append(d,mapSource());return box;
}
function denkmalCard(day){
  const m=chronik?.tage?.[day]?.denkmal;if(!m)return null;
  const box=node('section','','denkmalcard');
  box.append(cardHead('🏛️','Denkmal der Woche'));
  const f=chronik.fotos?.[m.bild];
  if(f){const fig=node('figure');const im=node('img');im.src=asset('bilder/denkmal-'+m.bild+'.jpg');im.alt=m.name;const c=node('figcaption');c.append('Foto: '+f[0]+', ',link(f[1]+' ↗',f[2]));fig.append(im,c);box.append(fig)}
  box.append(node('h3',m.name),node('p',m.adresse+(m.bauzeit?' · erbaut '+m.bauzeit:''),'denkmal-meta'),node('p',m.text));
  const src=node('p','','hist-source');src.append('Quelle: ',link(m.quelle.t+' ↗',m.quelle.u));box.append(src);
  return box;
}
function newspaperCard(day){
  const z=chronik?.tage?.[day]?.zeitung;if(!z)return null;
  const box=node('section','','newscard');
  box.append(cardHead('📰','Die Zeitung vor 100 Jahren'));
  box.append(node('p',z.kopf,'news-head'));
  for(const m of z.meldungen){const p=node('p','','news-item');if(m.titel)p.append(node('b',m.titel+' '));p.append(m.text);box.append(p)}
  const src=node('p','','hist-source');src.append('Quelle: ',link('Ausgabe im Deutschen Zeitungsportal ↗',z.url),' · Zusammengefasst nach dem OCR-Text');box.append(src);
  return box;
}

if(testDay){addEventListener('DOMContentLoaded',()=>{
  const bar=document.createElement('div');bar.className='testbar';
  const go=v=>{const u=new URL(location.href);u.searchParams.set('datum',v);u.hash='';if(document.fullscreenElement){history.replaceState(null,'',u.toString());testDayNow=v;inp.value=v;currentDay=v;viewKey='';window.scrollTo(0,0);render()}else location.href=u.toString()};
  const shift=n=>{const [y,m,d]=testDayNow.split('-').map(Number);const x=new Date(y,m-1,d+n,12);go([x.getFullYear(),String(x.getMonth()+1).padStart(2,'0'),String(x.getDate()).padStart(2,'0')].join('-'))};
  const prev=document.createElement('button');prev.textContent='◀';prev.onclick=()=>shift(-1);
  const inp=document.createElement('input');inp.type='date';inp.value=testDay;inp.min='2026-12-24';inp.max='2027-12-23';inp.onchange=()=>inp.value&&go(inp.value);
  const next=document.createElement('button');next.textContent='▶';next.onclick=()=>shift(1);
  const lab=document.createElement('span');lab.textContent='Testdatum';
  const fs=document.createElement('button');fs.textContent='⛶';fs.title='Vollbild';
  const full=()=>{const el=document.documentElement;if(document.fullscreenElement)return document.exitFullscreen?.();(el.requestFullscreen||el.webkitRequestFullscreen)?.call(el,{navigationUI:'hide'})?.catch?.(()=>{})};
  fs.onclick=e=>{e.stopPropagation();full()};
  addEventListener('pointerdown',function once(e){if(bar.contains(e.target))return;removeEventListener('pointerdown',once,true);if(!document.fullscreenElement)full()},true);
  bar.append(lab,prev,inp,next,fs);document.body.append(bar);
})}
