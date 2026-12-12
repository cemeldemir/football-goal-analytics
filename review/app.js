const app = document.querySelector('#app')
const tabs = [...document.querySelectorAll('nav button')]
let day = 0, selected = -1, future = false, offset = 0
const date = (i,format) => new Date(Date.UTC(2026,11,11-i)).toLocaleDateString('en-GB',{timeZone:'UTC',...format})
const heading = (title,desc,controls='') => `<div class="row"><div><h1>${title}</h1><p>${desc}</p></div>${controls}</div>`
const pitch = `<svg aria-hidden="true" viewBox="0 0 500 220" preserveAspectRatio="xMaxYMid slice">
<g transform="translate(320,100) rotate(-22)" stroke="#a1f9b7" fill="none" stroke-width="2" opacity=".35">
<path stroke-width="55" opacity=".14" d="M-260 -200v400m110 0v-400m110 0v400m110 0v-400m110 0v400"/>
<rect x="-280" y="-165" width="560" height="330"/><path d="M0 -165v330M280 -95H180V95H280M280 -40H240V40H280"/>
<circle r="64"/><circle r="4" fill="white"/><path d="M180 -44Q142 0 180 44"/></g>
<path d="M110 170Q170 12 330 95T490 42" stroke="#c1ff62" stroke-width="2" stroke-dasharray="6 7" fill="none"/>
<circle cx="329" cy="94" r="18" fill="#c1ff62" opacity=".25"/><circle cx="329" cy="94" r="9" fill="#c1ff62"/></svg>`
const meter = (label,n) => `<div class="row"><b>${label}</b><span>${n} / 80</span></div><div class="track"><div style="width:${100*n/80}%"></div></div>`
// Upcoming uses UTC date buckets. A verified empty day must have a receipt.
const scheduleDays = {}
function timeInTurkey(iso) {
  return new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Istanbul',day:'numeric',month:'short',
    hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(new Date(iso))+' TSİ'
}
function renderSchedule(rows){
  const root=app.querySelector('#upcoming')
  for(const [iso,i,home,away,raw,form] of rows){
    const item=document.createElement('div')
    item.className='fixture'
    const label=document.createElement('small')
    label.textContent=leagues[i].name+' · '+timeInTurkey(iso)
    const teams=document.createElement('div')
    teams.className='teams'
    for(const value of [home,'vs',away]){
      const team=document.createElement('span')
      team.textContent=value
      teams.append(team)
    }
    item.append(label,teams)
    const detail=document.createElement('details')
    const summary=document.createElement('summary')
    summary.textContent='Venue form · Last 5 / 10'
    detail.append(summary)
    for(const [side,name] of [[0,home],[1,away]]){
      const title=document.createElement('h3')
      title.textContent=name+(side?' · Away':' · Home')
      detail.append(title)
      for(const [j,limit] of [5,10].entries()){
        const [n,gf,ga,kg]=form[2*side+j]
        const line=document.createElement('div')
        line.className='formline'
        const range=document.createElement('b')
        range.textContent='Last '+limit
        const stats=document.createElement('div')
        stats.textContent=n ? 'BTTS '+kg+'/'+n+' ('+Math.round(100*kg/n)+'%) · Goals '+gf+' for / '+ga+' against' : 'No recorded matches'
        line.append(range,stats)
        detail.append(line)
      }
    }
    const note=document.createElement('p')
    note.textContent='Recorded league finals only · venue split across seasons. Gaps may affect samples. Historical rates are descriptive. xG unavailable.'
    detail.append(note)
    const meta=document.createElement('div')
    meta.className='forecast'
    meta.textContent='Forecast pending · KG VAR / YOK prices unavailable'
    if(raw>1){
      const flag=document.createElement('div')
      flag.className='reviewed'
      flag.textContent='Identity reviewed · '+raw+' source rows, one fixture'
      item.append(flag)
    }
    item.append(meta,detail)

    root.append(item)
  }
}
function game(){
  const pool = selected < 0 ? leagues : [leagues[selected]]
  const head=heading('Game Center',future?'Upcoming · 12–19 Dec 2026 · UTC dates':'Finished matches · 5–11 Dec 2026 · UTC kickoff dates',
    `<select aria-label="League"><option value="-1">All leagues (20)</option>${leagues.map((l,i)=>`<option value="${i}" ${selected===i?'selected':''}>${l.name}</option>`).join('')}</select>`)+
    `<div class="modes" role="group" aria-label="Match view">
    <button data-mode="results" aria-pressed="${!future}">Results</button>
    <button data-mode="upcoming" aria-pressed="${future}">Upcoming</button></div>`
  if(future){
    const key='2026-12-'+(12+offset)
    const feed=scheduleDays[key]
    const rows=feed ? feed.rows.filter(([,i])=>selected<0||selected===i) : []
    app.innerHTML=head+`<section class="hero" aria-live="polite">${pitch}
      <div class="eyebrow">${date(-1-offset,{weekday:'long',day:'numeric',month:'long'})} · UTC</div>
      <h2>${feed?rows.length+' upcoming':'Schedule unverified'}</h2>
      <p>${feed?'PitchAPI snapshot · '+feed.observed:'No provider snapshot for this date.'}</p></section>
      <div class="datebar future">${Array.from({length:8},(_,n)=>`<button data-future="${n}" aria-pressed="${offset===n}" class="${offset===n?'active':''}" aria-label="${n+12} December"><small>${date(-1-n,{weekday:'short'})}</small>${n+12}</button>`).join('')}</div>
      <div class="layout"><section class="panel" id="upcoming"><h2>Fixtures</h2>
      <p>${!feed?'No verified receipt for this date. The number of matches is unknown.':rows.length?'Home on the left · Away on the right':'No upcoming fixtures returned for this selection.'}</p></section>
      <aside class="panel"><h2>Daily shortlist</h2><p>No selections. Ranking needs calibrated forecasts and data quality checks.</p><h2>Kickoff times</h2><p>Choose a UTC date. Kickoffs use Türkiye time (TSİ, UTC+3). Late matches can start the next day in Türkiye.</p>
      <p>No verified prices for these fixtures.</p><button id="health">View data health →</button></aside></div>`
    renderSchedule(rows)
  } else {
  const active = pool.filter(l=>l.days[day]>0).sort((a,b)=>b.days[day]-a.days[day])
  const total = active.reduce((s,l)=>s+l.days[day],0)
  const end = 0
  const arrow = (offset,label,icon)=>`<button class="arrow" aria-label="${label}" data-i="${day+offset}" ${day+offset<0||day+offset>6?'disabled':''}>${icon}</button>`
  app.innerHTML=head+
    `<section class="hero" aria-live="polite">${pitch}<div class="eyebrow">${date(day,{weekday:'long',day:'numeric',month:'long'})}</div>
    <strong>${total}</strong><b>finished ${total===1?'match':'matches'}</b>
    <p>${active.length} of ${pool.length} ${pool.length===1?'league':'leagues'} with results</p><p>Snapshot · ${asOf}</p></section>
    <div class="datebar">${arrow(1,'Previous day','‹')}${Array.from({length:7},(_,j)=>{
      const i=end+6-j
      return `<button data-i="${i}" aria-pressed="${i===day}" class="${i===day?'active':''}" aria-label="${date(i,{day:'numeric',month:'long'})}"><small>${date(i,{weekday:'short'})}</small>${date(i,{day:'numeric'})}</button>`
    }).join('')}${arrow(-1,'Next day','›')}</div>
    <div class="layout"><section class="panel"><div id="results" aria-live="polite"></div><h2>Finished by league</h2>
    ${active.map(l=>`<div class="stat"><span class="flag">${l.flag}</span><div><b>${l.name}</b><small>${l.country}</small></div><strong>${l.days[day]}</strong></div>`).join('')||'<p>No finished matches recorded for this selection.</p>'}
    </section>
    <aside class="panel"><h2>Both teams scored</h2>
    <p>Selected day and league filter</p>
    <div class="stat">KG VAR<strong>${pool.reduce((sum,l)=>sum+snapshot.filter(([stamp,i,,,a,b])=>leagues[i]===l && Number(stamp.slice(-2))===11-day && a>0 && b>0).length,0)}</strong></div>
    <div class="stat">KG YOK<strong>${snapshot.filter(([stamp,i,,,a,b])=>pool.includes(leagues[i]) && Number(stamp.slice(-2))===11-day && (!a||!b)).length}</strong></div>
    <h2>Discovery sample</h2><p>All leagues · 40 league-seasons</p>
    ${meter('Final scores',80)}${meter('Expected goals',80)}
    <p>BTTS odds unavailable from PitchAPI.</p><button id="health">View data health →</button></aside></div>`
  renderResults(snapshot,new Date(Date.UTC(2026,11,11-day)).toISOString().slice(0,10),selected,total)
  }
  app.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{
    future=b.dataset.mode==='upcoming'
    game()
    app.querySelector('[data-mode][aria-pressed=true]').focus()
  })
  app.querySelectorAll('[data-future]').forEach(b=>b.onclick=()=>{
    offset=Number(b.dataset.future)
    game()
    app.querySelector('.future .active').focus()
  })
  app.querySelector('select').onchange=e=>{selected=Number(e.target.value);game();app.querySelector('select').focus()}
  app.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{
    day=Number(b.dataset.i)
    const label=b.getAttribute('aria-label')
    game()
    const next=app.querySelector(`button[aria-label="${label}"]`)
    ;(next&&!next.disabled?next:app.querySelector('.active')).focus()
  })
  document.querySelector('#health').onclick=()=>{show(2);tabs[2].focus()}
}
function explorer(){
  app.innerHTML=heading('League Explorer','5–11 Dec UTC results · Season totals from 11 Dec discovery')+
    `<div class="tools"><input type="search" placeholder="Search leagues or countries" aria-label="Search leagues or countries"><select aria-label="Country"><option value="">All countries</option>${[...new Set(leagues.map(l=>l.country))].sort().map(c=>`<option>${c}</option>`).join('')}</select><b aria-live="polite"></b></div><div class="grid"></div>`
  const input=app.querySelector('input'), country=app.querySelector('select')
  const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
  function filter(){
    const list=leagues.filter(l=>(!country.value||country.value===l.country)&&norm(l.name+' '+l.country).includes(norm(input.value.trim())))
    app.querySelector('.tools b').textContent=list.length+' / 20'
    app.querySelector('.grid').innerHTML=list.map(l=>`<article><span class="flag">${l.flag}</span><div><small>${l.country}</small><h2>${l.name}</h2>
    <p><b>${l.days.reduce((a,b)=>a+b,0)} this week</b><br>Season totals<br>${l.country==='Norway'?'2026':'2026/27'} · <b>${l.finished[0]}</b><br>${l.country==='Norway'?'2025':'2025/26'} · <b>${l.finished[1]}</b></p>
    <span class="tag">4/4 scored · 4/4 xG</span><p>Earlier season blocked by plan</p></div></article>`).join('')||'<p>No matches. Clear the search or change country.</p>'
  }
  input.oninput=country.onchange=filter
  filter()
}
function health(){
  app.innerHTML=heading('Data Health','PitchAPI · Football DB snapshot · '+asOf)+
    `<section class="panel health"><h2>5–11 December · UTC</h2>
    <b>${snapshot.length} finished</b> · ${snapshot.filter(r=>r[4]&&r[5]).length} KG VAR · ${snapshot.filter(r=>!r[4]||!r[5]).length} KG YOK
    <p>Results snapshot only. ${Object.keys(scheduleDays).length===8 ? Object.values(scheduleDays).reduce((n,f)=>n+f.rows.length,0)+' matchups from 226 provider rows · 12–19 Dec UTC. Two reviewed duplicates grouped. Calendar captured 12 Dec, 10:16 UTC.' : 'Upcoming coverage unverified.'} This is a snapshot, not a live feed.</p></section>`+
    `<div class="layout"><section class="panel"><h2>Post-match statistics</h2>
    <p>12 Dec 2026 · 12:37 UTC · 40 league-seasons</p>
    <div class="stat">Finals sampled<strong>146 / 9,188</strong></div>
    <p>6 pilot + 40 stratified + 100 new · 292 team records. Each metric counts matches with both sides available.</p>
    ${[['Expected goals',145],['Shots',146],['Shots on target',146],['Derived xGA',145],['Direct xGA',0]].map(([name,n])=>
      `<div class="stat">${name}<strong>${n} / 146</strong></div>`).join('')}
    <p>Derived xGA uses the opponent’s xG. One missing pair stays unknown. These observations were captured after the matches and are excluded from pregame forecasts.</p></section>
    <aside class="panel"><h2>Coverage checks</h2>
    <div class="stat">Leagues<strong>20</strong></div>
    <div class="stat">Latest batch<strong>100 / 100</strong></div>
    <p>All 100 had paired xG, shots and shots on target. This sample cannot establish full historical coverage.</p>
    <h2>Norway · 2026</h2><p>192 stored finals against 232 official results through 6 Dec. Forty missing fixtures and two kickoff discrepancies are under review.</p>
    <h2>Prematch data</h2><p>No verified odds feed or calibrated model. Form cards use recorded results only.</p></aside></div>`
}
function lab(){
  app.innerHTML=heading('Model Lab · BTTS Board','Research plan · No models trained or predictions available')+
    '<div class="grid">'+[['Poisson','Baseline goal rates'],['Dixon-Coles','Low-score dependence'],['xG','Prior-match chance quality'],['Logistic Regression','Both teams scoring'],['Gradient Boosting','Nonlinear interactions']].map(([n,d])=>`<article><div><h2>${n}</h2><p>${d}</p><span class="tag">Planned</span></div></article>`).join('')+'</div><div class="row"><p>Confidence, disagreement and market probability unavailable. Next gate · Validate pregame feature availability and chronological evaluation before training.</p></div>'
}
function show(i){
  tabs.forEach((t,j)=>t.setAttribute('aria-current',String(i===j)))
  ;[game,explorer,health,lab][i]()
}
tabs.forEach((t,i)=>t.onclick=()=>show(i))
show(0)
