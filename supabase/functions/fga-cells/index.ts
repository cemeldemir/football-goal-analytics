import {createRemoteJWKSet,jwtVerify} from 'npm:jose@6.1.3'
import postgres from 'npm:postgres@3.4.7'
import {issuer,endpoint,assert,authenticate,validate} from './guard.js'
import {revision} from './pin.js'

const keys=createRemoteJWKSet(new URL(issuer+'/.well-known/jwks'))
const reply=(status:number)=>new Response(null,{status,headers:{'Cache-Control':'no-store'}})
Deno.serve(async req=>{
  let failure=401
  try {
    const auth=req.headers.get('authorization')||''
    assert(req.method==='POST' && /^Bearer [\w.-]{80,12000}$/.test(auth))
    assert(req.headers.get('content-type')==='application/json')
    const size=Number(req.headers.get('content-length'))
    assert(size>0 && size<=300000)
    const bytes=await req.arrayBuffer()
    assert(bytes.byteLength===size)
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
      b=>b.toString(16).padStart(2,'0')).join('')
    const p=await authenticate(jwtVerify,keys,auth.slice(7),digest,revision)
    failure=422
    const body=new TextDecoder('utf-8',{fatal:true}).decode(bytes)
    const probe=body==='{}'
    if (!probe) validate(JSON.parse(body))
    failure=503
    assert(Deno.env.get('SUPABASE_URL')===new URL(endpoint).origin)
    const sql=postgres(Deno.env.get('SUPABASE_DB_URL')!,{
      max:1,prepare:false,connect_timeout:8,onnotice:()=>{}
    })
    try {
      await sql.begin(async tx=>{
        await tx`set local role fga_import`
        await tx`set local statement_timeout='22s'`
        if(probe){
          const [check]=await tx`select current_user as writer, jsonb_typeof(${body}::text::jsonb) as kind,
             has_function_privilege(current_user,'fga_core.load_cell(text,text,text,text,jsonb)','EXECUTE') as allowed`
          assert(check.writer==='fga_import' && check.kind==='object' && check.allowed)
          return
        }
        const [r]=await tx`select fga_core.load_cell(${p.jti},${p.run_id},${revision},${digest},${body}::text::jsonb) as n`
        assert(Number.isInteger(r.n) && r.n>=0 && r.n<=900)
      })
    } catch(e) {
      if((e as {code?:string}).code==='23505') return reply(409)
      throw e
    } finally { await sql.end({timeout:1}) }
    return reply(probe?204:201)
  } catch { return reply(failure) }
})
