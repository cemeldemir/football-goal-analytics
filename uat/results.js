// The public build contains no match records.
const snapshot = []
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
    add(root,'p',count ? 'The 11 Dec, 22:10 UTC snapshot contains league totals only. Team names and final scores require a private connection.' :
      'No finished matches recorded for this selection.')
    return
  }
  add(root,'p',iso+' UTC · Home / Away · KG VAR means both teams scored.')
  for (const [,i,home,away,a,b] of matches) {
    const item = add(root,'div','','fixture')
    add(item,'small',leagues[i].name)
    const teams = add(item,'div','','teams')
    add(teams,'span',home)
    add(teams,'strong',a+' – '+b)
    add(teams,'span',away)
    add(item,'b',kg(a,b),a && b ? 'tag' : 'tag nil')
  }
}
