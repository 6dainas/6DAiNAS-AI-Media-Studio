// Drives the caption workspace in real Chromium with synthetic media made by the CLI.
const assert=require("node:assert/strict"),fs=require("node:fs"),os=require("node:os"),path=require("node:path");
const {execFileSync}=require("node:child_process"),{pathToFileURL}=require("node:url");
const {chromium}=require("playwright");
const root=path.join(__dirname,"..");
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),"media-e2e-")),at=n=>path.join(tmp,n);
const ffmpeg=(...a)=>execFileSync("ffmpeg",["-v","error",...a]);
const TAMIL="வணக்கம், ஸ்ரீ கொண்டாட்டம்";
const SRT=`1\n00:00:00,000 --> 00:00:01,900\n${TAMIL}\n\n2\n00:00:02,000 --> 00:00:03,900\nWelcome & enjoy\n`;

async function main(){
  ffmpeg("-f","lavfi","-i","sine=duration=4",at("a.wav"));
  ffmpeg("-f","lavfi","-i","testsrc=s=800x600","-frames:v","1",at("p.png"));
  fs.writeFileSync(at("good.srt"),SRT);
  fs.writeFileSync(at("latin1.srt"),Buffer.from("1\n00:00:00,000 --> 00:00:01,000\ncaf\xe9\n","latin1"));
  fs.writeFileSync(at("big.srt"),"x".repeat(1024*1024+1));
  fs.writeFileSync(at("bad.mp4"),"not a video");
  const browser=await chromium.launch();
  try{
    for(const [fmt,size] of [["9:16",[1080,1920]],["16:9",[1920,1080]]]){
      const video=at(fmt.replace(":","x")+".mp4");
      execFileSync("python3",["studio.py","render","--visual",at("p.png"),"--audio",at("a.wav"),"--output",video,"--format",fmt,"--subtitles",at("good.srt")],{cwd:root});
      const page=await browser.newPage(),problems=[];
      page.on("pageerror",e=>problems.push(e.message));
      page.on("console",m=>{if(m.type()==="error")problems.push(m.text());});
      const status=re=>page.waitForFunction(([s,f])=>new RegExp(s,f).test(document.getElementById("status").textContent),[re.source,re.flags],{timeout:15000}).catch(async()=>{throw Error(`expected ${re}, page shows: ${await page.textContent("#status")}`);});
      // Go through the real file picker, as a click on the input would.
      const choose=async(input,file)=>{const [picker]=await Promise.all([page.waitForEvent("filechooser"),page.click(input)]);await picker.setFiles(file);};
      const canSave=()=>page.isEnabled("#save");
      const approve=async()=>{await page.click("#validate");await status(/passed technical/);await page.check("#review");assert.equal(await canSave(),true);};
      await page.goto(pathToFileURL(path.join(root,"web/index.html")).href);

      // Load, check, play: both cues must become active over the decoded video.
      await choose("#videoFile",video);await status(/Video loaded/);
      assert.deepEqual(await page.evaluate(()=>[video.videoWidth,video.videoHeight]),size);
      await choose("#srtFile",at("good.srt"));await status(/Draft loaded/);
      await page.click("#validate");await status(/^2 cues passed/);
      assert.equal(await canSave(),false,"export needs the editorial review tick");
      for(const [t,text] of [[1,TAMIL],[3,"Welcome & enjoy"]]){
        await page.evaluate(t=>{video.currentTime=t;},t);
        await page.waitForFunction(text=>{const c=video.textTracks[0].activeCues;return c?.length===1&&c[0].getCueAsHTML().textContent===text;},text,{timeout:15000});
      }
      await page.evaluate(()=>{video.muted=true;video.currentTime=0;return video.play();});
      await page.waitForFunction(()=>video.currentTime>0.3&&video.getVideoPlaybackQuality().totalVideoFrames>0,null,{timeout:15000});
      await page.evaluate(()=>video.pause());

      // The exported file must be the reviewed text, byte for byte.
      await page.check("#review");
      const [download]=await Promise.all([page.waitForEvent("download"),page.click("#save")]);
      await download.saveAs(at("out.srt"));
      assert.equal(fs.readFileSync(at("out.srt"),"utf8"),SRT);

      // Anything that changes the inputs must withdraw the approval.
      await page.locator("#captions").press("End");await page.keyboard.type("x");
      await status(/require a new check/);assert.equal(await canSave(),false);
      await choose("#srtFile",at("good.srt"));await status(/Draft loaded/);await approve();
      await choose("#srtFile",at("big.srt"));await status(/below 1 MiB/);assert.equal(await canSave(),false,"rejected large SRT");
      await approve();
      await choose("#srtFile",at("latin1.srt"));await status(/not valid UTF-8/);assert.equal(await canSave(),false,"rejected non-UTF-8 SRT");
      assert.equal(await page.inputValue("#captions"),SRT,"a rejected file must not replace the captions");
      await approve();
      await choose("#videoFile",at("bad.mp4"));await status(/Cannot play/);assert.equal(await canSave(),false);
      await page.click("#clear");await status(/Session cleared/);
      assert.equal(await page.inputValue("#captions"),"");assert.equal(await page.locator("track").count(),0);
      assert.deepEqual(problems,[]);
      await page.close();
      console.log(fmt+" browser workspace checks: passed ("+browser.version()+", synthetic media).");
    }
  }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>fs.rmSync(tmp,{recursive:true,force:true}));
