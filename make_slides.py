"""Write src/slides/*.html and deck.json from src/prices.json. Then run build.py."""
import json, pathlib
R=pathlib.Path(__file__).parent; P=json.loads((R/'src/prices.json').read_text())
INR=P['inr']; HF=129/3000; MG=7350/125000/INR; FEE=1.055
C=['od','hf','mg','fal','or']
def cost(v):
    g=lambda k:(v[k] if k in v else (v[k+'_tok'][0]*v[k+'_tok'][1]/1000 if k+'_tok' in v else None))
    return {'od':v['od'],'hf':v['hf_cr']*HF,'hf_sale':v.get('hf_sale_cr',0)*HF or None,
            'mg':v['mg_cr']*MG if 'mg_cr' in v else None,'fal':g('fal'),
            'or':g('or')*FEE if g('or') else None}
V={k:cost(v) for k,v in P['video_per_second'].items()}; I={k:cost(v) for k,v in P['image_each'].items()}
d=lambda x,n=2:f'${x:.{n}f}'; rs=lambda x:f'₹{x*112:,.0f} with GST'  # our India price: Rs 112 a credit, GST included
HEAD='''<tr><th>%s</th><th class="o">OpenDirector<small>pay as you go</small></th><th>Higgsfield<small>Ultra, monthly</small></th><th>Magnific<small>Pro, monthly</small></th><th>fal<small>pay as you go</small></th><th>OpenRouter<small>with 5.5%% card fee</small></th></tr>'''
def row(k,c,mul,n=2):
    m,r=k.split('|'); lo=min(round(c[x]*mul,n) for x in C if c[x]); t=f'<tr><td><b>{m}</b><small>{r}</small></td>'
    for x in C:
        if not c[x]: t+='<td class="na">not listed</td>'; continue
        cl=' '.join(filter(None,['o' if x=='od' else '', 'lo' if round(c[x]*mul,n)==lo else '']))
        s=f'<span class="n">{d(c["hf_sale"]*mul,n)} in sale</span>' if x=='hf' and c.get('hf_sale') else ''
        t+=f'<td class="{cl}">{d(c[x]*mul,n)}{s}</td>'
    return t+'</tr>'
def table(first,rows,mul,n=2,rp=17): return f'<table style="--rp:{rp}px">'+HEAD%first+''.join(rows)+'</table>'
hd=lambda k,h,s='':f'<div class="hd"><div><span class="kick">{k}</span><h2>{h}</h2></div>'+(f'<p class="side">{s}</p>' if s else '')+'</div>'
KEY='<span class="key"></span><b>Green = lowest regular price in the row.</b> '
W={}
mini,omni,f26=V['Seedance 2.0 Mini|720p'],V['Gemini Omni Flash 1.2|720p'],V['Seedance 2.6 Flash|720p']
E=P['od_extra']; dr=E['seedance_2_6_flash_480p']+E['upscale_1080p_per_s']; up=E['upscale_1080p_per_s']*60
still=I['GPT Image 2.6|2K, high']['od']; mix=40*mini['od']+5*still
W['cover']='''<section class="s-cover"><div class="glow" style="left:1100px;top:100px;width:760px;height:760px;background:rgba(255,61,139,.22)"></div>
<div class="copy"><div class="lockup"><img class="od" src="assets/logos/od-white.png" alt="OpenDirector"><span class="x">for</span><img class="zu" src="assets/logos/zudo.png" alt=""><span class="zn">Zudo</span></div>
<h1>What your<br>AI videos<br><em>will cost.</em></h1><p class="sub">OpenDirector next to Higgsfield, Magnific, fal and OpenRouter. Same models, same clip length.</p></div>
<div class="ph" style="left:1180px;top:270px;width:290px;height:516px;transform:rotate(-5deg)"><img src="assets/img/animated.jpg" alt="Animated video frame"></div>
<div class="ph" style="left:1420px;top:200px;width:330px;height:587px;transform:rotate(4deg)"><img src="assets/img/talking.jpg" alt="Talking video frame"></div></section>'''

