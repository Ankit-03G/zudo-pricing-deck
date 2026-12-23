"""Write src/slides/*.html and deck.json from src/prices.json. Then run build.py."""
import json, pathlib
R=pathlib.Path(__file__).parent; P=json.loads((R/'src/prices.json').read_text())
INR=P['inr']; HF=129/3000; MG=7350/112500/INR; LP=8999/45000/INR; FEE=1.055
C=['od','hf','mg','lp','fal','or']; NA={'mg':'no price shown','lp':'not checked yet','or':'not listed'}
def cost(v):
    g=lambda k:(v[k] if k in v else (v[k+'_tok'][0]*v[k+'_tok'][1]/1000 if k+'_tok' in v else None))
    return {'od':v['od'],'hf':v['hf_cr']*HF,
            'mg':v['mg_cr']*MG if 'mg_cr' in v else None,'lp':v['lp_cr']*LP if 'lp_cr' in v else None,'fal':g('fal'),
            'or':g('or')*FEE if g('or') else None}
V={k:cost(v) for k,v in P['video_per_second'].items()}; I={k:cost(v) for k,v in P['image_each'].items()}
d=lambda x,n=2:f'${x:.{n}f}'; rs=lambda x:f'₹{x*112:,.0f} with GST'  # our India price: Rs 112 a credit, GST included
HEAD='''<tr><th>%s</th><th class="o">OpenDirector<small>pay as you go</small></th><th>Higgsfield<small>Ultra, monthly</small></th><th>Magnific<small>Pro, monthly</small></th><th>Lemonpeel<small>Director, monthly</small></th><th>fal<small>pay as you go</small></th><th>OpenRouter<small>with 5.5%% card fee</small></th></tr>'''
def row(k,c,mul,n=2):
    m,r=k.split('|'); lo=min(round(c[x]*mul,n) for x in C if c[x]); t=f'<tr><td><b>{m}</b><small>{r}</small></td>'
    for x in C:
        if not c[x]: t+=f'<td class="na">{NA[x]}</td>'; continue
        cl=' '.join(filter(None,['o' if x=='od' else '', 'lo' if round(c[x]*mul,n)==lo else '']))
        t+=f'<td class="{cl}">{d(c[x]*mul,n)}</td>'
    return t+'</tr>'
def table(first,rows,mul,n=2,rp=17): return f'<table style="--rp:{rp}px">'+HEAD%first+''.join(rows)+'</table>'
hd=lambda k,h,s='':f'<div class="hd"><div><span class="kick">{k}</span><h2>{h}</h2></div>'+(f'<p class="side">{s}</p>' if s else '')+'</div>'
KEY='<span class="key"></span><b>Green = lowest regular price in the row.</b> '
W={}
mini,omni,f26=V['Seedance 2.0 Mini|720p'],V['Gemini Omni Flash 1.2|720p'],V['Seedance 2.6 Flash|720p']
E=P['od_extra']; dr=E['seedance_2_6_flash_480p']+E['upscale_1080p_per_s']; up=E['upscale_1080p_per_s']*60
W['cover']='''<section class="s-cover"><div class="glow" style="left:1100px;top:100px;width:760px;height:760px;background:rgba(255,61,139,.22)"></div>
<div class="copy"><div class="lockup"><img class="od" src="assets/logos/od-white.png" alt="OpenDirector"><span class="x">for</span><img class="zu" src="assets/logos/zudo.png" alt=""><span class="zn">Zudo</span></div>
<h1>What your<br>AI videos<br><em>will cost.</em></h1><p class="sub">OpenDirector next to Higgsfield, Magnific, Lemonpeel, fal and OpenRouter. Same models, same clip length.</p></div>
<div class="ph" style="left:1180px;top:270px;width:290px;height:516px;transform:rotate(-5deg)"><img src="assets/img/animated.jpg" alt="Animated video frame"></div>
<div class="ph" style="left:1420px;top:200px;width:330px;height:587px;transform:rotate(4deg)"><img src="assets/img/talking.jpg" alt="Talking video frame"></div></section>'''

