import {SignJWT,generateKeyPair,jwtVerify} from 'jose'
import {authenticate,validate,issuer,endpoint,repo,ref,workflow} from '../supabase/functions/fga-cells/guard.js'
import {targets} from '../supabase/functions/fga-cells/targets.js'
import assert from 'node:assert/strict'
const key=await generateKeyPair('RS256'), other=await generateKeyPair('RS256')
const revision='a'.repeat(40), digest='b'.repeat(64), now=Math.floor(Date.now()/1000)
const claims={iss:issuer,sub:'test',aud:endpoint+'#'+digest,jti:'test-12345',iat:now,nbf:now-1,exp:now+300,
  repository:repo,repository_id:'1493226102',repository_owner:'cemeldemir',repository_owner_id:'65430877',
  actor:'cemeldemir',actor_id:'65430877',ref,ref_type:'branch',sha:revision,workflow_ref:workflow,
  workflow_sha:revision,runner_environment:'github-hosted',event_name:'push',run_id:'1',run_attempt:'1'}
async function test(p={},signer=key){
  const jwt=await new SignJWT({...claims,...p}).setProtectedHeader({alg:'RS256'}).sign(signer.privateKey)
  return authenticate(jwtVerify,key.publicKey,jwt,digest,revision)
}
await test()
await assert.rejects(test({},other))
for(const k of ['iss','aud','repository','repository_id','ref','sha','event_name','workflow_ref','workflow_sha','actor_id','run_attempt','runner_environment'])
  await assert.rejects(test({[k]:'wrong'}))
await assert.rejects(test({exp:now-5}))
const doc={cell:30,flags:[0,0,0],observed:new Date().toISOString(),leagues:targets.map(([c,n],i)=>[String(i),c.split(' ')[0],n.split('|')[0]]),
 games:Array.from({length:191},(_,i)=>[String(i),10,'2026-12-'+(i<19?'11':'05')+'T00:00:00Z',['a','A'],['b','B'],0,1,'finished'])}
validate(doc)
for(const cell of [0,29,40,47]) assert.throws(()=>validate({...doc,cell}))
for(const [i,v] of [[0,'1'],[1,20],[2,'2027-01-01T00:00:00Z'],[3,['a','<b>']],[5,null],[6,-1],[7,'live']]){
  const bad=structuredClone(doc);bad.games[0][i]=v;assert.throws(()=>validate(bad))
}
console.log('OIDC signatures, scope, expiry and payload checks passed')
