import json,re
I=open('/home/claude/orig/src/index.html').read().split('\n')
def cut(a,b):return '\n'.join(I[a-1:b])
def find(start,frm=0):
    for i in range(frm,len(I)):
        if I[i].startswith(start):return i+1
    raise Exception(start)
def line(start):return I[find(start)-1]
def fn(start,end='}'):
    a=find(start);b=find(end,a);return cut(a,b)
def rep(s,a,b):
    assert a in s,('missing',a[:90]);return s.replace(a,b)
P=open('src/page.html').read();LIB,FUR,WRK=json.load(open('src/lib.json'))
helpers='\n'.join([line('function giveFile'),fn('async function callWorker'),line('function sendableHistory'),line('function safeLoad'),line('const onPhone'),line('function sendOnReturn'),line('const localDay'),line('const makeId')])
a=find('function normalizeAssistantText');b=find('function addBubble')
fmt='\n'.join(x for x in I[a-1:b-1] if not x.startswith('const GROUNDING'))
fmt=re.sub(r'^const GROUNDING=.*?;$','',fmt,flags=re.M)
chats='\n'.join([line('const CHATS_KEY'),line('const currentChat'),line('const allChats'),line('function writeChats'),line('function chatTitle'),fn('function saveChat'),line('const SAVE_FAILED'),line('const shortDate'),
"""function renderSaved(kind){
  const box=$(kind==='word'?'wordSaved':'talkSaved');if(kind!=='word'&&kind!==voice)return;box.replaceChildren();
  const list=allChats().filter(c=>c.kind===kind).sort((a,b)=>b.updated-a.updated);
  if(!list.length){box.append(el('p','small',kind==='word'?'None yet. Each one is saved here, locked, when it arrives.':'None yet. Conversations save by themselves.'));return;}
  list.forEach(c=>{const row=el('div','saved'),open=el('button',c.id===currentChat[kind]?'cur':'',c.title);open.type='button';open.append(el('span','',shortDate(c.updated)+(c.id===currentChat[kind]?' · open now':'')));open.onclick=()=>{openChat(kind,c.id);if(kind==='word')$('wordOut').scrollIntoView({block:'start'});else if(onPhone())$('chat').scrollIntoView({block:'start'});};const del=el('button','del','Delete');del.type='button';del.setAttribute('aria-label','Delete: '+c.title);del.onclick=()=>{if(chatUI[kind].busy()||!confirm('Delete this? It cannot be undone.'))return;writeChats(allChats().filter(x=>x.id!==c.id));if(currentChat[kind]===c.id)startFresh(kind);else renderSaved(kind);};row.append(open,del);box.append(row);});
}""",line('function openChat'),line('function startFresh')])
j1=find('const JOURNAL_KEY');j2=find('openEntry(null);')
jr=cut(j1,j2);jr=rep(jr,",NOTES_KEY='lds-answer-personal-notes-v1'",'');jr='\n'.join(x for x in jr.split('\n') if not x.startswith('try{const old=localStorage') and not x.startswith('const localDay'))
jr=rep(jr,"'journal-item'","'jitem'")
priv=cut(1185,1217);vault=cut(1226,1315);sync=cut(1316,find('<script type="module">')-1);mod=cut(find('<script type="module">'),len(I)).split('</script>')[0]+'</script>'
priv=re.sub(r"const names=\{.*?\};","const names=KIND_NAMES;",priv,flags=re.S)
priv=rep(priv,"' Lesson discussions are not included.'" if "' Lesson discussions are not included.'" in priv else " Lesson discussions are not included.","")
priv=rep(priv,"!document.getElementById('appShell').offsetParent&&!document.querySelector('.topnav').offsetParent","document.getElementById('appShell').classList.contains('hidden')")
priv=rep(priv,'Erase all your saved chats, journal entries, and lesson progress','Erase all your saved conversations and journal entries')
vault=rep(vault,'Your chats, journal, and lessons are now locked','Your conversations and journal are now locked')
sync=rep(sync,"b.className='primary'","b.className='btn'")
mod=rep(mod,'sendPasswordResetEmail, signOut','sendPasswordResetEmail, sendEmailVerification, signOut')
mod=re.sub(r'import \{ initializeAppCheck.*?\n','',mod)
mod=re.sub(r'const firebaseConfig = \{.*?\n\};\n','',mod,flags=re.S)
x=mod.index(' // App Check adds');y=mod.index(' auth=getAuth(app);');mod=mod[:x]+mod[y:]
mod=rep(mod,'try{\n const app=initializeApp(firebaseConfig);',"try{\n if(typeof firebaseConfig==='undefined'||!WORKER_URL.startsWith('https://')&&!WORKER_URL.startsWith('http://localhost')||/PASTE/.test(firebaseConfig.apiKey))throw Error('setup');\n const app=initializeApp(firebaseConfig);")
mod=rep(mod,'status("Firebase sign-in could not start. Please reload or contact the site administrator.",true);','status(error.message==="setup"?"This app isn’t connected yet. Finish filling in config.js, then reload.":"Sign-in could not start. Please reload, or tell the person who shared this app.",true);')
mod=re.sub(r'const STUDY_KEYS=\[.*?\];','const STUDY_KEYS=["rule-road-sync-v1","rule-road-chats-v1","rule-road-journal-v1","rule-road-courses-v1"];',mod)
mod=rep(mod,'authStatus.className="login-status"+(error?" login-error":"")','authStatus.className="status"+(error?" error":"")')
mod=rep(mod,'"auth/weak-password":"Choose a stronger password with at least 6 characters."','"auth/weak-password":"Choose a stronger password, with at least 10 characters."')
mod=rep(mod,'Email/password sign-in is not enabled in Firebase.','Email sign-in is not turned on in Firebase yet.')
mod=rep(mod,'try{await createUserWithEmailAndPassword(auth,email,passwordField.value);passwordField.value="";}','try{const made=await createUserWithEmailAndPassword(auth,email,passwordField.value);passwordField.value="";await sendEmailVerification(made.user).catch(error=>console.error(error));}')
# the way in
a=mod.index("  if(user){const held=heldPassword;");b=mod.index(' });\n}\n</script>')
mod=mod[:a]+'''  if(user){enter(user);return;}
  loginScreen.classList.remove("hidden");appShell.classList.add("hidden");showFields();
  const why=sessionStorage.getItem("rule-road-why");sessionStorage.removeItem("rule-road-why");status(why||"Sign in, or create your account.",Boolean(why));
'''+mod[b:]
mod=rep(mod,'if(auth){\n let shownUid=null;','''const verifyBox=document.getElementById("verifyBox"),loginFields=document.getElementById("loginFields");
const showFields=()=>{verifyBox.classList.add("hidden");loginFields.classList.remove("hidden");};
function askToVerify(user){loginScreen.classList.remove("hidden");appShell.classList.add("hidden");loginFields.classList.add("hidden");verifyBox.classList.remove("hidden");document.getElementById("verifyEmail").textContent=user.email;status("");}
// Opens the app once the email is confirmed and approved. The Worker checks both again on every request.
async function enter(user){
 if(!user.emailVerified){askToVerify(user);return;}
 status("Opening your study…");
 for(const fresh of [false,true]){
  try{
   const r=await fetch(WORKER_URL+"/account/check",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({idToken:await user.getIdToken(fresh)})});
   if(r.ok)break;const d=await r.json().catch(()=>({}));
   if(d.code==="not_invited"){sessionStorage.setItem("rule-road-why",d.error);await vault.forget();await signOut(auth);return;}
   if(d.code!=="verify_email"&&d.code!=="sign_in")break;
   if(fresh&&d.code==="verify_email"){askToVerify(user);return;}
  }catch(error){console.error(error);break;}
 }
 const held=heldPassword;heldPassword=null;
 accountSync.begin(force=>auth.currentUser?auth.currentUser.getIdToken(Boolean(force)):Promise.resolve(null),user.uid,held,{
  checkPassword:async password=>{try{await reauthenticateWithCredential(auth.currentUser,EmailAuthProvider.credential(auth.currentUser.email,password));return"";}catch(error){return error?.code==="auth/wrong-password"||error?.code==="auth/invalid-credential"?"That password is not right.":friendly(error);}},
  signOut:()=>signOut(auth).catch(()=>location.reload())
 });
 verifyBox.classList.add("hidden");loginScreen.classList.add("hidden");appShell.classList.remove("hidden");status("");
}
document.getElementById("verifiedBtn").onclick=async()=>{status("Checking…");try{await auth.currentUser.reload();if(auth.currentUser.emailVerified)await enter(auth.currentUser);else status("That address isn’t confirmed yet. Open the link in the email, then try again.",true);}catch(error){status(friendly(error),true);}};
document.getElementById("resendBtn").onclick=async()=>{try{await sendEmailVerification(auth.currentUser);status("Sent. It can take a minute or two to arrive.");}catch(error){status(friendly(error),true);}};
document.getElementById("verifyOut").onclick=()=>signOut(auth).catch(()=>location.reload());
if(auth){
 let shownUid=null;''')
