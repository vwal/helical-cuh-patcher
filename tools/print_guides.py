"""Generate page-sized, offline print guides using ReportLab."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reference import features, configs, banks, install_prep, helical_steps, cuh_steps, stock_recovery, panel, timing, midi
dest=Path(__file__).resolve().parents[1]/'docs'
ink='#152e32';soft='#374f50';teal='#09675f';line='#b6c7c1';warm='#884111'
def paint(value):return colors.HexColor(value)
class Book:
    def __init__(self,path,size,kind,fmt,total):
        self.w,self.h=size
        self.c=canvas.Canvas(str(path),pagesize=size,pageCompression=1)
        self.c.setTitle('Helical 2.10+c1 + CUH 1.00+c1 · '+kind+' · '+fmt)
        self.c.setAuthor('vwal');self.kind=kind;self.fmt=fmt;self.total=total;self.n=0
        self.x=42;self.width=self.w-84
    def txt(self,x,y,text,size=10,font='Helvetica',color=ink):
        self.c.setFont(font,size);self.c.setFillColor(paint(color));self.c.drawString(x,y,text)
    def para(self,y,text,size=10.7,lead=15.3,x=None,width=None,color=soft,bold=False,markup=False):
        x=self.x if x is None else x
        width=self.width if width is None else width
        style=ParagraphStyle('p',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=lead,textColor=paint(color),spaceAfter=0)
        p=Paragraph(text if markup else escape(text),style);_,h=p.wrap(width,self.h)
        p.drawOn(self.c,x,y-h)
        if y-h<42:raise ValueError(('Overflow',self.n,text))
        return y-h
    def page(self,title,subtitle):
        if self.n:self.c.showPage()
        self.n+=1
        self.txt(self.x,self.h-39,'Helical 2.10+c1   /   CUH 1.00+c1',10,'Helvetica-Bold',teal)
        self.c.setFont('Courier',8);self.c.drawRightString(self.w-self.x,self.h-39,self.fmt)
        self.c.setStrokeColor(paint(line));self.c.line(self.x,self.h-49,self.w-self.x,self.h-49)
        self.txt(self.x,self.h-89,title,27,'Helvetica-Bold')
        y=self.para(self.h-102,subtitle,10.2,14)
        self.c.line(self.x,35,self.w-self.x,35)
        self.txt(self.x,21,'vwal  /  '+self.kind,8,'Helvetica',soft)
        self.c.setFont('Courier',8);self.c.drawRightString(self.w-self.x,21,f'{self.n} / {self.total}')
        return y-21
    def entries(self,y,rows,*,size=10.7,lead=15.3,gap=14):
        for heading,body in rows:
            y=self.para(y,heading,12.6,16,color=teal,bold=True)-3
            y=self.para(y,body,size,lead)-gap
        return y
    def settings(self,y,group):
        name,subtitle,rows=group
        y=self.para(y,name+'   /   '+subtitle,12.4,16,color=teal,bold=True)-7
        for key,opts,desc in rows:
            y=self.para(y,key+'   ·   '+opts,10.5,14,bold=True,color=ink)-2
            y=self.para(y,desc,10.2,14)-8
        return y-7
    def finish(self):assert self.n==self.total;self.c.save()
def guide(size,fmt):
    b=Book(dest/f'guide-{fmt}.pdf',size,'Player and installation guide',fmt.upper(),7)
    y=b.page('Install & recover','Use the patcher at vwal.github.io/helical-cuh-patcher/. Helical uses its Daisy Seed and SD card. CUH has its own powered USB update procedure.')
    y = b.entries(y, install_prep, size=10.5, lead=14, gap=9)
    y = b.para(y, 'Helical · Daisy USB', 12.6, 16, color=teal, bold=True) - 3
    y = b.para(y, 'Copy HELI.BIN to the SD card root. Keep your scales, wavetables, settings and calibration.', 10.5, 14) - 4
    for number, step in enumerate(helical_steps, 1):
        b.txt(b.x, y - 11, f'{number}.', 10.5, 'Helvetica-Bold', teal)
        y = b.para(y, step, 10.5, 14, x=b.x+18, width=b.width-18, markup=True) - 4
    y = b.para(y, 'The official Daisy Programmer File Upload tab also accepts your patched .bin.', 10.5, 14) - 9
    b.entries(y, [*cuh_steps, stock_recovery], size=10.5, lead=14, gap=9)
    y=b.page('Play a locked phrase','Each group has eight voice lanes. Raise Poly enough to hear both groups when monitoring the split outputs.')
    y=b.entries(y,panel)
    b.entries(y,[('First listening test','Lock a recognizable phrase. Set all three transpose CCs to 64. Send Arc 71 and Orbit 52. You should hear Arc a fifth up and Orbit an octave down. Send master 66 to lift both another two semitones.')])
    y=b.page('Clock, Root & clouds','Choose the timing source in HPERF.CFG and reboot. Then use Timing/Root to set how often each group plays.')
    b.entries(y,timing+[('Scale slots 17–25','Defaults: harmonic minor, melodic minor ascending, Hungarian minor, Hirajoshi, half-whole diminished, Hijazkar, Hamsadhwani, Ritsu and Ryukyu. With a 16-row stock file the encoder reaches all 25. CUH scale CV and stock CC1 retain their 1–16 selection.')])
    y=b.page('MIDI & expression','Choose the profile for your sound engine. A channel-preserving MIDI route makes the member-channel envelopes and bends audible.')
    b.entries(y,midi+[('Normal MIDI and recovery','With mode 1, force a split or follow the Orbit jack; set group gates, channels and voice caps. In MPE or custom normal, hold both reloads for two seconds to send active releases and pause MIDI. Hold again to resume new notes.')])
    y=b.page('SD settings / performance','Use plain ASCII and a space between each key and value. Comments start with #. Change these optional files with power off, then reboot.')
    y=b.settings(y,configs[0]);y=b.settings(y,configs[2]);b.settings(y,configs[3])
    y=b.page('SD settings / MIDI','Keep a single profile named HMIDI.CFG at the root. The output bend range here and the incoming wheel range in HROOT.CFG are independent.')
    y=b.settings(y,configs[1]);b.entries(y,[('Rack files','HELI.BIN is required for the extensions. Back up your card before changing a saved RANGE0.CFG or RANGE1.CFG. Copy example files individually so your existing preferences and calibrations are preserved.')])
    y=b.page('Scales & release notes','Use the scale library to change the pitch material without replacing the factory scales. Each download has the required card filename HSCAL.CFG.')
    y=b.entries(y,[(title,desc) for _,title,desc in banks[:5]]+[('Receiver microtunings','Copy the five-row microtonal bank to Helical. On a compatible receiver use Neutral.scl for slots 17–19 and Ratios.scl for 20–21. ConcertC.kbm anchors middle C where supported. Start at Root C with zero transpose. Helical’s own pitch table remains semitone-based.')])
    b.entries(y,features[-2:])
    b.finish()
def quick(size,fmt):
    b=Book(dest/f'quick-card-{fmt}.pdf',size,'Quick reference',fmt.upper(),1)
    y=b.page('Performance quick card','Arc = left reload / eight voices. Orbit = right reload / eight voices. Enter either editor from normal play with Scale held straight down.')
    rows=[
        ('NORMAL PLAY',[('Turn / click Scale','Choose a scale / recall the current slot. Left bank: blue 1–5, yellow 6–10, green 11–15, amber 16–20, red 21–25. Right pulses 1–5.'),('Tap / hold both reloads','Tap: global Stop/Start. Hold 2 s: MIDI stop/resume in modes 1/2, or legacy started MIDI-stopped.'),('Hold reload + turn Scale','Left: master octaves. Right: master semitones. Turn with Scale unpressed. Reload alone regenerates on release.')]),
        ('RANGES   /   RELEASE AT 1 SECOND',[('Tap left / right reload','Select Arc / Orbit. Turn Scale or Addition Cutoff for lower register 0 to +6. Push-turn or Addition Res for width 1–4.'),('Hold left / right + turn','Transpose Arc / Orbit by semitones. Up green, down blue, zero white. Long pulses = octaves; short = semitones.'),('Hold both 0.5 s / click Scale','Toggle ranges / exit and save. Cyan pulses: register + 1. Yellow pulses: width. Magenta: waiting for pickup.')]),
        ('TIMING / ROOT   /   RELEASE AT 2 SECONDS',[('Tap left / right, then turn','Select Arc or Orbit, then set ÷1–÷8. ÷1 gives normal timing.'),('divisionSource in HPERF.CFG','1 = knob play, each voice keeps its envelope. 0 or omitted = external clock at Poly CV, Poly fully CCW. Set 1 and reboot if a group stays quiet after raising Poly with no clock.'),('Push-turn Scale / click','Clockwise: snap Root on. Counterclockwise: off. Click exits. Use HPERF.CFG to set boot values.')]),
        ('MIDI & STARTUP',[('DROP, absolute CC / ch 16','21 master · 102 Arc · 103 Orbit. 40 = −24, 52 = −12, 64 = zero, 71 = +7, 76 = +12, 88 = +24. All reset at boot.'),('MPE / clouds','Arc or Orbit, channels 2–9. Env = pressure. Glide = bend. Boot: cyan ×2 ranges, blue ×2 custom normal, magenta ×2 MPE. Steady dim red = global stop; pulsing red = MIDI stop.')])]
    for title,entries in rows:
        b.c.setFillColor(paint('#e5eeea')); b.c.rect(b.x,y-17,b.width,17,fill=1,stroke=0);b.txt(b.x+6,y-12,title,8.5,'Helvetica-Bold',teal);y-=23
        for label,desc in entries:
            left=147
            a=b.para(y,label,10,12.3,width=left-10,bold=True,color=ink)
            z=b.para(y,desc,10,12.8,x=b.x+left,width=b.width-left,color=soft)
            y=min(a,z)-6
        y-=6
    b.finish()
if __name__=='__main__':
    for fmt,size in [('letter',letter),('a4',A4)]:
        guide(size,fmt);quick(size,fmt)
