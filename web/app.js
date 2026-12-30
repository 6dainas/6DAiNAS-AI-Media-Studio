"use strict";
const $=id=>document.getElementById(id);
let videoUrl=null,trackUrl=null,track=null,validatedText=null,validatedDuration=null,epoch=0;
function status(s){$("status").textContent=s;}
function invalidate(){validatedText=null;validatedDuration=null;$("review").checked=false;$("save").disabled=true;if(track){track.remove();track=null;}if(trackUrl){URL.revokeObjectURL(trackUrl);trackUrl=null;}}
function ms(parts){const [h,m,s,f]=parts.map(Number);return ((h*60+m)*60+s)*1000+f;}
function validate(text,duration){
  if(!Number.isFinite(duration)||duration<=0)throw Error("Load a playable video first");
  const normalized=text.replace(/^\uFEFF/,"").replace(/\r\n?/g,"\n").trim();
  if(!normalized)throw Error("No cues");
  let end=0;const cues=normalized.split(/\n[ \t]*\n/).map((block,i)=>{
    const lines=block.split("\n");if(lines.length<3||lines[0].trim()!==String(i+1))throw Error("Cue "+(i+1)+": invalid index");
    const t=lines[1].trim().match(/^(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})[ \t]+-->[ \t]+(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})$/);
    if(!t)throw Error("Cue "+(i+1)+": invalid timestamp");
    const a=ms(t.slice(1,5)),b=ms(t.slice(5,9));
    if(a<end||b<=a||b>Math.round(duration*1000)+50)throw Error("Cue "+(i+1)+": overlapping or outside video duration");
    end=b;if(!lines.slice(2).join("").trim())throw Error("Empty cue");
    const timing=lines[1].trim().replace(/,/g,".");
    return timing+"\n"+lines.slice(2).join("\n").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
  });return {text:normalized+"\n",vtt:"WEBVTT\n\n"+cues.join("\n\n")+"\n",count:cues.length};
}
// Browsers skip "change" when the same file is chosen again, so forget the old choice first.
for(const k of ["videoFile","srtFile"])$(k).onclick=()=>{$(k).value="";};
$("videoFile").onchange=()=>{invalidate();if(videoUrl)URL.revokeObjectURL(videoUrl);const f=$("videoFile").files[0];videoUrl=f?URL.createObjectURL(f):null;if(videoUrl)$("video").src=videoUrl;else {$("video").removeAttribute("src");$("video").load();}status("Load video metadata before checking captions.");};
$("video").onloadedmetadata=()=>{invalidate();status("Video loaded. Duration "+$("video").duration.toFixed(2)+" seconds.");};
$("video").onerror=()=>{invalidate();status("Cannot play selected file in this browser.");};
$("srtFile").onchange=async()=>{const ticket=++epoch;const f=$("srtFile").files[0];if(!f)return;invalidate();if(f.size>1024*1024){status("SRT must be below 1 MiB.");return;}try{const text=new TextDecoder("utf-8",{fatal:true}).decode(await f.arrayBuffer());if(ticket!==epoch)return;$("captions").value=text;invalidate();status("Draft loaded; review and check timing.");}catch(e){if(ticket===epoch)status(e instanceof TypeError?"SRT is not valid UTF-8. Save it as UTF-8 and open it again.":"Cannot read SRT: "+e.message);}};
$("captions").oninput=()=>{epoch++;invalidate();status("Caption changes require a new check.");};
$("validate").onclick=()=>{invalidate();try{const r=validate($("captions").value,$("video").duration);trackUrl=URL.createObjectURL(new Blob([r.vtt],{type:"text/vtt"}));track=document.createElement("track");track.kind="subtitles";track.label="Draft captions";track.src=trackUrl;track.default=true;$("video").append(track);track.track.mode="showing";validatedText=r.text;validatedDuration=$("video").duration;status(r.count+" cues passed technical timing checks. Watch the video and confirm editorial review.");}catch(e){status(e.message);}};
$("review").onchange=()=>{$("save").disabled=!$("review").checked||!validatedText;};
$("save").onclick=()=>{if($("save").disabled||$("video").duration!==validatedDuration)return;const u=URL.createObjectURL(new Blob([validatedText],{type:"text/plain;charset=utf-8"}));const a=document.createElement("a");a.href=u;a.download="reviewed.srt";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
$("clear").onclick=()=>{epoch++;invalidate();if(videoUrl)URL.revokeObjectURL(videoUrl);videoUrl=null;$("video").removeAttribute("src");$("video").load();for(const k of ["videoFile","srtFile","captions"])$(k).value="";status("Session cleared. Downloaded files are not deleted.");};