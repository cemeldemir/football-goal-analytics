import {SignJWT,generateKeyPair,jwtVerify} from 'jose'
import {authenticate,validate,issuer,endpoint,repo,ref,workflow} from '../supabase/functions/fga-panel/guard.js'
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
const rows=Array.from({length:100},(_,i)=>[String(i),new Date().toISOString(),0,1,0,2,0,1,"PPPM",false])
validate(rows)
assert.throws(()=>validate(rows.slice(1)))
for(const [i,v] of [[0,'1'],[1,'bad'],[2,null],[3,-1],[6,2],[7,1.2]]){
  const bad=structuredClone(rows);bad[0][i]=v;assert.throws(()=>validate(bad))
}
console.log('Sample identity, pin and payload tests passed')
