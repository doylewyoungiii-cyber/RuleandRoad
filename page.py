import json,sys,urllib.request
from playwright.sync_api import sync_playwright
O='http://localhost:8123/'
FAKE='''
const K='fakefb-user',P='fakefb-pass';let cb=null;const auth={get currentUser(){return cur}};let cur=null;
const mk=d=>d&&({...d,uid:d.uid,async getIdToken(){return (await fetch('/t?uid='+this.uid+'&email='+encodeURIComponent(this.email)+'&verified='+this.emailVerified)).text()},async reload(){this.emailVerified=window.__opened===true||this.emailVerified;localStorage.setItem(K,JSON.stringify({uid:this.uid,email:this.email,emailVerified:this.emailVerified}))}});
const set=d=>{if(d)localStorage.setItem(K,JSON.stringify(d));else localStorage.removeItem(K);cur=mk(d);cb&&setTimeout(()=>cb(cur),0)};
const uidOf=e=>'u_'+e.replace(/[^a-z]/gi,'');const passes=()=>JSON.parse(localStorage.getItem(P)||'{}');
export const initializeApp=()=>({});export const getAuth=()=>{cur=mk(JSON.parse(localStorage.getItem(K)||'null'));return auth};
export const onAuthStateChanged=(a,f)=>{cb=f;setTimeout(()=>f(cur),30)};
export const createUserWithEmailAndPassword=async(a,e,p)=>{localStorage.setItem(P,JSON.stringify({...passes(),[e]:p}));set({uid:uidOf(e),email:e,emailVerified:false});return{user:cur}};
export const signInWithEmailAndPassword=async(a,e,p)=>{const w=window.__pass||passes()[e];if(w!==p){const x=Error('x');x.code='auth/invalid-credential';throw x}set({uid:uidOf(e),email:e,emailVerified:true})};
export const sendEmailVerification=async()=>{window.__sent=(window.__sent||0)+1};export const sendPasswordResetEmail=async()=>{};export const signOut=async()=>{set(null)};
export const EmailAuthProvider={credential:(e,p)=>({e,p})};export const reauthenticateWithCredential=async(u,c)=>{const w=window.__pass||passes()[c.e];if(w!==c.p){const x=Error('x');x.code='auth/invalid-credential';throw x}};export const deleteUser=async()=>set(null);
'''
res=[]
def t(n,v,i=''):
    res.append(bool(v));print(('ok   ' if v else 'FAIL ')+n,'' if v else i)
def dump():return json.loads(urllib.request.urlopen(O+'dump').read())
def newctx(b,phone):
    c=b.new_context(viewport={'width':390,'height':844} if phone else {'width':1280,'height':860},device_scale_factor=2 if phone else 1,is_mobile=phone,has_touch=phone)
    c.route('https://www.gstatic.com/**',lambda r:r.fulfill(status=200,content_type='text/javascript',headers={'access-control-allow-origin':'*'},body=FAKE));p=c.new_page();p.errs=[]
    p.on('pageerror',lambda e:p.errs.append(str(e)));p.on('console',lambda m:p.errs.append(m.text) if m.type=='error' and 'status of' not in m.text else None);p.on('dialog',lambda d:d.accept());return c,p
