"""Render static HTML so every guide, setting and download works without JS."""
from pathlib import Path
from html import escape
from hashlib import sha256
from reference import features,configs,banks,install,flashing_notice
site=Path(__file__).resolve().parents[1]
css_version = sha256((site/'site.css').read_bytes()).hexdigest()[:10]
app_version = sha256((site/'app.js').read_bytes()).hexdigest()[:10]
official='https://github.com/SdkcInstruments/Helical'
def link(url, label, css='', download=False):
    return f'<a class="{css}" href="{url}"'+(' download' if download else '')+f'>{escape(label)}</a>'
def flow(key, module, original, release, url, kind):
    return f'''<article class="patchcard" id="{key}-tool"><div class="card-head"><span class="unit">{kind}</span><span class="mono">{original} → {release}</span></div><h3>Patch {module} to {release}</h3>
    <p>{'Start with the original Helical 2.10 beta binary.' if key=='helical' else 'Unzip the original CUH 1.00 archive and choose its UF2 file.'} {link(url,'Get SDKC’s original ↗')}</p>
    <label class="filefield"><span>Drop or choose the original {'.bin' if key=='helical' else '.uf2'}</span><input id="{key}-file" type="file" disabled accept="{'.bin' if key=='helical' else '.uf2'}"></label>
    <p class="status" id="{key}-status" role="status">Waiting for the original file.</p><a class="button" id="{key}-save" download hidden>Save patched {'.bin' if key=='helical' else '.uf2'} ↓</a>
    </article>'''
patchers=flow('helical','Helical','2.10 beta','2.10+c1',official+'/raw/refs/heads/main/beta/helical_firmware_v2.10.bin','Daisy Seed')+flow('cuh','CUH','1.00','1.00+c1',official+'/raw/refs/heads/main/firmware/Cuh_firmware_v1.00.zip','RP2040')
tables=''
for name,subtitle,rows in configs:
    tables+=f'<details><summary><code>{name}</code><span>{subtitle}</span></summary><dl class="variables">'
    for key,vals,desc in rows: tables+=f'<div><dt><code>{escape(key)}</code></dt><dd><b>{escape(vals)}</b> · {escape(desc)}</dd></div>'
    tables+='</dl></details>'
def pdfrow(kind,title,desc):
    return '<article class="download-row"><div><h3>'+title+'</h3><p>'+desc+'</p></div><div class="paper">'+''.join(link(f'docs/{kind}-{size}.pdf',lab+' ↓','pill') for size,lab in [('letter','US Letter'),('a4','A4')])+'</div></article>'
def li(entries):
    return '<ol>'+''.join(f'<li><b>{escape(title)}</b> {escape(body)}</li>' for title,body in entries)+'</ol>'
