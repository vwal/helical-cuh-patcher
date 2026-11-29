import {buildImage, digest} from './patch.js';
import {connectHelical, flashHelical, restartHelical, disconnectHelical} from './transport.js';
const $ = id => document.getElementById(id);
const secure = window.isSecureContext && !!crypto.subtle;
const usbReady = secure && !!navigator.usb;
let release, session, busy = false, image;
const usbStatus = message => { $('usb-status').textContent = message; };
function refresh() {
  const identified = $('confirm').checked;
  $('connect').disabled = !usbReady || busy || !!session || !identified;
  $('write').disabled = !identified || busy || !image || session?.state !== 'connected';
  $('restart').hidden = session?.state !== 'verified';
  $('restart').disabled = busy || !identified;
  $('disconnect').hidden = !session;
  $('disconnect').disabled = busy;
  $('confirm').disabled = busy;
  $('helical-file').disabled = busy || !release;
}
$('confirm').addEventListener('change',refresh);
usbStatus(usbReady ? 'Ready for a Daisy in ROM DFU mode.' : 'For on-site USB use desktop Chrome or Edge on localhost or HTTPS. You can also download the patched file and use Daisy Programmer.');
async function bindRelease() {
  for (const key of ['helical','cuh']) $(key+'-file').disabled = true;
  if (!secure) throw Error('Open this page on localhost or HTTPS for firmware verification.');
  const response = await fetch('assets/release.json');
  if (!response.ok) throw Error('The local release manifest could not be loaded.');
  release = await response.json();
  for (const key of ['helical','cuh']) {
    const input = $(key+'-file'), save = $(key+'-save'), status = $(key+'-status');
    let revision = 0, url;
    input.disabled = false;
    input.addEventListener('change',async () => {
      const attempt = ++revision;
      if (url) URL.revokeObjectURL(url);
      save.hidden = true;
      save.removeAttribute('href');
      if (key === 'helical') image = null;
      refresh();
      const file = input.files[0];
      if (!file) { status.textContent = 'Waiting for the original file.'; return; }
      status.textContent = 'Checking the original and building your file…';
      try {
        const spec = release[key];
        if (file.size !== spec.inputSize) throw Error('Unexpected file size. Choose the extracted original for this module.');
        const result = await buildImage(await file.arrayBuffer(), spec);
        if (attempt !== revision) return;
        url = URL.createObjectURL(new Blob([result], {type:'application/octet-stream'}));
        save.href=url; save.download=spec.filename; save.hidden=false;
        if (key === 'helical') image=result;
        status.textContent = 'Verified · ' + spec.filename + ' · ' + result.byteLength.toLocaleString() + ' bytes.';
      } catch (err) {
        if (attempt === revision) status.textContent = err.message;
      }
      refresh();
    });
  }
}
bindRelease().catch(err => {
  for (const key of ['helical','cuh']) $(key+'-status').textContent=err.message;
});
async function operation(action) {
  if (busy) return;
  busy=true; refresh();
  try { await action(); } catch (err) { usbStatus(err.message || String(err)); }
  finally { busy=false; refresh(); }
}
$('connect').onclick = () => operation(async () => {
  session = await connectHelical();
  usbStatus('Connected to '+session.productName+'. Build the Helical image above, then choose Write and verify.');
});
$('write').onclick = () => operation(async () => {
  const chosen=image;
  if (!chosen || await digest(chosen) !== release.helical.outputHash) throw Error('Build the verified Helical release before writing.');
  const bar=$('progress');
  bar.hidden=false; bar.value=0;
  try {
    await flashHelical(session,chosen,({phase,done,total})=>{
      bar.value=Math.round(done*100/total);
      usbStatus(phase+' · '+bar.value+'%');
    });
    usbStatus('Readback verified. Choose Restart Helical.');
  } finally { bar.hidden=true; }
});
$('restart').onclick = () => operation(async () => {
  await restartHelical(session);
  await disconnectHelical(session);
  session=null;
  usbStatus('Restart requested. Disconnect USB, insert the prepared SD card with power off, and boot normally.');
});
$('disconnect').onclick=()=>operation(async()=>{
  await disconnectHelical(session);session=null;usbStatus('Disconnected.');
});
navigator.usb?.addEventListener('disconnect',async event=>{
  if (busy || !session || event.device!==session.usbDevice) return;
  const lost=session;session=null;
  try { await disconnectHelical(lost); } catch {}
  usbStatus('Device disconnected. Enter DFU again to reconnect.'); refresh();
});
refresh();
const canvas=$('scope'), control=$('interval');
function draw(raised) {
  const ctx=canvas.getContext('2d');
  const w=740,h=205;
  ctx.clearRect(0,0,w,h);
  ctx.lineWidth=1; ctx.strokeStyle='#335253';
  for (let i=0;i<9;i++) { const x=44+i*84;ctx.beginPath();ctx.moveTo(x,5);ctx.lineTo(x,h-20);ctx.stroke(); }
  for (let n=0;n<5;n++){const y=16+n*40;ctx.beginPath();ctx.moveTo(38,y);ctx.lineTo(w-10,y);ctx.stroke();}
  ctx.font='14px monospace';ctx.fillStyle='#a9c8c4';ctx.fillText('C5',3,31);ctx.fillText('C4',3,120);
  for (const [notes,color,extra] of [[[0,4,2,7,4,9,7,2],'#8ee1cb',raised?7:0],[[-7,-3,-5,0,-3,2,0,-5],'#ffb680',0]]) {
    ctx.fillStyle=color;
    notes.forEach((note,i)=>{const x=45+84*i,y=115-(note+extra)*6.5;ctx.beginPath();ctx.roundRect(x,y,61,8,4);ctx.fill();});
  }
}
control.onclick=()=>{const next=control.getAttribute('aria-pressed')!=='true';control.setAttribute('aria-pressed',String(next));draw(next);};
draw(false);
