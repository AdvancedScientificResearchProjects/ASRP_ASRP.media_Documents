"""Editorial archive hero. The waveform is illustrative. All counts come from the catalogue."""
import math
import random
import html

def hero(mob,en,counts):
 w,h=(520,710) if mob else (1120,466)
 v=[f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t desc"><title id="t">ASRP.media</title><desc id="desc">'''+('Interview microphone with a sound wave. The archive includes interviews and articles on science, engineering and art.' if en else 'Студийный микрофон и звуковая волна. В архиве собраны интервью и статьи о науке, инженерии и искусстве.')+'''</desc>
<defs><linearGradient id="bg" x2="1" y2=".65"><stop stop-color="#1a1b48"/><stop offset=".55" stop-color="#030716"/><stop offset="1" stop-color="#0b1233"/></linearGradient>
<linearGradient id="neon" x2="1" y2=".3"><stop stop-color="#72edff"/><stop offset=".52" stop-color="#abb9ff"/><stop offset="1" stop-color="#ed98ff"/></linearGradient>
<linearGradient id="chrome"><stop stop-color="#879aff"/><stop offset=".085" stop-color="#132654"/><stop offset=".24" stop-color="#4672ab"/><stop offset=".37" stop-color="#a6eeff"/><stop offset=".44" stop-color="#477db8"/><stop offset=".60" stop-color="#162550"/><stop offset=".83" stop-color="#101428"/><stop offset=".95" stop-color="#854dba"/><stop offset="1" stop-color="#dcadff"/></linearGradient>
<linearGradient id="cap" x2=".8" y2=".3"><stop stop-color="#4160a7"/><stop offset=".25" stop-color="#4875a1"/><stop offset=".54" stop-color="#111c40"/><stop offset="1" stop-color="#251947"/></linearGradient>
<radialGradient id="haze"><stop stop-color="#547ad4" stop-opacity=".53"/><stop offset="1" stop-color="#477cec" stop-opacity="0"/></radialGradient>
<radialGradient id="lit"><stop stop-color="white"/><stop offset=".1" stop-color="#bfefff"/><stop offset=".4" stop-color="#4ebfff" stop-opacity=".55"/><stop offset="1" stop-color="#a0aaff" stop-opacity="0"/></radialGradient>
<pattern id="mesh" width="5" height="8" patternUnits="userSpaceOnUse"><path d="M0 0L5 8M0 8L5 0" fill="none" stroke="#85dcff" stroke-width=".7"/></pattern>
<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M0 32V0H32" fill="none" stroke="#93aeff" opacity=".07"/></pattern>
<filter id="blur" x="-40%" y="-70%" width="180%" height="240%"><feGaussianBlur stdDeviation="5"/></filter>
<style>text{font-family:'Helvetica Neue',Arial,sans-serif} .beat{animation:beat 2.1s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center}.light{animation:shine 2.6s infinite alternate}.signal{animation:signal 7s linear infinite}@keyframes signal{to{stroke-dashoffset:-440}}@keyframes beat{0%{transform:scaleY(.48);opacity:.67}100%{transform:scaleY(1)}}@keyframes shine{to{opacity:.28}}@media(prefers-reduced-motion:reduce){.beat,.signal,.light{animation:none}}</style></defs>''']
 a=v.append
 a(f'<rect width="{w}" height="{h}" rx="23" fill="url(#bg)"/><rect width="{w}" height="{h}" rx="23" fill="url(#grid)"/>')
 a('<g transform="translate(33 2) scale(.81)">' if mob else '<g transform="translate(10 9)">')
 a('<ellipse cx="251" cy="207" rx="336" ry="261" fill="url(#haze)"/>')
 rng=random.Random(183)
 for j in range(145):
  a(f'<circle cx="{rng.randrange(20,536)}" cy="{rng.randrange(25,413)}" r="{rng.choice([.45,.65,1,1.4])}" fill="#cbdbff" opacity="{rng.random():.2f}"/>')
 a('<g fill="none" stroke="url(#neon)"><circle cx="264" cy="212" r="185" opacity=".27"/><circle cx="264" cy="212" r="180" stroke-dasharray="36 6 2 6 2 9" opacity=".42"/><circle cx="264" cy="212" r="157" stroke-dasharray="1 6" opacity=".7"/>')
 for k in range(72):
  a(f'<path transform="rotate({k*5} 264 212)" d="M264 22v{13 if k%6==0 else 4}" stroke="#afa3ff" opacity="{.9 if k%6==0 else .45}"/>')
 for j in range(5):
  d=' '.join(f'{x},{212+round((60-j*8)*math.sin(x*.031+j*.32)*math.sin(x*.006),2)}' for x in range(8,544,4))
  a(f'<polyline points="{d}" stroke-width="1.3" opacity=".36"/>')
  if j==2:a(f'<polyline class="signal" points="{d}" stroke-dasharray="30 190" stroke-width="3"/>')
 a('</g><g stroke-linecap="round">')
 for x in range(18,530,5):
  amp=round((1.5+math.sin(x*.081)**2*12+math.exp(-((x-119)/31)**2)*51+math.exp(-((x-424)/29)**2)*41)*rng.uniform(.33,1.2),1)
  a(f'<path class="beat" style="animation-delay:-{rng.uniform(0,3):.2f}s" d="M{x} {212-amp}V{212+amp}" stroke="{"#73e9ff" if x<264 else "#d39dff"}" stroke-width="2.6"/>')
 a('''</g><ellipse cx="274" cy="399" rx="148" ry="28" fill="url(#haze)"/>
<g stroke="url(#neon)" stroke-width="1.5"><path d="M175 396Q179 380 268 379T361 396V404C349 424 187 424 175 404Z" fill="url(#chrome)"/>
<ellipse cx="268" cy="395" rx="93" ry="17" fill="#0c1430"/><ellipse cx="268" cy="394" rx="76" ry="12" fill="url(#cap)"/>
<path d="M226 393L248 375H288L310 393Q265 406 226 393Z" fill="url(#chrome)"/>
<path d="M255 318V384Q266 390 281 384V318Z" fill="url(#chrome)"/>
<path d="M240 323H296V341Q268 350 240 341Z" fill="url(#chrome)"/>
<g transform="rotate(-12 267 208)">
<path d="M156 177V243Q156 329 267 329T378 243V177" stroke="#071029" stroke-width="19" fill="none"/>
<path d="M156 177V243Q156 329 267 329T378 243V177" stroke="url(#neon)" stroke-width="14" fill="none"/>
<path d="M156 177V243Q156 329 267 329T378 243V177" stroke="#223575" stroke-width="7" fill="none"/>
<rect x="151" y="188" width="232" height="20" rx="9" fill="url(#cap)"/>
<rect x="197" y="55" width="140" height="242" rx="68" fill="url(#chrome)" stroke-width="2.5"/>
<rect x="206" y="64" width="122" height="220" rx="59" fill="url(#cap)"/>
<rect x="206" y="64" width="122" height="220" rx="59" fill="url(#mesh)"/>''')
 for k in range(12):
  y=82+16*k
  l=54 if 114<=y<=226 else (43 if 98<=y<=242 else 30)
  a(f'<path d="M{267-l} {y}Q267 {y+12} {267+l} {y}" fill="none" stroke="#091427" stroke-width="9" stroke-linecap="round"/><path d="M{267-l} {y+3}Q267 {y+15} {267+l} {y+3}" fill="none" stroke="url(#neon)" stroke-width="2"/>')
 a('''<rect x="256" y="60" width="22" height="228" rx="11" fill="url(#chrome)"/>
<path d="M196 155Q267 171 338 155V183Q267 198 196 183Z" fill="url(#cap)"/>
<circle cx="267" cy="176" r="25" fill="#081331" stroke-width="2.5"/>
<circle cx="267" cy="176" r="19" fill="url(#lit)" class="light"/>
<path d="M267 159L271 172L284 176L271 180L267 193L263 180L250 176L263 172Z" fill="#e5ffff"/>
<circle cx="156" cy="197" r="16" fill="url(#chrome)"/><circle cx="378" cy="197" r="16" fill="url(#chrome)"/>
<circle cx="156" cy="197" r="9" fill="#091931"/><circle cx="378" cy="197" r="9" fill="#091931"/>
</g><circle cx="269" cy="326" r="17" fill="url(#chrome)"/><circle cx="269" cy="326" r="10" fill="#091931"/><path d="M264 326h10" stroke="#d7edff" stroke-width="2.4"/></g><circle cx="218" cy="85" r="34" fill="url(#lit)" class="light"/><path d="M196 85H240M218 63V107" stroke="#e2ffff"/></g>''')
 a('<g transform="translate(14 349) scale(.9)">' if mob else '<g transform="translate(557 38)">')
 a('<rect width="546" height="381" rx="22" stroke="#476395" stroke-opacity=".8" fill="#070d24" fill-opacity=".84"/>')
 def txt(y,s,size,fill='#dbe8ff',weight=500,x=34,tracking=0):
  a(f'<text x="{x}" y="{y}" font-weight="{weight}" font-size="{size}" letter-spacing="{tracking}" fill="{fill}">{html.escape(s)}</text>')
 txt(52,'EDITORIAL ARCHIVE' if en else 'АРХИВ РЕДАКЦИИ',17,'#8edaff',700,35,3)
 txt(140,'ASRP.media',70 if mob else 80,'url(#neon)',700,30,-2)
 txt(195,'Interviews and articles' if en else 'Интервью и статьи',32,'#fafaff',700)
 txt(235,'Science, technology and art' if en else 'Наука, технологии и искусство',24,'#c6d5eb')
 a('<path d="M35 267H510" stroke="#384971"/>')
 for j,(x,num,word) in enumerate(zip([35,232,416],[str(counts[key]) for key in ('docs','interview','topics')],['catalogue entries','interviews','topics'] if en else ['в каталоге','интервью','тем'])):
  txt(316,num,32,['#87e2ff','#b2bfff','#e0b0ff'][j],700,x)
  txt(347,word,18,'#d9dff8',500,x)
 a(f'</g><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="23" fill="none" stroke="#7dd3fc" opacity=".39"/></svg>')
 return ''.join(v)