fhtml=''.join(f'<article><h3>{escape(k)}</h3><p>{escape(v)}</p></article>' for k,v in features)
bhtml=''.join('<div class="bank">'+link('downloads/scales/'+slug+'/HSCAL.CFG',title+' ↓','',True)+'<p>'+desc+'</p></div>' for slug,title,desc in banks)
profiles=' · '.join(link('downloads/profiles/'+s+'/HMIDI.CFG',l,'',True) for s,l in [('legacy','Legacy'),('custom-normal','Split MIDI'),('osmose','Osmose'),('iridium','Iridium')])
(site/'index.html').write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark"><meta name="description" content="Build custom firmware for SDKC Helical and CUH in your browser. Download scales, printable guides and the SD payload.">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>Helical 2.10+c1 + CUH 1.00+c1 · Firmware patcher</title><link rel="icon" href="data:,"><link rel="stylesheet" href="site.css?v={css_version}"><script src="theme.js"></script>
<script defer src="vendor/dfu.js"></script><script defer src="vendor/dfuse.js"></script><script type="module" src="app.js?v={app_version}"></script></head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="wrap top"><a class="brand" href="#main"><span class="brandmark" aria-hidden="true">≋</span>Helical <i>/</i> CUH</a>
<nav aria-label="Main"><a href="#patch">Patcher</a><a href="#features">Features</a><a href="#library">Library</a><a href="#guides">Guides</a></nav>
<div class="prefs"><details class="projects"><summary>Other projects by me</summary><div>{link('https://vwal.github.io/morphagene-patcher/','Morphagene mod ↗')}{link('https://vwal.github.io/seal-eggs-redux/','Sealegs mod ↗')}{link('https://vwal.github.io/bitbox-mkii-patcher/','Bitbox MkII mod ↗')}<span>Assimil8or mod <small>Coming soon</small></span></div></details><button id="theme" aria-label="Toggle day or night mode">Day / Night</button></div></div></header>
<main id="main" class="wrap"><section class="hero"><div><p class="eyebrow">Independent firmware</p><h1>Helical <em>+ CUH</em></h1>
<p class="intro">Shape Arc and Orbit independently. Set their registers, choose how often each group plays, and send eight expressive voices to an external synth.</p>
<div class="actions">{link('#patch','Open patcher ↓','button')}{link('#guides','Playing guides','pill')}</div><p class="version">Helical 2.10 beta <span>→</span> 2.10+c1 &nbsp; / &nbsp; CUH 1.00 <span>→</span> 1.00+c1</p></div>
<figure class="display"><figcaption><strong>Arc / Orbit</strong><small>Locked phrase</small></figcaption><canvas id="scope" width="740" height="205" aria-label="Pitch contours of Arc and Orbit at eight note starts"></canvas>
<div class="scope-foot"><div class="legend"><span>Arc</span><span>Orbit</span></div><button id="interval" aria-pressed="false">Arc +7 <span aria-hidden="true">↗</span></button></div></figure></section>
<aside class="notice warranty" aria-labelledby="warranty-title">
<div class="notice-heading">
  <svg class="notice-icon" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <circle cx="12" cy="12" r="9"/>
    <path d="M12 7.5v5"/>
    <circle cx="12" cy="16.2" r="1" fill="currentColor" stroke="none"/>
  </svg>
  <strong id="warranty-title">Manufacturer warranty</strong>
</div><p>SDKC excludes unauthorized firmware modifications from warranty coverage. It explicitly warns that writing custom Daisy firmware may damage Helical and void its warranty. Back up your SD card and retain the original firmware before continuing. {link(official+'#update-firmware','Helical terms ↗')} · {link(official+'/blob/main/Cuh_README.md#warranty','CUH terms ↗')}</p></aside>
<aside class="notice flashing-note" aria-labelledby="flashing-title">
<div class="notice-heading">
  <svg class="notice-icon" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path d="M9 17c0-1.6-.6-2.5-1.6-3.6A6.2 6.2 0 1 1 16.6 13.4c-1 1.1-1.6 2-1.6 3.6H9Z"/>
    <path d="M9.5 19.5h5M11 22h2"/>
  </svg>
  <strong id="flashing-title">Firmware testing</strong>
