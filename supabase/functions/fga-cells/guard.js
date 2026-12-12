import { targets } from './targets.js'
export const issuer = 'https://token.actions.githubusercontent.com'
export const endpoint = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-cells'
export const repo = 'cemeldemir/football-goal-analytics'
export const ref = 'refs/heads/sprint1/calendar-1212'
export const workflow = repo + '/.github/workflows/cells.yml@' + ref
export function assert(ok) { if (!ok) throw Error('denied') }

export async function authenticate(jwtVerify, keys, jwt, digest, revision) {
  const audience = endpoint+'#'+digest
  const {payload:p} = await jwtVerify(jwt,keys,{
    issuer,audience,algorithms:['RS256'],maxTokenAge:120,
    requiredClaims:['exp','iat','nbf','jti','sub']
  })
  const expected = {repository:repo,repository_id:'1493226102',repository_owner:'cemeldemir',
    repository_owner_id:'65430877', actor:'cemeldemir',actor_id:'65430877',
    event_name:'push',ref,ref_type:'branch',sha:revision,workflow_ref:workflow,
    workflow_sha:revision,run_attempt:'1',runner_environment:'github-hosted',aud:audience}
  for (const [k,v] of Object.entries(expected)) assert(p[k]===v)
  assert(/^[a-f0-9]{40}$/.test(revision) && /^[0-9]{1,20}$/.test(p.run_id))
  assert(typeof p.jti==='string' && /^[a-zA-Z0-9_-]{8,150}$/.test(p.jti))
  assert(!p.head_ref && !p.base_ref && (!p.job_workflow_ref || p.job_workflow_ref===workflow))
  assert(p.exp>p.iat && p.exp-p.iat<=600)
  return p
}

const id = s=>typeof s==='string' && /^[a-zA-Z0-9_-]{1,80}$/.test(s)
const tuple = (v,n)=>Array.isArray(v) && v.length===n
export function validate(doc) {
  assert(Object.keys(doc).sort().join(',')==='cell,flags,games,leagues,observed')
  const {observed,leagues,games,cell,flags}=doc
  assert(Number.isInteger(cell)&&cell>=0&&(cell<30||cell>=40&&cell<48))
  assert(tuple(flags,3)&&flags.every(x=>Number.isInteger(x)&&x>=0&&x<10000))
  assert(typeof observed==='string' && observed.endsWith('Z') && Math.abs(Date.now()-Date.parse(observed))<300000)
  assert(tuple(leagues,20) && Array.isArray(games) && games.length<=900)
  const ids=new Set(), teams=new Map(), fixtures=new Set()
  leagues.forEach((l,i)=>{
    assert(tuple(l,3))
    const [key,country,name]=l
    assert(id(key)&& !ids.has(key) && targets[i][0].split(' ').includes(country) &&
      targets[i][1].split('|').includes(name))
    ids.add(key)
  })

  for(const row of games){
    assert(tuple(row,8))
    const [key,index,stamp,h,a,x,y,status]=row
    assert(id(key) && !fixtures.has(key) && Number.isInteger(index) && leagues[index])
    fixtures.add(key)
    assert(typeof stamp==='string' && new Date(stamp).toISOString()===stamp.replace('Z','.000Z'))
    if(cell<40){
      assert(index===cell%20 && stamp>='2024-01-01' && stamp<'2026-12-13' && Date.parse(stamp)<=Date.parse(observed))
      assert(status==='finished' && [x,y].every(n=>Number.isInteger(n)&&n>=0&&n<=99))
    }else{
      assert(stamp.startsWith('2026-12-'+(cell-28)+'T') && Date.parse(stamp)>Date.parse(observed))
      assert(status==='not_started' && x===null && y===null)
    }
    for(const t of [h,a]){
      assert(tuple(t,2)&&id(t[0])&&typeof t[1]==='string'&&t[1].length<=150&&t[1].trim() &&
        !/[\p{C}<>]/u.test(t[1])&&(!teams.has(t[0])||teams.get(t[0])===t[1]))
      teams.set(t[0],t[1])
    }
    assert(h[0]!==a[0])
  }
}
