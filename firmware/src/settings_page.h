// The settings page the rocket serves on its hotspot. Ported from the "Rocket settings page mockup"
// canvas (2026-12-19); Dim in a dark room and Countdown style are left out until the firmware does
// them (no control on the page that does nothing). Plain JS, no libraries: the phone has no internet.
// API (hotspot.h): GET /api/state; POST /api/set k,v (live, not saved) | /api/save | /api/undo |
// /api/defaults | /api/launch | /api/stop | /api/play which=quiet|loud.
#pragma once
#include <Arduino.h>

const char SETTINGS_PAGE[] PROGMEM = R"HTML(<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Rocket settings</title><style>
body{margin:0;background:#0F1519;color:#EEF2F4;font:16px -apple-system,BlinkMacSystemFont,system-ui,sans-serif}
main{max-width:420px;margin:0 auto;padding:20px 16px 32px;display:flex;flex-direction:column;gap:16px}
h1{margin:0;font-size:28px;line-height:1.1;font-weight:800}h2{margin:0;font-size:18px;font-weight:700}
.sub{margin:0;font-size:14px;line-height:1.4;color:#A9B6BD}.hint{font-size:13px;color:#A9B6BD}
section{background:#172127;border-radius:16px;padding:20px;display:flex;flex-direction:column;gap:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{font-size:13px;padding:6px 10px;border-radius:999px;background:#1E2B32;color:#D5DEE3}
.row{display:flex;justify-content:space-between;align-items:center;gap:8px}
.val{font-size:16px;font-weight:700;color:#87CEEB}label{font-size:16px;font-weight:600}
.sl{position:relative;height:44px}.tr{position:absolute;left:0;right:0;top:18px;height:8px;border-radius:4px;background:#2C3A41}
.fl{position:absolute;left:0;top:18px;height:8px;border-radius:4px}
input[type=range]{-webkit-appearance:none;appearance:none;position:absolute;left:0;top:0;width:100%;height:44px;margin:0;background:transparent}
input[type=range]::-webkit-slider-runnable-track{height:44px;background:transparent}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:30px;height:30px;margin-top:7px;border-radius:50%;background:#F4F6F7;border:3px solid #0F1519;box-shadow:0 0 0 2px #87CEEB}
button{font:inherit;cursor:pointer;color:#EEF2F4}
.big{height:64px;border:0;border-radius:14px;background:#D62828;color:#fff;font-size:21px;font-weight:800}
.ghost{height:44px;padding:0 14px;border:2px solid #3A4A52;border-radius:10px;background:transparent;font-size:14px;font-weight:600}
.save{height:56px;border:0;border-radius:14px;background:#87CEEB;color:#0F1519;font-size:18px;font-weight:800}
.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.seg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;background:#0F1519;border-radius:12px;padding:4px}
.seg span{height:40px;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:600;color:#A9B6BD}
.seg .on{background:#87CEEB;color:#0F1519}
.pick{height:48px;padding:0 4px;border-radius:12px;border:2px solid #2C3A41;background:#0F1519;display:flex;align-items:center;justify-content:center;gap:6px;font-size:13px;font-weight:600;white-space:nowrap}
.pick.on{border-color:#87CEEB}.dot{flex:none;width:14px;height:14px;border-radius:50%}
.tog{flex:none;width:60px;height:36px;border:0;border-radius:18px;padding:3px;display:flex;background:#3A4A52}
.tog span{width:30px;height:30px;border-radius:50%;background:#F4F6F7}.tog.on{background:#87CEEB;justify-content:flex-end}
.bar{height:8px;border-radius:4px;background:#2C3A41;overflow:hidden}.bar div{height:8px;width:0}
.off{opacity:.4;pointer-events:none}.hide{display:none!important}
.confirm{background:#172127;border:2px solid #FFB347;border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:10px}
footer{border-top:1px solid #26333A;padding:16px 4px 0;display:flex;flex-direction:column;gap:10px}
</style></head><body><main>
<header style="display:flex;gap:16px;align-items:center;padding:8px 4px 0">
<svg width="56" height="112" viewBox="0 0 60 120" aria-hidden="true"><path id="fl" d="M22 96 Q30 126 38 96 Z" fill="#87CEEB"/>
<path d="M30 4 C40 16 44 30 44 40 L16 40 C16 30 20 16 30 4 Z" fill="#D62828"/><rect x="16" y="40" width="28" height="50" fill="#F4F6F7"/>
<circle cx="30" cy="57" r="7" fill="#87CEEB" stroke="#B8C0C6" stroke-width="2.5"/><path d="M16 68 L4 94 L16 90 Z" fill="#D62828"/>
<path d="M44 68 L56 94 L44 90 Z" fill="#D62828"/><rect x="20" y="90" width="20" height="6" fill="#3A4248"/></svg>
<div style="display:flex;flex-direction:column;gap:6px"><h1>Rocket settings</h1>
<p class="sub">You're on the rocket's own Wi-Fi. The rocket shows each change while you drag.</p></div></header>
<div class="chips" style="padding:0 4px"><span class="chip" id="sndchip">Sound: …</span><span class="chip">Wi-Fi stays on while you're connected</span><span class="chip hide" id="lost" style="background:#5A2A1A">Lost the rocket: move closer</span></div>

<section><div id="idle"><button class="big" style="width:100%" onclick="post('/api/launch')">Test launch</button>
<p class="sub" style="margin-top:12px">Runs the full 27-second launch with the settings below, saved or not, so you can judge them by eye and ear.</p></div>
<div id="run" class="hide" style="display:flex;flex-direction:column;gap:12px"><div class="row"><span id="ph" style="font-size:24px;font-weight:800">3</span><span class="hint" id="left"></span></div>
<div class="bar"><div id="prog"></div></div><button class="ghost" style="height:48px" onclick="post('/api/stop')">Stop</button></div></section>

<section><div><h2>Brightness</h2><p class="sub">The rocket never goes past its built-in limit, whatever these say.</p></div><div id="lights"></div></section>

<section><div><h2>Sound</h2><p class="sub">The switch under the rocket picks Off, Quiet or Loud. Here you set what Quiet and Loud mean.</p></div>
<div class="seg" id="seg"><span>Off</span><span>Quiet</span><span>Loud</span></div>
<span class="hint" style="margin-top:-6px">Set by the switch (read only here)</span><div id="sounds"></div><span class="val hide" id="toast" style="font-size:14px"></span></section>

<section><div class="row"><div><h2>Nightlight</h2><span class="hint" style="font-size:14px">Silent. Off unless you turn it on.</span></div>
<button class="tog" id="ntog" role="switch" aria-label="Nightlight" onclick="set('nightOn',S.s.nightOn?0:1)"><span></span></button></div>
<div id="nbody" style="display:flex;flex-direction:column;gap:14px"><span class="hint" style="font-size:14px">Hold LAUNCH for 2 seconds to turn it on. A press turns it off.</span>
<div style="display:flex;flex-direction:column;gap:8px"><label>Color</label><div class="grid3" id="ncol"></div></div><div id="nlev"></div><div id="ncon"></div>
<div style="display:flex;flex-direction:column;gap:8px"><label>Turns off after</label><div class="grid3" id="nmin"></div></div></div></section>

<section style="background:none;padding:4px 0;gap:10px"><span id="note" style="font-size:14px;text-align:center;color:#A9B6BD">Everything is saved.</span>
<button class="save" onclick="post('/api/save').then(()=>{justSaved=1;draw()})">Save to rocket</button>
<button class="ghost" style="height:48px;font-size:16px" onclick="post('/api/undo')">Undo changes</button></section>

<footer><div class="row"><span class="hint" style="font-size:14px" id="ver"></span><button class="ghost" onclick="tg('upd')">Update firmware</button></div>
<form id="upd" class="hide confirm" style="border-color:#3A4A52" method="post" action="/update" enctype="multipart/form-data">
<span class="hint">Pick firmware.bin (from .pio/build/mill on the laptop). The rocket restarts when it is loaded.</span>
<input type="file" name="firmware" accept=".bin" style="color:#EEF2F4"><button class="ghost">Upload and restart</button></form>
<button class="ghost" id="askr" onclick="tg('conf');tg('askr')">Reset to defaults</button>
<div id="conf" class="confirm hide"><span style="font-size:14px;line-height:1.4">Put every setting back to how the rocket came? You'll see them on this page first; nothing is kept until you press Save.</span>
<div class="grid3" style="grid-template-columns:1fr 1fr"><button class="ghost" style="background:#FFB347;color:#0F1519;border:0;font-weight:700" onclick="post('/api/defaults');tg('conf');tg('askr')">Reset</button>
<button class="ghost" onclick="tg('conf');tg('askr')">Cancel</button></div></div>
<p class="hint" style="margin:0;line-height:1.45">This Wi-Fi turns off 10 minutes after the last phone leaves. To bring it back, hold the sound switch up for 3 seconds.</p></footer>
</main><script>
var S=null,justSaved=0,drag=null,timer=null,pend={};
var LIGHTS=[['flame','Flame','How bright the launch flame gets','#FF8A2A'],['glow','Sky-blue glow','The slow breathing between launches','#87CEEB'],['sign','Button and LAUNCH sign','The green screen and the lit letters','#5BD38A']];
var SOUNDS=[['loud','Loud','Never louder than this'],['quiet','Quiet','Never so quiet it can\u2019t be heard']];
var COLORS=[['Amber','#FFB347'],['Sky blue','#87CEEB'],['Warm white','#FFE4C4']],MINS=[[15,'15 min'],[30,'30 min'],[60,'1 hour']];
function $(i){return document.getElementById(i)}
function tg(i){$(i).classList.toggle('hide')}
function fill(v){return 'calc(15px + (100% - 30px) * '+v/100+')'}
function slider(k,label,hint,color,play){return '<div style="display:flex;flex-direction:column;gap:2px"><div class="row"><label for="'+k+'">'+label+'</label><div class="row" style="gap:10px"><span class="val" id="v_'+k+'"></span>'+
 (play?'<button class="ghost" onclick="playL(\''+k+'\')">Play</button>':'')+'</div></div>'+(hint?'<span class="hint">'+hint+'</span>':'')+
 '<div class="sl"><div class="tr"></div><div class="fl" id="f_'+k+'" style="background:'+color+'"></div><input type="range" min="0" max="100" id="'+k+'" oninput="slide(this)" onchange="slide(this,1)"></div></div>'}
function build(){var h='';LIGHTS.forEach(function(l){h+=slider(l[0],l[1],l[2],l[3])});$('lights').innerHTML=h;h='';
 SOUNDS.forEach(function(l){h+=slider(l[0],l[1],l[2],'#87CEEB',1)});$('sounds').innerHTML=h;$('nlev').innerHTML=slider('nightLevel','Flame level','','#FFB347');$('ncon').innerHTML=slider('nightConsole','Button and LAUNCH sign','Their glow while the nightlight is on. All the way left: dark.','#5BD38A');
 $('ncol').innerHTML=COLORS.map(function(c,i){return '<button class="pick" id="c'+i+'" onclick="set(\'nightColor\','+i+')"><span class="dot" style="background:'+c[1]+'"></span>'+c[0]+'</button>'}).join('');
 $('nmin').innerHTML=MINS.map(function(m){return '<button class="pick" id="m'+m[0]+'" style="font-size:15px" onclick="set(\'nightMin\','+m[0]+')">'+m[1]+'</button>'}).join('')}
function showVal(k,v){$('v_'+k).textContent=v+'%';$('f_'+k).style.width=fill(v)}
function slide(el,final){var k=el.id,v=+el.value;drag=final?null:k;showVal(k,v);pend[k]=v;if(final){send()}else if(!timer){timer=setTimeout(send,150)}}
function send(){timer=null;var ks=Object.keys(pend);ks.forEach(function(k){var v=pend[k];delete pend[k];set(k,v)})}
function post(p,b){return fetch(p,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b||''}).then(function(r){return r.json()}).then(function(st){ok(st);return st}).catch(lost)}
function set(k,v){justSaved=0;return post('/api/set','k='+k+'&v='+v)}
function playL(k){post('/api/play','which='+k);var t=$('toast');t.textContent='Playing a moment of the launch at '+(k=='loud'?'Loud':'Quiet')+'\u2026';t.classList.remove('hide');setTimeout(function(){t.classList.add('hide')},2500)}
function lost(){$('lost').classList.remove('hide')}
function ok(st){$('lost').classList.add('hide');S=st;draw()}
function phase(t){if(t<1.5)return['3','#87CEEB'];if(t<2.64)return['2','#87CEEB'];if(t<3.34)return['1','#87CEEB'];if(t<5)return['Zero\u2026 ignition','#FFB347'];if(t<23)return['Lift-off','#FF8A2A'];return['Fading to sky blue','#87CEEB']}
function draw(){if(!S)return;var s=S.s;
 ['flame','glow','sign','loud','quiet','nightLevel','nightConsole'].forEach(function(k){if(drag!==k&&pend[k]===undefined){$(k).value=s[k];showVal(k,s[k])}});
 $('sndchip').textContent='Sound: '+S.sound;Array.prototype.forEach.call($('seg').children,function(e){e.className=e.textContent==S.sound?'on':''});
 $('ntog').className='tog'+(s.nightOn?' on':'');$('ntog').setAttribute('aria-checked',!!s.nightOn);$('nbody').className=s.nightOn?'':'off';$('nbody').style.display='flex';$('nbody').style.flexDirection='column';$('nbody').style.gap='14px';
 COLORS.forEach(function(c,i){$('c'+i).className='pick'+(s.nightColor==i?' on':'')});MINS.forEach(function(m){$('m'+m[0]).className='pick'+(s.nightMin==m[0]?' on':'')});
 $('f_nightLevel').style.background=COLORS[s.nightColor][1];
 var L=S.mode=='launch';$('idle').className=L?'hide':'';$('run').className=L?'':'hide';$('run').style.display=L?'flex':'none';
 var t=S.t/1000,p=phase(t);$('fl').setAttribute('fill',L&&t>=5&&t<23?'#FF8A2A':'#87CEEB');
 if(L){$('ph').textContent=p[0];$('ph').style.color=p[1];$('left').textContent=Math.max(0,Math.ceil(27-t))+' s left';$('prog').style.width=Math.min(100,t/27*100)+'%';$('prog').style.background=p[1]}
 var n=$('note');n.textContent=justSaved?'Saved. The rocket keeps these through a power cut.':S.dirty?'Unsaved changes: the rocket goes back to the saved settings if you leave.':'Everything is saved.';n.style.color=S.dirty?'#FFB347':'#A9B6BD';
 $('ver').textContent='Firmware '+S.v}
function poll(){fetch('/api/state').then(function(r){return r.json()}).then(ok).catch(lost).then(function(){setTimeout(poll,S&&S.mode=='launch'?300:1500)})}
build();poll();
</script></body></html>)HTML";
