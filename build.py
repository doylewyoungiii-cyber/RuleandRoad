import re,json,subprocess
W=open('/mnt/user-data/uploads/598f4625-attachment.txt').read().split('\n')
def cut(a,b):return '\n'.join(W[a-1:b])
def rep(s,a,b,n=1):
    assert s.count(a)>=1,('missing',a[:80]);return s.replace(a,b) if n==0 else s.replace(a,b,n)
lib=subprocess.check_output(['node','-e',"import('/home/claude/rr/src/library.mjs').then(m=>process.stdout.write(JSON.stringify([m.LIBRARY,m.FURTHER,m.WORKS])))"],text=True)
LIB,FUR,WRK=json.loads(lib)
one='const LIBRARY=[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in LIB)+'\n];\n// What each person wrote, and the main books about them.\nconst WORKS=[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in WRK)+'\n];'
c=[]
c.append(cut(411,428))
auth=cut(429,461)
auth=rep(auth,'const PROJECT_ID="latter-day-answers";\n','')
auth=rep(auth,'const project=env.FIREBASE_PROJECT_ID||PROJECT_ID,now','const project=String(env.FIREBASE_PROJECT_ID||"").trim(),now')
auth=rep(auth,'if(head?.alg','if(!project)return null;\nif(head?.alg')
auth=rep(auth,'// Returns the account id, or null','// Returns the account id and email, or null')
auth=rep(auth,'?claims.sub:null;','?{uid:claims.sub,email:String(claims.email||"").trim().toLowerCase(),verified:claims.email_verified===true}:null;')
auth+='''
// ---- Who may use the app. Only approved emails, and only after the person proves the address is theirs.
const approvedEmails=env=>new Set(String(env.ALLOWED_EMAILS||"").toLowerCase().split(/[\\s,;]+/).filter(x=>x.includes("@")));
async function letIn(token,env,origin){
let who;
try{who=await whoIsAsking(token,env);}catch(e){console.error("sign_in_check_error",String(e?.message||e).slice(0,120));return {refuse:json({error:"Your sign-in could not be checked. Please try again."},503,origin)};}
if(!who)return {refuse:json({error:SIGN_IN_AGAIN,code:"sign_in"},401,origin)};
if(!approvedEmails(env).has(who.email))return {refuse:json({error:"This app is by invitation. Ask the person who shared it to add your email address, then try again.",code:"not_invited"},403,origin)};
if(!who.verified)return {refuse:json({error:"Please confirm your email address first.",code:"verify_email"},403,origin)};
return {uid:who.uid};
}'''
c.append(auth)
sync=cut(462,519)
a=sync.index('let uid;\ntry{uid=');b=sync.index('const db=env.RESOURCE_DB;')
sync=sync[:a]+'const gate=await letIn(body.idToken,env,origin);\nif(gate.refuse)return gate.refuse;\nconst uid=gate.uid;\nif(path==="/account/check")return json({ok:true},200,origin);\n'+sync[b:]
c.append(sync)
c.append(cut(520,530))
c.append('''// A second, short-term limit, so that nothing can run up the AI bill in a burst.
async function withinMinuteLimit(uid,env){
try{
await readyTables(env.RESOURCE_DB);
const minute="m"+new Date().toISOString().slice(0,16);
const row=await env.RESOURCE_DB.prepare("INSERT INTO ai_usage (uid,day,used) VALUES (?1,?2,1) ON CONFLICT(uid,day) DO UPDATE SET used=used+1 RETURNING used").bind(uid,minute).first();
if(Number(row?.used)===1)await env.RESOURCE_DB.prepare("DELETE FROM ai_usage WHERE uid=?1 AND day LIKE 'm%' AND day<>?2").bind(uid,minute).run();
return Number(row?.used||0)<=8;
}catch(e){console.error("minute_limit_error",String(e?.message||e).slice(0,160));return true;}
}''')
crisis=cut(536,572)
crisis=rep(crisis,'/\\bend(?:ing)?\\s+it\\s+all\\b/','/\\bend(?:ing)?\\s+it\\s+all\\b/,\n/\\bkms\\b/')
crisis=rep(crisis,'/\\boverdose\\b/','/\\boverdose\\b/,/\\b(?:punish|whip|flog|scourge|burn|starve)(?:ing)?\\s+my\\s?self\\b/,/\\bburden (?:to|on) (?:everyone|my family|them|others)\\b/')
crisis=rep(crisis,'academic, historical, doctrinal, or literary questions','academic, historical, religious, or literary questions (including questions about fasting, martyrs or death in history)')
c.append(crisis)
c.append(cut(728,742))
c.append(cut(772,792))
c.append(cut(885,888).replace('''const history=Array.isArray(body.history)?body.history:Array.isArray(body.assignmentHistory)?body.assignmentHistory:[];''','const history=Array.isArray(body.history)?body.history:[];'))
c.append(cut(890,890))
w=open('src/worker-new.mjs').read()
w=rep(w,'/*LIBRARY*/','// ---- Passages. Each was checked word for word against the linked page. "then" and "ask" are written for this app.\n'+one)
w=rep(w,'/*CARRIED*/','\n'.join(c))
for bad in ['atter-day answ','lamp','Lamp','bishop','Bishop AI','churchofjesus','LDS','Restoration']:
    assert bad not in re.sub(r'const LIBRARY=\[.*?\n\];','',w,flags=re.S) or bad=='bishop',bad
open('out/worker.js','w').write(w)
json.dump([LIB,FUR,WRK],open('src/lib.json','w'),ensure_ascii=False)
print('worker',len(w))
