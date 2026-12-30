const {chromium}=require('playwright');
(async()=>{const [html,out,fps,dur]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+html);await p.waitForTimeout(800);
const N=Math.round(fps*dur);
for(let i=0;i<N;i++){const t=i*1000/fps;
 await p.evaluate(t=>{document.getAnimations().forEach(a=>{a.pause();a.currentTime=t;});},t);
 await p.screenshot({path:`${out}/f${String(i+1).padStart(4,'0')}.jpg`,type:'jpeg',quality:93});}
await b.close();})();
