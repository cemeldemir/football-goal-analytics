export const issuer = 'https://token.actions.githubusercontent.com'
export const endpoint = 'https://heehctawxzhagzsuysyn.supabase.co/functions/v1/fga-strata'
export const repo = 'cemeldemir/football-goal-analytics'
export const ref = 'refs/heads/sprint1/strata-1212'
export const workflow = repo + '/.github/workflows/strata.yml@' + ref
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
export function validate(rows){
  assert(Array.isArray(rows)&&rows.length===40)
  const ids=new Set()
  for(const row of rows){
    assert(Array.isArray(row)&&row.length===10)
    const [id,stamp,...values]=row
    assert(typeof id==='string' && /^[a-zA-Z0-9_-]{1,80}$/.test(id)&&!ids.has(id))
    ids.add(id)
    assert(typeof stamp==='string' && stamp.endsWith('Z') && Math.abs(Date.now()-Date.parse(stamp))<300000)
    for(let i=0;i<6;i+=2){
      const pair=values.slice(i,i+2)
      assert(pair.every(v=>v===null)||pair.every(v=>Number.isFinite(v)&&v>=0&&v<=200&&(i===0||Number.isInteger(v))))
    }
    assert(typeof row[8]==='string' && /^[PMIC]{4}$/.test(row[8]) && typeof row[9]==='boolean')
    for(let j=0;j<3;j++)assert((values[2*j]!==null)===(row[8][j]==='P'))
    assert(values[4]===null||(values[2]!==null&&values[4]<=values[2]&&values[5]<=values[3]))
  }
}