</div><p>{escape(flashing_notice)}</p></aside>
<section id="patch"><div class="heading"><div><p class="eyebrow">Firmware workshop</p><h2>Build your files</h2></div></div><p class="lede">Choose the matching original for each module. This page checks the input, patches a copy in browser memory and verifies the output hash before offering the download. Your firmware stays on this computer.</p>
<noscript>Enable JavaScript for the patchers and USB programmer. All documentation and SD resources are available below.</noscript>
<div class="duo">{patchers}</div><div class="sd"><div><h3>Helical also needs the SD payload</h3><p>Copy <code>HELI.BIN</code> to the root of your working SD card. Keep your calibration, wavetables and settings. This file contains the performance features.</p></div>{link('downloads/HELI.BIN','Download HELI.BIN ↓','pill',True)}</div></section>
<section id="install"><p class="eyebrow">Installation</p><h2>Two modules, two update paths</h2><div class="duo"><article class="install"><h3>Helical · Daisy USB</h3><ol><li>Prepare the SD card. Power the rack off and connect a data cable to Helical’s <b>rear Daisy micro-USB port</b>.</li><li>On the back of the Helical module, hold <b>BOOT</b>, press and release <b>RESET</b>, then release <b>BOOT</b>.</li><li>Build the Helical firmware above in desktop Chrome or Edge. <b>This flasher automatically uses the firmware you just patched. You don’t need to select the downloaded file.</b> If you close or reload this page, build the firmware again.</li><li>Tick the confirmation box, click <b>Connect Daisy</b> and select Helical’s Daisy in the USB device list. Click <b>Write and verify</b>. When readback finishes, click <b>Restart Helical</b>, disconnect USB and power the rack with the prepared SD card.</li></ol>
<label class="check"><input id="confirm" type="checkbox"> I have identified the connected Daisy as my Helical.</label><div class="actions small"><button id="connect" disabled>Connect Daisy</button><button id="write" disabled>Write and verify</button><button id="restart" hidden>Restart Helical</button><button id="disconnect" hidden>Disconnect</button></div><progress id="progress" max="100" value="0" hidden></progress><p class="status" id="usb-status" role="status">Checking browser USB support…</p>
<p>{link('https://flash.daisy.audio/','Official Daisy Programmer ↗')} also accepts the generated BIN in <b>File Upload</b>.</p></article>
<article class="install"><h3>CUH · RPI-RP2 drive</h3>{li(install[4:6])}</article></div>
<details class="recovery"><summary>Recovery for either module</summary><p>{escape(install[-1][1])}</p></details></section>
<section id="features"><p class="eyebrow">Over stock 2.10 beta</p><h2>What changes on the rack</h2><p class="lede">Before adding the new performance features, we fixed bugs in the stock Helical 2.10 beta that affected wavetable loading, calibration, and reading settings from the SD card.</p><div class="featuregrid">{fhtml}</div><h3 class="subhead">SD configuration by feature</h3><p class="lede">These optional ASCII files live at the SD root and are read at boot. Numeric settings take a key and a space-separated integer. Use <code>#</code> for comments. Range edits save separately in Helical’s own records.</p>{tables}</section>
<section id="library"><p class="eyebrow">SD library</p><div class="heading"><h2>Scales &amp; profiles</h2>{link('downloads/scale-library.zip','All scales ↓','pill',True)}</div><p class="lede">Install one bank as <code>HSCAL.CFG</code> and reboot. Keep your 16-row <code>scale.txt</code>. Five-row banks fill slots 17–21. The nine-row bank fills 17–25.</p><div class="banks">{bhtml}</div><p>The scale ZIP includes the receiver’s <b>Neutral.scl</b> (slots 17–19), <b>Ratios.scl</b> (20–21), and <b>ConcertC.kbm</b>. Helical’s local oscillators use integer semitones.</p><div class="sd"><div><h3>Configuration examples</h3><p>Choose one outgoing MIDI profile as <code>HMIDI.CFG</code>. {profiles}.</p>
<p>{link('downloads/HPERF.CFG','HPERF.CFG','',True)} for startup and timing · {link('downloads/HROOT.CFG','HROOT.CFG','',True)} for incoming CC and wheel.</p></div>{link('downloads/config-examples.zip','All examples ↓','pill',True)}</div></section>
<section id="guides"><p class="eyebrow">Print editions</p><h2>At the rack</h2>{pdfrow('guide','Player & installation guide','Panel gestures, knob and external-clock divisions, MPE setup, SD settings, installation and recovery.')}{pdfrow('quick-card','Quick reference card','One page of gestures, cloud signals, division settings and MIDI values. Print at actual size.')}</section>
<section class="credits"><div><h2>About this build</h2><p>An independent custom build by vwal, based directly on SDKC’s original Helical 2.10 beta and CUH 1.00 firmware. There is no upstream community mod.</p>
<p>Original changes use a {link('LICENSE.txt','custom non-commercial MIT-style license')}. Music made with the instrument can be performed, recorded and sold. {link('NOTICES.txt','Third-party notices')} · {link(official,'SDKC originals ↗')}</p></div><div class="support"><h3>Support the project</h3><p>All downloads are free. If the mod earns a place in your rack, you can support its development.</p>
<a class="coffee-button" href="https://www.buymeacoffee.com/vwal">
  <svg class="coffee-cup" viewBox="0 0 36 44" aria-hidden="true" focusable="false">
      <path d="M7 12h22l-3 27H10z" fill="#ffffff" stroke="#000000" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M8 7h20l2 5H6z" fill="#ffffff" stroke="#000000" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M12 3h12l3 4H9z" fill="#000000"/>
      <path d="M9 21h18l-1 10H10z" fill="#FFDD00" stroke="#000000" stroke-width="2" stroke-linejoin="round"/>
    </svg>
  <span>Buy me a coffee</span>
</a></div></section>
</main><footer><div class="wrap"><strong>helical-cuh-patcher</strong><span>Developed with AI assistance in code, testing and documentation.</span><a href="#main">Back to top ↑</a></div></footer></body></html>''')