N={'od':'OpenDirector','hf':'Higgsfield','mg':'Magnific','fal':'fal','or':'OpenRouter'}
lab=lambda v,n:d(v,n) if n<3 else f'{v*100:.1f}¢'
def bars(title,sub,vals,n=2,w=760,note=None):
    """vals: [(name,value,isOD,small)] -> horizontal bars, ours pink, others grey."""
    mx=max(v for _,v,_,_ in vals); o=f'<div class="ch"><h3>{title}<small>{sub}</small></h3>'
    for a,v,me,x in vals:
        o+=f'<div class="br {"me" if me else ""}" title="{a}: {d(v,n)}"><span>{a}</span><div><i style="width:{v/mx*w:.0f}px"></i><em>{lab(v,n)}</em>{f"<u>{x}</u>" if x else ""}</div></div>'
    return o+'</div>'
def model(k,mul=10,n=2):
    c=V[k] if k in V else I[k]
    return [(N[x],c[x]*mul,x=='od','') for x in C if c[x]]
def pct(k,x): return round((1-V[k]['od']/V[k][x])*100)
one='One 10-second clip'
SALE='Higgsfield is at its regular monthly price. '
# 2: who costs more, by model
T=6
def cell(o,v):
    if not v: return '<td class="g0">not listed</td>'
    p=(v/o-1)*100
    if abs(p)<=T: return '<td class="g1"><b>=</b>About the same</td>'
    return '<td class="g2"><b>✓</b>We’re cheaper</td>' if p>0 else '<td class="g3"><b>▲</b>We’re costlier</td>'
