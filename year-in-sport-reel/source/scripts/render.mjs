#!/usr/bin/env node
// render.mjs page.html out.mp4 [--check sheet.jpg] | render.mjs page.html --check sheet.jpg
// Draws every frame in headless Chrome and encodes with ffmpeg. --check makes a sheet of 10 stills.
// Needs Node 22+, ffmpeg and Chrome/Chromium/Edge (set CHROME=/path/to/binary if it is not found).
import {spawn,spawnSync} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {pathToFileURL} from 'node:url';
const a=process.argv.slice(2),ci=a.indexOf('--check'),sheet=ci>=0?a.splice(ci,2)[1]:null,[html,out]=a,FPS=30;
const die=m=>{console.error(m);process.exit(1)};
if(!html||(!out&&!sheet))die('usage: render.mjs page.html [out.mp4] [--check sheet.jpg]');
if(!fs.existsSync(html))die('File not found: '+html);
if(typeof WebSocket==='undefined')die('Node 22 or newer is required.');
if(spawnSync('ffmpeg',['-version']).status!==0)die('ffmpeg was not found.');
function chrome(){const h=os.homedir(),c=[process.env.CHROME];
 for(const r of [h+'/Library/Caches/ms-playwright',h+'/.cache/ms-playwright',(process.env.LOCALAPPDATA||h)+'/ms-playwright',process.env.PLAYWRIGHT_BROWSERS_PATH])if(r&&fs.existsSync(r))
  for(const d of fs.readdirSync(r).filter(d=>d.startsWith('chromium')).sort().reverse())for(const s of fs.readdirSync(path.join(r,d)))for(const b of ['chrome-headless-shell','headless_shell','chrome','chrome.exe','chrome-headless-shell.exe'])c.push(path.join(r,d,s,b));
 c.push('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/Applications/Chromium.app/Contents/MacOS/Chromium','/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge','/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe');
 return c.find(f=>f&&fs.existsSync(f)&&fs.statSync(f).isFile())||die('No Chrome found. Set CHROME=/path/to/chrome.')}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'reel-')),prof=path.join(tmp,'profile'),fr=path.join(tmp,'frames');fs.mkdirSync(fr);
const p=spawn(chrome(),['--headless','--remote-debugging-port=0','--user-data-dir='+prof,'--no-first-run','--hide-scrollbars','about:blank'],{stdio:'ignore'});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
try{
 let port;for(let i=0;i<100&&!port;i++){await wait(150);try{port=fs.readFileSync(path.join(prof,'DevToolsActivePort'),'utf8').split('\n')[0]}catch{}}
 if(!port)throw Error('Chrome did not start.');
 const url=pathToFileURL(path.resolve(html)).href+'#render';
 async function open(){const tab=await(await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent(url)}`,{method:'PUT'})).json(),ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let id=0;const cb={};ws.onmessage=m=>{m=JSON.parse(m.data);cb[m.id]?.(m);delete cb[m.id]};
  const ev=e=>new Promise((r,j)=>{cb[++id]=m=>m.error||m.result.exceptionDetails?j(Error(JSON.stringify(m).slice(0,600))):r(m.result.result.value);ws.send(JSON.stringify({id,method:'Runtime.evaluate',params:{expression:e,awaitPromise:true,returnByValue:true}}))});
  for(let i=0;i<100;i++){if(await ev("document.readyState==='complete'&&typeof DUR==='number'"))break;await wait(100)}
  await ev('ready.then(()=>1)');return ev}
 const shot=async(ev,t,f)=>fs.writeFileSync(f,Buffer.from((await ev(`render(${t});c.toDataURL('image/jpeg',.96)`)).split(',')[1],'base64'));
 const ff=(...x)=>{const r=spawnSync('ffmpeg',['-v','error','-y',...x],{stdio:'inherit'});if(r.status!==0)throw Error('ffmpeg failed')};
 const ev=await open(),dur=await ev('DUR');
 if(sheet){for(let i=0;i<10;i++)await shot(ev,[0,1.5/dur,2.3/dur,.13,.25,.4,.55,.7,.85,1][i]*dur,path.join(tmp,`s${i}.jpg`));
  ff('-i',path.join(tmp,'s%d.jpg'),'-vf','scale=400:-1,tile=5x2:padding=4','-frames:v','1',path.resolve(sheet));console.log('check sheet:',sheet)}
 if(out){const total=Math.round(dur*FPS),N=Math.max(2,Math.min(6,os.cpus().length-2)),tabs=[ev,...await Promise.all(Array.from({length:N-1},open))];
  await Promise.all(tabs.map(async(e,w)=>{for(let i=w;i<total;i+=N)await shot(e,i/FPS,path.join(fr,String(i).padStart(5,'0')+'.jpg'))}));
  ff('-framerate',String(FPS),'-i',path.join(fr,'%05d.jpg'),'-vf','scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+lanczos,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','fast','-movflags','+faststart',path.resolve(out));
  console.log(`${out}: ${total} frames, ${dur.toFixed(1)} s`)}
}finally{p.kill();await wait(400);fs.rmSync(tmp,{recursive:true,force:true,maxRetries:5,retryDelay:200})}