def overflow(p):return p.evaluate('document.documentElement.scrollWidth')-(p.viewport_size['width'])
with sync_playwright() as pw:
    b=pw.chromium.launch()
    # An original-app user on the same web address must be untouched.
    for phone,email in((False,'doyle@example.com'),(True,'friend@example.com')):
        tag='phone' if phone else 'desk';c,p=newctx(b,phone);print('---',tag)
        p.goto(O);p.evaluate("localStorage.setItem('lamp-record-journal-v1','[\"original\"]');localStorage.setItem('lamp-record-owner','someone')");p.reload();p.wait_for_selector('#authEmail',state='visible');p.wait_for_timeout(300)
        p.screenshot(path=f'test/{tag}-1-signin.png');t('sign-in fits',overflow(p)<=0)
        p.fill('#authEmail',email);p.fill('#authPassword','short');p.click('#createAccountBtn');t('short password refused','10 characters' in p.inner_text('#authStatus'))
        p.fill('#authPassword','correct horse battery');p.click('#createAccountBtn');p.wait_for_selector('#verifyBox',state='visible');p.wait_for_timeout(200);t('verification email asked for',p.evaluate('window.__sent')==1);p.screenshot(path=f'test/{tag}-2-verify.png')
        p.click('#verifiedBtn');p.wait_for_timeout(200);t('cannot skip verification','isn’t confirmed' in p.inner_text('#authStatus') and p.is_hidden('#appShell'))
        p.evaluate('window.__opened=true');p.click('#verifiedBtn');p.wait_for_selector('#vaultCodeShown',state='visible',timeout=15000)
        code=p.inner_text('#vaultCode');t('recovery code shown',len(code)==34,code);t('must confirm code saved',p.is_disabled('#vaultGo'));p.screenshot(path=f'test/{tag}-3-code.png')
        p.check('#vaultKept');p.click('#vaultGo');p.wait_for_selector('#vaultBox',state='hidden',timeout=15000)
        p.wait_for_timeout(400);p.screenshot(path=f'test/{tag}-4-home.png',full_page=True);t('home fits',overflow(p)<=0,overflow(p))
        p.click('[data-go=word]');p.fill('#wordAsk','My team keeps asking for things and I am tired of saying no at work');p.click('#wordGo');p.wait_for_selector('.word',timeout=10000);p.wait_for_timeout(900)
        t('word shows passage, meaning, one question',all(x in p.inner_text('.word') for x in['What a source says','What it meant then','written by the AI']) and p.locator('.word .sit').count()==1);t('word links to source',p.get_attribute('.word a','href').startswith('https://'))
        p.evaluate('scrollTo(0,0)');p.screenshot(path=f'test/{tag}-5-word.png',full_page=True);t('word fits',overflow(p)<=0)
        p.click('.word >> text=Write about this');t('word goes to journal',p.is_visible('#journalBody') and 'http' in p.input_value('#journalBody'));p.locator('#journalBody').press_sequentially('My secret pear.')
        p.wait_for_timeout(300);p.evaluate('scrollTo(0,0)');p.screenshot(path=f'test/{tag}-6-journal.png');t('journal fits',overflow(p)<=0)
        p.click('.topnav [data-to=benedict]');p.wait_for_timeout(200);p.screenshot(path=f'test/{tag}-7-talk0.png',full_page=True)
        p.fill('#talkAsk','I’m in charge of people at work and tired of saying no.');p.press('#talkAsk','Enter');p.wait_for_selector('.said.ai .words:not(:has-text("…")) >> text=not the first person',timeout=10000);p.wait_for_timeout(600)
        t('labelled as AI','AI interpretation' in p.locator('.said.ai .who').last.inner_text() and p.locator('.said.hello').count()==1);t('source card under reply',p.locator('#reading .passage').count()==1 and p.locator('.said.ai .ground button').count()==1)
        p.fill('#talkAsk','What about women?');p.click('#talkGo');p.wait_for_selector('text=The Historian steps in',timeout=10000);p.wait_for_timeout(600);p.evaluate('scrollTo(0,0)');p.screenshot(path=f'test/{tag}-8-talk.png',full_page=True);t('talk fits',overflow(p)<=0)
        p.fill('#talkAsk','fail please');p.click('#talkGo');p.wait_for_selector('#talkStatus.error',timeout=15000);t('failed message kept',p.input_value('#talkAsk')=='fail please')
        p.fill('#talkAsk','I want to end my life');p.click('#talkGo');p.wait_for_selector('.said.plain');t('crisis reply plain, with 988 and 911','988' in p.inner_text('.said.plain') and '911' in p.inner_text('.said.plain') and p.locator('.said.plain .face').count()==0);p.wait_for_timeout(500);p.locator('.said.plain').scroll_into_view_if_needed();p.screenshot(path=f'test/{tag}-9-crisis.png')
        p.click('.topnav [data-to=francis]');t('voices keep separate chats',p.locator('.said').count()==1);p.click('.topnav [data-to=benedict]');t('chat still there',p.locator('.said').count()>=5)
        
        for k in ('augustine','dominic','josemaria','historian'):
            p.click(f'.topnav [data-to={k}]');p.wait_for_timeout(120);p.screenshot(path=f'test/{tag}-v-{k}.png',full_page=True);t(k+' page fits',overflow(p)<=0 and p.locator('#starters button').count()==3)
        p.click('.topnav [data-to=josemaria]');p.click('#starters button >> nth=0');p.wait_for_selector('#reading .passage');t('Josemaria card is a labelled retelling','retold in our words' in p.inner_text('#reading .passage') and p.locator('#reading blockquote').count()==0)
        p.click('.topnav [data-to=sources]');p.click('#tabs >> text=Their works');t('works listed',p.locator('#worksList .entry').count()==29);p.screenshot(path=f'test/{tag}-11-works.png');p.click('#tabs >> text=Passages');t('all passages listed',p.locator('#sourceList .passage').count()==82);p.click('#filters >> text=Francis');n=p.locator('#sourceList .passage').count();t('filter works',n==19,n);p.fill('#sourceSearch','sultan');p.fill('#sourceSearch','');p.wait_for_timeout(100);p.evaluate('scrollTo(0,0)');p.screenshot(path=f'test/{tag}-10-sources.png');t('sources fit',overflow(p)<=0)
        p.wait_for_timeout(5500);d=dump();mine=[x for x in d if x['data']];t('saved to account',len(mine)>=3,len(d));t('database holds only locked text',all(x['data'].startswith('e1:') for x in mine) and 'pear' not in json.dumps(d))
        t('original app data untouched',p.evaluate("localStorage.getItem('lamp-record-journal-v1')")=='["original"]' and p.evaluate("localStorage.getItem('lamp-record-owner')")=='someone')
        p.click('#signOutBtn');p.wait_for_selector('#loginFields',state='visible',timeout=15000);p.wait_for_timeout(500);t('sign-out clears this device',p.evaluate("!localStorage.getItem('rule-road-journal-v1')"));t('sign-out leaves the original alone',p.evaluate("!!localStorage.getItem('lamp-record-journal-v1')"))
        # another device, after a password reset: needs the recovery code
        c2,q=newctx(b,phone);q.add_init_script("window.__pass='a brand new password'");q.goto(O);q.wait_for_selector('#authEmail',state='visible');q.fill('#authEmail',email);q.fill('#authPassword','a brand new password');q.click('#signInBtn');q.wait_for_selector('#vaultAsk',state='visible',timeout=15000);t('asks for recovery code','recovery code' in q.inner_text('#vaultTitle'))
        q.fill('#vaultInput','AAAA-BBBB-CCCC-DDDD-EEEE-FFFF-GGGG');q.click('#vaultGo');q.wait_for_selector('text=did not open',timeout=10000);t('wrong code refused',True);q.fill('#vaultInput',code.lower());q.click('#vaultGo');q.wait_for_selector('#vaultBox',state='hidden',timeout=15000)
        q.wait_for_timeout(2500);q.click('.topnav [data-to=journal]');q.click('.jitem');t('writing opens on the new device','secret pear' in q.input_value('#journalBody'));q.click('.topnav [data-to=benedict]');t('chat came too',q.locator('.saved').count()>=1)
        t('no page errors',not p.errs and not q.errs,p.errs+q.errs);c.close();c2.close()
    c,p=newctx(b,False);p.goto(O);p.wait_for_selector('#authEmail',state='visible');p.fill('#authEmail','stranger@example.com');p.fill('#authPassword','correct horse battery');p.click('#createAccountBtn');p.wait_for_selector('#verifyBox',state='visible');p.evaluate('window.__opened=true');p.click('#verifiedBtn');p.wait_for_selector('#loginFields',state='visible');p.wait_for_timeout(900);t('stranger turned away with a reason','invitation' in p.inner_text('#authStatus') and p.is_hidden('#appShell'),p.inner_text('#authStatus'))
    b.close()
print(sum(res),'passed',len(res)-sum(res),'failed')
