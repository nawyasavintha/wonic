const {chromium}=require('playwright');
(async()=>{const [html,out,t]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+html);await p.waitForTimeout(700);await p.evaluate(t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t}),Number(t)*1000);
await p.screenshot({path:out});await b.close();})();