mod=rep(mod,'deleteLampAccount','deleteMyAccount');priv=rep(priv,'deleteLampAccount','deleteMyAccount')
P=P.replace('/*LIB*/',json.dumps(LIB,ensure_ascii=False).replace('</','<\\/')).replace('/*FUR*/',json.dumps(FUR,ensure_ascii=False)).replace('/*WRK*/',json.dumps(WRK,ensure_ascii=False)).replace('/*ART*/',open('src/art.js').read()).replace('/*HELPERS*/',helpers).replace('/*FORMAT*/',fmt).replace('/*CHATS*/',chats).replace('/*JOURNAL*/',jr).replace('/*TAIL*/',priv+'\n'+vault+'\n'+sync+'\n'+mod)
for x,y in [('lamp-record-saved-chats-v1','rule-road-chats-v1'),('lamp-record-sync-v2','rule-road-sync-v1'),('lamp-record-','rule-road-'),('lamp-record','rule-road'),('lamp-and-record','rule-and-road'),('THE LAMP AND THE RECORD','THE RULE AND THE ROAD'),('The Lamp and the Record','The Rule and the Road')]:P=P.replace(x,y)
left=re.findall(r'.{30}(?:[Ll]amp and|lamp-|lds-|latter-day|Bishop|bishop|[Ll]esson).{40}',P)
open('out/index.html','w').write(P)
print(len(P));print('\n'.join(left))