N={'od':'OpenDirector','hf':'Higgsfield','mg':'Magnific','lp':'Lemonpeel','fal':'fal','or':'OpenRouter'}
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
SALE='First-month offers are not counted. '
# 2: who costs more, by model
T=6
def cell(o,v,x):
    if not v: return f'<td class="g0">{NA[x]}</td>'
    p=(v/o-1)*100
    if abs(p)<=T: return '<td class="g1"><b>=</b>About the same</td>'
    return '<td class="g2"><b>✓</b>We’re cheaper</td>' if p>0 else '<td class="g3"><b>▲</b>We’re costlier</td>'
G=[('Seedance 2.6 Flash',V['Seedance 2.6 Flash|720p']),('Seedance 2.6',V['Seedance 2.6|720p']),('Seedance 2.5',V['Seedance 2.5|720p']),('Omni Flash 1.2',omni),('Seedance 2.0 Mini',mini),('Kling 4.0',V['Kling 4.0|1080p']),('Kling 4.5 Preview',V['Kling 4.5 Preview|1080p']),('Seedream 5.0 Pro',I['Seedream 5.0 Pro|2K']),('Nano Banana 3',I['Nano Banana 3|2K'])]
W['grid']=f"""<section>{hd('All six platforms','Good on <em>Seedance and Omni</em>','OpenDirector against each platform, on monthly plans.')}<div class="body"><table class="grid"><tr><th></th><th>Higgsfield</th><th>Magnific</th><th>Lemonpeel</th><th>fal</th><th>OpenRouter</th></tr>
{''.join(f'<tr><td>{m}</td>'+''.join(cell(c['od'],c[x],x) for x in C[1:])+'</tr>' for m,c in G)}
</table><p class="fine">{SALE}“About the same” = within {T}%. Lemonpeel’s credits were read on 16 Dec. The proof for each model is at the end. Read {P['read']}.</p></div></section>"""
A,B='Seedance 2.6 Flash|720p','Seedance 2.6|720p'; LESS=min(pct(A,'fal'),pct(B,'fal'))
RB0=round(dr*60*112)
W['s26']=f"""<section>{hd('Seedance 2.6 · newest',f'<em>{LESS}% less</em> than fal')}<div class="body two">
{bars('Seedance 2.6 Flash',one+', 720p',model(A),w=430)}{bars('Seedance 2.6',one+', 720p',model(B),w=430)}
<p class="fine">{SALE}Read {P['read']}.</p></div></section>"""
A5,B5='Seedance 2.5 Flash|720p','Seedance 2.5|720p'
W['s25']=f"""<section>{hd('Seedance 2.5','Below <em>Higgsfield and fal</em>')}<div class="body two">
{bars('Seedance 2.5 Flash',one+', 720p',model(A5),w=430)}{bars('Seedance 2.5',one+', 720p',model(B5),w=430)}
<p class="fine">{SALE}Magnific shows no 720p price for these. Read {P['read']}, Lemonpeel on 16 Dec.</p></div></section>"""
W['omni']=f"""<section>{hd('Gemini Omni Flash 1.2','The <em>lowest price</em> here')}<div class="body pich"><div class="pic"><img src="assets/img/talking.jpg" alt="A person talking to camera, made with AI"></div>
{bars('People talking to camera',one+', 720p',model('Gemini Omni Flash 1.2|720p'),w=720)}
<p class="fine">{SALE}Magnific shows no price for this model. Read {P['read']}, Lemonpeel on 16 Dec.</p></div></section>"""
W['mini']=f"""<section>{hd('Seedance 2.0 Mini','<em>Half the price</em> of fal')}<div class="body pich"><div class="pic"><img src="assets/img/vo.jpg" alt="B-roll frame from a voiceover video"></div>
{bars('B-rolls for voiceover videos',one+', 720p',model('Seedance 2.0 Mini|720p'),w=720)}
<p class="fine">{SALE}Magnific shows no price for this model. Read {P['read']}, Lemonpeel on 16 Dec.</p></div></section>"""
up10=(V[A]['od']+E['upscale_1080p_per_s'])*10; K='Kling 4.0|1080p'
W['kling']=f"""<section>{hd('Kling','On Kling 4.0, <em>we are costlier</em>')}<div class="body"><div class="two">
{bars('Kling 4.0','One 10-second clip, 1080p',model(K),w=430)}
{bars('Kling 4.5 Preview','One 10-second clip, 1080p',model('Kling 4.5 Preview|1080p'),w=430)}</div>
<p class="fine">{SALE}On Kling 4.5 we are below Higgsfield, above Magnific and fal. OpenRouter does not list Kling. For a lower price with us, try Seedance 2.6 Flash: {d(up10)} for 10 seconds, upscaled to 1080p. Read {P['read']}, Lemonpeel on 16 Dec.</p></div></section>"""
SD,NB='Seedream 5.0 Pro|2K','Nano Banana 3|2K'; g6=0.22; gh=2*HF
W['images']=f"""<section>{hd('Pictures','Use <em>Seedream</em> with us')}<div class="body two tight">
{bars('Seedream 5.0 Pro','One picture, 2K',model(SD,1),3,w=400)}{bars('Nano Banana 3','One picture, 2K',model(NB,1)[:4],3,w=400)}
<p class="fine">{SALE}Nano Banana 3 costs more with us: 14.2 cents is our average bill, the app’s button says 9.1. fal and OpenRouter also cost less there, about 5 to 6 cents. GPT Image 2.6 at 2K high costs more with us too: {g6*100:.0f} cents on our button, {gh*100:.1f} on Higgsfield’s. Read {P['read']}, Lemonpeel on 16 Dec.</p></div></section>"""
rb=lambda x:round(x*112)
mm=[('Seedance 2.6 Flash','480p, upscaled to 1080p',dr*60),('Omni Flash 1.2','720p',omni['od']*60),('Seedance 2.0 Mini','720p',mini['od']*60),('Seedance 2.6 Flash','720p',f26['od']*60),('Seedance 2.5','720p',V[B5]['od']*60),('Seedance 2.6','720p',V[B]['od']*60)]
W['minute']=f"""<section>{hd('Your budget',f'One minute, <em>from ₹{RB0}</em>','The model decides the price. Same script, same length.')}<div class="body"><div class="col">
{''.join(f'<div class="cb {"lo" if v<5 else ""}"><em>₹{rb(v):,}</em><i style="height:{v/mm[-1][2]*350:.0f}px"></i><b>{a}</b><span>{q}</span></div>' for a,q,v in mm)}
</div><p class="fine">OpenDirector prices with GST (₹112 a credit). Clips only, no retakes: voice, music and pictures are extra. Read {P['read']}.</p></div></section>"""
W['sources']=f'''<section>{hd('Backup','Where the <em>prices come from</em>')}<div class="body"><table class="src">
<tr><td>OpenDirector</td><td>Credits on the Generate button in the app. 1 credit = $1 before tax. In India, ₹112 with GST. <a href="https://opendirector.co/pricing">opendirector.co/pricing</a></td></tr>
<tr><td>Higgsfield</td><td>Regular credits on its Generate button (the crossed-out number when it shows two) × $129 ÷ 3,000 credits. That is Ultra, monthly, at the price it renews at. <a href="https://higgsfield.ai/pricing">higgsfield.ai/pricing</a></td></tr>
<tr><td>Magnific</td><td>Credits on its price page × ₹7,350 ÷ 112,500 credits (Pro, monthly, before tax). Its Generate screen hides the credits unless you have a paid plan. <a href="https://www.magnific.com/pricing">magnific.com/pricing</a></td></tr>
<tr><td>Lemonpeel</td><td>Credits on its Generate button, read on 16 Dec, × ₹8,999 ÷ 45,000 credits (Director, monthly, before tax). Its Enterprise rate is about half of that. <a href="https://www.lemonpeel.ai/pricing">lemonpeel.ai/pricing</a></td></tr>
<tr><td>fal</td><td>Price on each model’s page. Seedance is billed by tokens: width × height × 24 ÷ 1,024 for each second. <a href="https://fal.ai/models">fal.ai/models</a></td></tr>
<tr><td>OpenRouter</td><td>Model price + 5.5%. The fee is charged when you buy credits by card, so it is added to every price here. <a href="https://openrouter.ai/pricing">openrouter.ai/pricing</a></td></tr>
</table><p class="fine">All read on {P['read']}, except Lemonpeel’s credits (16 Dec). Every dollar price is before tax. Magnific and Lemonpeel are converted at $1 = ₹{INR}. Clips made from text or pictures, with sound where the model makes it. Using a video as a reference is priced differently on every platform. These prices change often, so check again before you budget.</p></div></section>'''
W['start']='''<section><div class="glow" style="left:1000px;top:500px;width:800px;height:500px;background:rgba(255,61,139,.16)"></div>'''+hd('Next step','Start with <em>one of each format</em>')+'''<div class="body"><div class="st">
<div><p class="no">1</p><h3>Send four scripts</h3><p>One for each format you make: voiceover, talking, animated and drama.</p></div>
<div><p class="no">2</p><h3>Make them on OpenDirector</h3><p>Pick the model that suits each script, so you see the quality and the real bill.</p></div>
<div><p class="no">3</p><h3>Compare the bill</h3><p>Put it next to what the same four videos cost you today. Then decide.</p></div>
</div><a class="link" href="https://opendirector.co">opendirector.co</a></div></section>'''

