// The public build contains no match records.
const snapshot = []
const asOf = '12 Dec 2026 · 09:20 UTC'
for(const l of leagues) l.days=Array(7).fill(0)
for(const [iso,i] of snapshot) leagues[i].days[11-Number(iso.slice(-2))]++

function kg(home, away) {
  return home > 0 && away > 0 ? 'KG VAR' : 'KG YOK'
}
function renderResults(rows, iso, league, count) {
  const root = document.querySelector('#results')
  const add = (el, tag, label, cls='') => {
    const node = document.createElement(tag)
    node.className = cls
    node.textContent = label
    el.append(node)
    return node
  }
  const matches = rows.filter(([stamp, i, home, away, a, b]) =>
    stamp === iso && Number.isInteger(i) && leagues[i] && (league === -1 || i === league) &&
    [home, away].every(s=>typeof s==='string' && s.trim()) &&
    [a,b].every(n=>Number.isInteger(n) && n>=0 && n<=999))
  add(root,'h2','Match results')
  if (!matches.length) {
    add(root,'p',!snapshot.length ? 'No private results loaded.' :
      'No finished matches recorded for this selection.')
    return
  }
  add(root,'p',iso+' UTC · Home on the left, away on the right. KG VAR means both teams scored. KG YOK means at least one did not.')
  for (const [,i,home,away,a,b] of matches) {
    const item = add(root,'div','','fixture')
    const top=add(item,'div','','matchhead')
    add(top,'small',leagues[i].name)
    const teams = add(item,'div','','teams')
    add(teams,'span',home)
    add(teams,'strong',a+' – '+b)
    add(teams,'span',away)
    add(top,'b',kg(a,b),a && b ? 'tag' : 'tag nil')
  }
}
