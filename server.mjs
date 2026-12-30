import http from 'node:http';import fs from 'node:fs';import W from './w.mjs';import {env,token} from './harness.mjs';
const PORT=8123,O='http://localhost:'+PORT,users={};
const ai=async(m,o)=>{const sys=o.messages[0].content,q=o.messages.at(-1).content;await new Promise(r=>setTimeout(r,250));if(sys.includes('safety classifier'))return{response:'{"risk":"NO"}'};
 if(/fail please/.test(q))throw Error('down');
 if(sys.includes('PICK:')){const id=sys.match(/\n((?:BEN|FRA|DOM|AUG|JOS)-[A-Z]+) \|/)[1];return{response:'PICK: '+id+'\nQUESTION: What would it cost you to say one kind sentence before the meeting starts?'};}
 if(sys.includes('present-day historian. The reader'))return{response:'Benedict’s Rule was written for men, and it says little about women.\n\n**Scholars think** women’s houses adapted it freely. **The Church later taught** by example more than by rule, as whole communities of women took it up.'};
 const id=(sys.match(/- ((?:BEN|FRA|DOM|AUG|JOS)-[A-Z]+) \|/)||[])[1];
 return{response:'You are not the first person to run out of kind ways to say no. In my house the man with the keys to the food heard “I need” from dawn to dark, and most days the honest answer was no.\n\nSo I asked one thing of him. If the shelf is empty, let the answer still have something in it. Whose name could you use tomorrow when you turn them down?'+(id?'\n@@SOURCE '+id:'')};};
const E=env(ai,{ALLOWED_ORIGIN:O});
http.createServer(async(q,s)=>{const u=new URL(q.url,O);const chunks=[];for await(const c of q)chunks.push(c);const body=Buffer.concat(chunks);
 if(u.pathname==='/t'){s.end(token(Object.fromEntries([...u.searchParams].map(([k,v])=>[k,k==='verified'?v==='true':v]))));return;}
 if(u.pathname==='/dump'){s.end(JSON.stringify(E.RESOURCE_DB.db.prepare('select id,deleted,data from study_items').all()));return;}
 if(u.pathname.startsWith('/api')){const r=await W.fetch(new Request(O+(u.pathname.slice(4)||'/'),{method:q.method,headers:q.headers,body:q.method==='POST'?body:undefined}),E);s.writeHead(r.status,Object.fromEntries(r.headers));s.end(Buffer.from(await r.arrayBuffer()));return;}
 if(u.pathname==='/config.js'){s.setHeader('content-type','text/javascript');s.end(`const workerUrl="${O}/api";const firebaseConfig={apiKey:"k",projectId:"rule-test"};`);return;}
 const f='out'+(u.pathname==='/'?'/index.html':u.pathname);if(!fs.existsSync(f)){s.writeHead(404);s.end();return;}s.setHeader('content-type',f.endsWith('html')?'text/html':f.endsWith('js')?'text/javascript':f.endsWith('png')?'image/png':'application/json');s.end(fs.readFileSync(f));
}).listen(PORT);