W['all']=f"""<section>{hd('Backup','All <em>video prices</em>')}<div class="body"><div class="allp">{table("10-second clip",[row(k,V[k],10) for k in V],10,rp=1)}</div>
<p class="fine">{KEY}Read {P['read']}, Lemonpeel on 16 Dec.</p></div></section>"""
# proof: a real capture from each platform, and the sum
nm=lambda x:f'{x:,.0f}' if x==int(x) else f'{x:g}'
def card(name,img,sm,res,cls='',no='No price shown'):
    pic=f'<img src="assets/proof/{img}.jpg" alt="{name} screen">' if img else f'<p class="np">{no}</p>'
    return f'<div class="pf {cls}"><div class="pt"><b>{name}</b><em>{res}</em></div>{pic}<p>{sm}</p></div>'
FT={'26':1,'26f':1}
def proof(s,key,title,res):
    v=P['video_per_second'][key]; c=V[key]; h=v['hf_cr']*10
    o=card(N['od'],'d_'+s,f"{c['od']*10:.2f} credits × $1",d(c['od']*10),'me')
    o+=card(N['hf'],'h_'+s,f"{nm(h)} credits × $129 ÷ 3,000",d(c['hf']*10))
    o+=card(N['mg'],'m_'+s,f"{nm(v['mg_cr']*10)} credits for 10 s × ₹7,350 ÷ 112,500 = ₹{v['mg_cr']*10*7350/112500:,.0f}",d(c['mg']*10)) if 'mg_cr' in v else card(N['mg'],'','It shows no price for this model at this size.','–')
    o+=card(N['lp'],'',f"{nm(round(v['lp_cr']*10))} credits × ₹8,999 ÷ 45,000 = ₹{v['lp_cr']*10*8999/45000:,.0f}",d(c['lp']*10),no=f"“Generate ({nm(round(v['lp_cr']*10))} credits)”, read in its app on 16 Dec" if s!='25' else 'Generate button read in its app on 16 Dec: 2,365 credits for 5 seconds') if 'lp_cr' in v else card(N['lp'],'','We have not read its price for this model yet.','–',no='Not checked yet')
    o+=card(N['fal'],'f_'+s,f"${v['fal_tok'][0]} × 216 (10 s of 720p is 216,000 tokens)" if 'fal_tok' in v else f"${v['fal']} × 10 seconds",d(c['fal']*10))
    if 'or_tok' in v: q=f"${round(v['or_tok'][0]*21.6,5)} × 10 seconds + 5.5% card fee"
    elif 'or' in v: q='$0.3475 for 5 seconds × 2 + 5.5% card fee'
    o+=card(N['or'],'o_'+s,q,d(c['or']*10)) if c['or'] else card(N['or'],'','It does not list Kling.','–')
    return f"""<section>{hd('Proof · 10-second clip, '+res,title)}<div class="body"><div class="pg">{o}</div></div></section>"""
