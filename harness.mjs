// Real Worker code, a real SQL database, real signed tokens, and a stand-in for the AI.
import {DatabaseSync} from 'node:sqlite';
import crypto from 'node:crypto';
export const {publicKey,privateKey}=crypto.generateKeyPairSync('rsa',{modulusLength:2048});
const realFetch=globalThis.fetch;
globalThis.fetch=async(u,o)=>String(u).includes('securetoken@system')?new Response(JSON.stringify({keys:[{...publicKey.export({format:'jwk'}),kid:'k1',alg:'RS256',use:'sig'}]})):realFetch(u,o);
const u64=x=>Buffer.from(x).toString('base64url');
export function token({uid='u1',email='doyle@example.com',verified=true,aud='rule-test',exp=3600}={}){
 const now=Math.floor(Date.now()/1000),h=u64(JSON.stringify({alg:'RS256',kid:'k1'})),p=u64(JSON.stringify({aud,iss:'https://securetoken.google.com/'+aud,sub:uid,email,email_verified:verified,iat:now-5,exp:now+exp}));
 return h+'.'+p+'.'+crypto.sign('RSA-SHA256',Buffer.from(h+'.'+p),privateKey).toString('base64url');
}
let made=0;
export function d1(){const db=new DatabaseSync(':memory:');
 if(made++)db.exec("CREATE TABLE study_items (uid TEXT NOT NULL, id TEXT NOT NULL, seq INTEGER NOT NULL, deleted INTEGER NOT NULL DEFAULT 0, data TEXT NOT NULL DEFAULT '', PRIMARY KEY (uid, id));CREATE TABLE account_keys (uid TEXT PRIMARY KEY, seq INTEGER NOT NULL, data TEXT NOT NULL);CREATE TABLE ai_usage (uid TEXT NOT NULL, day TEXT NOT NULL, used INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (uid, day))"); // the first one is left empty, so the Worker has to build it
 const stmt=(sql,args=[])=>({bind:(...a)=>stmt(sql,a),_run(){const named=/\?\d/.test(sql);const s=db.prepare(sql);const n=named?Math.max(...[...sql.matchAll(/\?(\d+)/g)].map(m=>+m[1])):0;const list=args.slice(0,n);return /^\s*(select|insert.*returning)/is.test(sql)?{results:s.all(...list)}:(s.run(...list),{results:[]});},async all(){return this._run();},async first(){return this._run().results[0]||null;},async run(){return this._run();}});
 return{prepare:s=>stmt(s),async batch(l){db.exec('BEGIN');try{const r=l.map(x=>x._run());db.exec('COMMIT');return r;}catch(e){db.exec('ROLLBACK');throw e;}},db};}
export const ORIGIN='https://doylewyoungiii-cyber.github.io';
export const env=(ai,x={})=>({AI:{run:ai},RESOURCE_DB:d1(),ALLOWED_ORIGIN:ORIGIN,FIREBASE_PROJECT_ID:'rule-test',ALLOWED_EMAILS:'doyle@example.com, friend@example.com',...x});