G=[('Seedance 2.6 Flash',V['Seedance 2.6 Flash|720p']),('Seedance 2.6',V['Seedance 2.6|720p']),('Seedance 2.5',V['Seedance 2.5|720p']),('Omni Flash 1.2',omni),('Seedance 2.0 Mini',mini),('Kling 4.0',V['Kling 4.0|1080p']),('GPT Image 2.6',I['GPT Image 2.6|2K, high']),('Nano Banana 3',I['Nano Banana 3|2K'])]
W['grid']=f"""<section>{hd('All five platforms','Good on <em>Seedance and Omni</em>','OpenDirector against each platform, on monthly plans.')}<div class="body"><table class="grid"><tr><th></th><th>Higgsfield</th><th>Magnific</th><th>fal</th><th>OpenRouter</th></tr>
{''.join(f'<tr><td>{m}</td>'+''.join(cell(c['od'],c[x]) for x in C[1:])+'</tr>' for m,c in G)}
</table><p class="fine">Regular prices on monthly plans, not yearly. “About the same” = within {T}%. Higgsfield is below us on its yearly plans in the sale until 25 December, and on Seedance 2.6 Flash at half price until 3 January 2027. Read {P['read']}.</p></div></section>"""
A,B='Seedance 2.6 Flash|720p','Seedance 2.6|720p'; LESS=min(pct(A,'fal'),pct(B,'fal'))
RB0=round(dr*60*112)
W['s26']=f"""<section>{hd('Seedance 2.6 · newest',f'<em>{LESS}% less</em> than fal')}<div class="body two">
{bars('Seedance 2.6 Flash',one+', 720p',model(A),w=430)}{bars('Seedance 2.6',one+', 720p',model(B),w=430)}
<p class="fine">{SALE}Its half-price sale on 2.6 Flash, until 3 January 2027, is {d(V[A]['hf_sale']*10)}. Read {P['read']}.</p></div></section>"""
A5,B5='Seedance 2.5 Flash|720p','Seedance 2.5|720p'
W['s25']=f"""<section>{hd('Seedance 2.5','Below <em>Higgsfield and fal</em>')}<div class="body two">
{bars('Seedance 2.5 Flash',one+', 720p',model(A5),w=430)}{bars('Seedance 2.5',one+', 720p',model(B5),w=430)}
<p class="fine">{SALE}Magnific’s public price page does not list these. Read {P['read']}.</p></div></section>"""
W['omni']=f"""<section>{hd('Gemini Omni Flash 1.2','The <em>lowest price</em> here')}<div class="body pich"><div class="pic"><img src="assets/img/talking.jpg" alt="A person talking to camera, made with AI"></div>
{bars('People talking to camera',one+', 720p',model('Gemini Omni Flash 1.2|720p'),w=720)}
<p class="fine">{SALE}Magnific’s public price page does not list this model. Read {P['read']}.</p></div></section>"""
W['mini']=f"""<section>{hd('Seedance 2.0 Mini','<em>Half the price</em> of fal')}<div class="body pich"><div class="pic"><img src="assets/img/vo.jpg" alt="B-roll frame from a voiceover video"></div>
{bars('B-rolls for voiceover videos',one+', 720p',[(a,v,m,'only if you use the whole plan' if a=='Higgsfield' else '') for a,v,m,_ in model('Seedance 2.0 Mini|720p')],w=720)}
<p class="fine">{SALE}The next slide shows when its plan pays off. Read {P['read']}.</p></div></section>"""
# break-even: Higgsfield Ultra flat fee against pay-as-you-go
rate=mini['od']*60; be=129/rate; X=lambda m:150+m*26; Y=lambda v:490-v*1.85
W['even']=f"""<section>{hd('Seedance 2.0 Mini · against the Higgsfield Ultra plan',f'Under <em>{int(be)} minutes</em> a month? We cost less')}<div class="body"><svg class="ln" viewBox="0 0 1728 580" role="img" aria-label="Monthly cost: OpenDirector rises {d(rate)} a minute, Higgsfield Ultra is $129 flat">
<rect x="{X(0)}" y="{Y(240)}" width="{X(be)-X(0):.0f}" height="{Y(0)-Y(240):.0f}" fill="#ff3d8b" opacity=".10"/>
{''.join(f'<line x1="{X(0)}" x2="{X(50)}" y1="{Y(v)}" y2="{Y(v)}" stroke="#26262e" stroke-width="2"/><text x="{X(0)-18}" y="{Y(v)+9}" text-anchor="end">${v}</text>' for v in (0,100,200))}
{''.join(f'<text x="{X(m)}" y="{Y(0)+44}" text-anchor="middle">{m}</text>' for m in (0,10,20,30,40,50))}
<text x="{(X(0)+X(50))/2:.0f}" y="{Y(0)+78}" text-anchor="middle">Minutes of video you make in a month</text>
<line x1="{X(0)}" x2="{X(50)}" y1="{Y(129)}" y2="{Y(129)}" stroke="#b9b9c6" stroke-width="5"/>
<line x1="{X(0)}" x2="{X(50)}" y1="{Y(0)}" y2="{Y(50*rate):.0f}" stroke="#ff3d8b" stroke-width="7" stroke-linecap="round"/>
<circle cx="{X(be):.0f}" cy="{Y(129)}" r="13" fill="#fff" stroke="#070708" stroke-width="4"/>
<text class="lb" x="{X(50)+18}" y="{Y(50*rate)+10:.0f}">OpenDirector</text><text class="lb" x="{X(50)+18}" y="{Y(129)+10}">Higgsfield Ultra</text>
<text class="zn" x="{X(be/2):.0f}" y="{Y(240)+44}" text-anchor="middle">We cost less here</text><text class="zn dim" x="{(X(be)+X(50))/2:.0f}" y="{Y(240)+44}" text-anchor="middle">Their plan costs less here</text></svg>
<p class="fine">720p, no retakes. Higgsfield Ultra is $129 a month for 3,000 credits, which make 50 minutes of this model. Read {P['read']}.</p></div></section>"""
up10=(V[A]['od']+E['upscale_1080p_per_s'])*10; K='Kling 4.0|1080p'
k5=V['Kling 4.5 Preview|1080p']; K45=[(a,k5['hf_sale']*10,m,'in sale') if a=='Higgsfield' else (a,v,m,x) for a,v,m,x in model('Kling 4.5 Preview|1080p')]
W['kling']=f"""<section>{hd('Kling','On Kling, <em>we are costlier</em>')}<div class="body"><div class="two">
{bars('Kling 4.0','One 10-second clip, 1080p',model(K),w=430)}
{bars('Kling 4.5 Preview','One 10-second clip, 1080p',K45,w=430)}</div>
<p class="fine">Monthly plans. Higgsfield’s Kling 4.5 sale ends 3 January 2027; its regular price is {d(k5['hf']*10)}, above ours. OpenRouter does not list Kling. For a lower price with us, try Seedance 2.6 Flash: {d(up10)} for 10 seconds, upscaled to 1080p. Read {P['read']}.</p></div></section>"""
GI,SD='GPT Image 2.6|2K, high','Seedream 5.0 Pro|2K'
W['images']=f"""<section>{hd('Pictures','About <em>10 cents</em> or less')}<div class="body two">
{bars('GPT Image 2.6','One picture, 2K, high quality',model(GI,1),3,w=400)}{bars('Seedream 5.0 Pro','One picture, 2K',model(SD,1),3,w=400)}
<p class="fine">GPT Image 2.6 is billed by usage, so this is an estimate. Nano Banana 3 costs less on the other platforms: about 14 cents with us, 3 to 6 cents there. Read {P['read']}.</p></div></section>"""
rb=lambda x:round(x*112)
mm=[('Seedance 2.6 Flash','480p, upscaled to 1080p',dr*60),('Omni Flash 1.2','720p',omni['od']*60),('Seedance 2.0 Mini','720p',mini['od']*60),('Seedance 2.6 Flash','720p',f26['od']*60),('Seedance 2.5','720p',V[B5]['od']*60),('Seedance 2.6','720p',V[B]['od']*60)]
W['minute']=f"""<section>{hd('Your budget',f'One minute, <em>from ₹{RB0}</em>','The model decides the price. Same script, same length.')}<div class="body"><div class="col">
{''.join(f'<div class="cb {"lo" if v<5 else ""}"><em>₹{rb(v):,}</em><i style="height:{v/mm[-1][2]*350:.0f}px"></i><b>{a}</b><span>{q}</span></div>' for a,q,v in mm)}
</div><p class="fine">OpenDirector prices with GST (₹112 a credit). Clips only, no retakes: voice, music and pictures are extra. Read {P['read']}.</p></div></section>"""
W['sources']=f'''<section>{hd('Backup','Where the <em>prices come from</em>')}<div class="body"><table class="src">
<tr><td>OpenDirector</td><td>Live price list in the app. 1 credit = $1 before tax. In India, ₹112 with GST. <a href="https://opendirector.co/pricing">opendirector.co/pricing</a></td></tr>
<tr><td>Higgsfield</td><td>Credits quoted by Higgsfield for a 10-second clip × $129 ÷ 3,000 credits (Ultra, monthly, after the first-month offer). <a href="https://higgsfield.ai/pricing.md">higgsfield.ai/pricing.md</a></td></tr>
<tr><td>Magnific</td><td>Credits on its price page × ₹7,350 ÷ 125,000 credits (Pro, monthly, before tax). <a href="https://www.magnific.com/pricing">magnific.com/pricing</a></td></tr>
<tr><td>fal</td><td>Price on each model’s page. Seedance is billed by tokens: width × height × 24 ÷ 1,024 for each second. <a href="https://fal.ai/models">fal.ai/models</a></td></tr>
<tr><td>OpenRouter</td><td>Model price + the 5.5% fee for adding credits by card. <a href="https://openrouter.ai/pricing">openrouter.ai/pricing</a></td></tr>
</table><p class="fine">All read on {P['read']}. Every dollar price is before tax. Higgsfield is its US price; India can differ. Magnific is converted at $1 = ₹{INR}. Clips made from text or pictures, with sound where the model makes it. Using a video as a reference is priced differently on every platform. These prices change often, so check again before you budget.</p></div></section>'''
W['start']='''<section><div class="glow" style="left:1000px;top:500px;width:800px;height:500px;background:rgba(255,61,139,.16)"></div>'''+hd('Next step','Start with <em>one of each format</em>')+'''<div class="body"><div class="st">
<div><p class="no">1</p><h3>Send four scripts</h3><p>One for each format you make: voiceover, talking, animated and drama.</p></div>
<div><p class="no">2</p><h3>Make them on OpenDirector</h3><p>Pick the model that suits each script, so you see the quality and the real bill.</p></div>
<div><p class="no">3</p><h3>Compare the bill</h3><p>Put it next to what the same four videos cost you today. Then decide.</p></div>
</div><a class="link" href="https://opendirector.co">opendirector.co</a></div></section>'''

W['all']=f"""<section>{hd('Backup','All <em>video prices</em>')}<div class="body"><div class="allp">{table("10-second clip",[row(k,V[k],10) for k in V],10,rp=1)}</div>
<p class="fine">{KEY}Read {P['read']}.</p></div></section>"""
order=['cover','grid','s26','s25','omni','mini','even','kling','images','minute','start','all','sources']
for f in (R/'src/slides').glob('*.html'):
    if f.stem not in order: f.unlink()
for k in order: (R/f'src/slides/{k}.html').write_text(W[k])
(R/'src/deck.json').write_text(json.dumps({'title':'OpenDirector for Zudo · AI video prices','meta':'OpenDirector · Prices for Zudo · 23 Dec 2026','order':order,'sections':[{'name':'Intro','start':'cover'},{'name':'Compare','start':'grid'},{'name':'Your budget','start':'minute'},{'name':'Next step','start':'start'},{'name':'Backup','start':'all'}]},indent=1))