PF=[('26f',A,'Seedance 2.6 Flash','720p'),('26',B,'Seedance 2.6','720p'),('25f',A5,'Seedance 2.5 Flash','720p'),('25',B5,'Seedance 2.5','720p'),('omni','Gemini Omni Flash 1.2|720p','Omni Flash 1.2','720p'),('mini','Seedance 2.0 Mini|720p','Seedance 2.0 Mini','720p'),('k4',K,'Kling 4.0','1080p'),('k45','Kling 4.5 Preview|1080p','Kling 4.5 Preview','1080p')]
for s,k,ti,r in PF: W['p_'+s]=proof(s,k,ti,r)
W['p_plans']=f"""<section>{hd('Proof · plans','What <em>one credit</em> costs')}<div class="body"><div class="pg five">
{card(N['od'],'p_od','₹11,200 ÷ 100 credits = ₹112 with GST','$1','me')}{card(N['hf'],'p_hf','$129 (the renewal price) ÷ 3,000 credits','4.3¢')}{card(N['mg'],'p_mg','₹7,350 ÷ 112,500 credits = ₹0.065','0.07¢')}{card(N['lp'],'p_lp','₹8,999 ÷ 45,000 credits = ₹0.20','0.22¢')}{card(N['or'],'p_or','Fee on buying credits, so we add it to every OpenRouter price','+5.5%')}
</div><p class="fine">A credit is a different size on each platform, so compare the clip price, not the credit price. fal has no credits: it charges dollars. Read {P['read']}.</p></div></section>"""
s=I[SD]; n=I[NB]
W['p_img']=f"""<section>{hd('Proof · one 2K picture','Seedream and <em>Nano Banana</em>')}<div class="body"><div class="pg">
{card('OpenDirector · Seedream','d_sd','0.1 credits × $1','10.0¢','me')}{card('Higgsfield · Seedream','h_sd','3 credits × $129 ÷ 3,000',f"{s['hf']*100:.1f}¢")}{card('OpenRouter · Seedream','o_sd','$0.090 + 5.5% card fee',f"{s['or']*100:.1f}¢")}
{card('fal · Seedream','f_sd','$0.135 for a 2048 × 2048 picture','13.5¢')}{card('Higgsfield · Nano Banana 3','h_nb','1.75 credits × $129 ÷ 3,000',f"{n['hf']*100:.1f}¢")}{card('Lemonpeel · Nano Banana 3','l_nb','51 credits × ₹8,999 ÷ 45,000 = ₹10.2',f"{n['lp']*100:.1f}¢")}
</div></div></section>"""
order=['cover','grid','s26','s25','omni','mini','kling','images','minute','start','all','p_plans','p_26f','p_26','p_25f','p_25','p_omni','p_mini','p_k4','p_k45','p_img','sources']
for f in (R/'src/slides').glob('*.html'):
    if f.stem not in order: f.unlink()
for k in order: (R/f'src/slides/{k}.html').write_text(W[k])
(R/'src/deck.json').write_text(json.dumps({'title':'OpenDirector for Zudo · AI video prices','meta':'OpenDirector · Prices for Zudo · 23 Dec 2026','order':order,'sections':[{'name':'Intro','start':'cover'},{'name':'Compare','start':'grid'},{'name':'Your budget','start':'minute'},{'name':'Next step','start':'start'},{'name':'Backup','start':'all'},{'name':'Proof','start':'p_plans'}]},indent=1))
