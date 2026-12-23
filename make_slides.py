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
def card(img,t,m,r,p,main=''):
    return f'<div class="{"main" if main else ""}"><div class="im"><img class="{img}" src="assets/img/{img}.jpg" alt="">'+(f'<span>{main}</span>' if main else '')+f'</div><div class="t"><h3>{t}</h3><p class="m">{m}</p><p class="r">{r}</p><p class="p">{d(p)}<small>a minute · {rs(p)}</small></p></div></div>'
W['formats']=f'''<section>{hd('The short answer','Which model for <em>each format</em>')}<div class="body"><div class="fc">
{card('vo','Voiceover with B-rolls','Seedance 2.0 Mini','720p',mini['od']*60,'Most of your videos')}
{card('talking','Talking head, UGC, podcast, newsroom','Gemini Omni Flash 1.2','720p, speaks the lines itself',omni['od']*60)}
{card('animated','Animated','Gemini Omni Flash 1.2','720p, from a picture of the scene',omni['od']*60)}
{card('drama','Drama and action','Seedance 2.6 Flash','Made at 480p, upscaled to 1080p',dr*60)}
</div><p class="fine">OpenDirector prices, {P['read']}. 1 credit = $1 before tax, ₹112 with GST. Clips only: images, voiceover, music and retakes are extra. Upscaling the 720p formats to 1080p adds about {d(up)} a minute.</p></div></section>'''
W['newest']=f'''<section>{hd('Video models · newest','Price of one <em>10-second clip</em>',f"Around 45% less than fal on Seedance. Lowest of all on Omni Flash 1.2.")}<div class="body">
{table('Model',[row(k,V[k],10) for k in list(V)[:6]],10,rp=13)}
<p class="fine">{KEY}Higgsfield’s Seedance 2.6 Flash is half price until 3 January 2027; the regular price is worked out from that offer. “Not listed” = no price on Magnific’s public price page. Prices read {P['read']}.</p></div></section>'''
W['others']=f'''<section>{hd('Video models · other Seedance and Kling','Price of one <em>10-second clip</em>','Kling costs less on other platforms. For most of your formats, Seedance 2.0 Mini or Omni does the job for less than any Kling price here.')}<div class="body">
{table('Model',[row(k,V[k],10) for k in list(V)[6:]],10,rp=19)}
<p class="fine">{KEY}Kling 4.5 is 68% off on Higgsfield until 3 January 2027; the regular price is worked out from that offer. “Not listed” = no price on that platform’s public price list. Prices read {P['read']}.</p></div></section>'''
W['images']=f'''<section>{hd('Image models','Price of <em>one image</em>','Use GPT Image 2.6 for stills: the lowest price here. Nano Banana 3 costs less on the other platforms.')}<div class="body">
{table('Model',[row(k,I[k],1,3) for k in I],1,3,rp=30)}
<p class="fine">{KEY}GPT Image 2.6 is billed by usage, so its price is an estimate for one high-quality 2K image. OpenDirector’s Nano Banana 3 price is the average real bill for a week of images. For fal and OpenRouter it is the picture alone: the model’s thinking and your reference images add to it. Magnific lists GPT Image 2.6 at medium quality only. Prices read {P['read']}.</p></div></section>'''
W['vo']=f'''<section>{hd('Voiceover with B-rolls','Your main format, <em>at three prices</em>')}<div class="body"><div class="vo"><div class="pic"><img src="assets/img/vo.jpg" alt="Voiceover video frame"></div><div>
<div class="op pk"><div><h3>Clips and still images <i>· lowest cost</i></h3><p>40 seconds of Seedance 2.0 Mini clips at 720p. The other 20 seconds are 5 GPT Image 2.6 stills with a slow zoom or pan added in the edit.</p></div><div class="v">{d(mix)}<small>{rs(mix)}</small></div></div>
<div class="op"><div><h3>All clips, Seedance 2.0 Mini <i>· our usual pick</i></h3><p>Every shot moves. 720p, 4 to 15 seconds a clip, and it keeps the same person or product from your reference pictures.</p></div><div class="v">{d(mini['od']*60)}<small>{rs(mini['od']*60)}</small></div></div>
<div class="op"><div><h3>All clips, Seedance 2.6 Flash <i>· newest</i></h3><p>The latest Flash model at 720p. Use it for the shots where Mini is not good enough.</p></div><div class="v">{d(f26['od']*60)}<small>{rs(f26['od']*60)}</small></div></div>
</div></div><p class="fine">For 1 minute of finished video with no retakes. Dollar prices are before tax. Voiceover and music are extra. Upscaling to 1080p adds about {d(up)} a minute.</p></div></section>'''
def bars(t,s,vals):
    mx=12.4; o=f'<div><h3>{t}<small>{s}</small></h3>'
    for n,v,x in vals:
        o+=f'<div class="b {"od" if n=="OpenDirector" else ""} {"na" if not v else ""}"><span>{n}</span><div>'+(f'<i style="width:{v/mx*470:.0f}px"></i><em>{d(v)}</em>' if v else f'<em>{x}</em>')+'</div></div>'
    return o+'</div>'
N={'od':'OpenDirector','hf':'Higgsfield','mg':'Magnific','fal':'fal','or':'OpenRouter'}
L=lambda c,od=None:[(N[x],(od if x=='od' and od else c[x]) and (od if x=='od' and od else c[x])*60,'not listed') for x in C]
W['minute']=f'''<section>{hd('Format by format','What <em>1 minute</em> costs on each')}<div class="body"><div class="bg">
{bars('Voiceover with B-rolls','Seedance 2.0 Mini, 720p',L(mini))}
{bars('Talking head, UGC, podcast','Omni Flash 1.2, 720p',L(omni))}
{bars('Animated','Omni Flash 1.2, 720p',L(omni))}
{bars('Drama and action','Seedance 2.6 Flash',L(f26,dr))}
</div><p class="fine">Drama: OpenDirector is 480p upscaled to 1080p. The other four don’t list 480p for this model, so theirs is 720p with no upscale. At 720p, OpenDirector is {d(f26['od']*60)}. Higgsfield is at its regular price; its sale price until 3 January 2027 is {d(f26['hf_sale']*60)}. Prices read {P['read']}.</p></div></section>'''
W['plans']=f'''<section>{hd('Plans and credits','What you pay <em>before you start</em>')}<div class="body"><table style="--rp:26px;font-size:28px">
<tr><th></th><th class="o">OpenDirector</th><th>Higgsfield<small>Ultra</small></th><th>Magnific<small>Pro</small></th><th>fal</th><th>OpenRouter</th></tr>
<tr><td><b>Monthly fee</b></td><td class="o">None<span class="n">plans are optional</span></td><td>$129</td><td>₹7,350 + tax</td><td>None</td><td>None</td></tr>
<tr><td><b>Unused credits</b></td><td class="o">No monthly plan to use up<span class="n">buy credits one time</span></td><td>Expire each month</td><td>Don’t roll over</td><td class="na">no plan</td><td class="na">no plan</td></tr>
<tr><td><b>1 minute of Seedance 2.0 Mini</b></td><td class="o">{d(mini['od']*60)}</td><td>{d(mini['hf']*60)}<span class="n">if you use every credit</span></td><td class="na">not listed</td><td>{d(mini['fal']*60)}</td><td>{d(mini['or']*60)}</td></tr>
<tr><td><b>Same, if half the plan goes unused</b></td><td class="o">{d(mini['od']*60)}</td><td>{d(mini['hf']*120)}</td><td class="na">not listed</td><td>{d(mini['fal']*60)}</td><td>{d(mini['or']*60)}</td></tr>
</table><p class="fine">Monthly plans are shown because on OpenDirector you can buy credits one time, with no plan. <b>Paying Higgsfield or Magnific for a full year brings their price per credit down</b>, and Higgsfield has a Christmas sale on yearly plans right now. Terms read {P['read']}.</p></div></section>'''
W['sources']=f'''<section>{hd('How we worked it out','Check <em>every number</em>')}<div class="body"><table class="src">
<tr><td>OpenDirector</td><td>Live price list in the app. 1 credit = $1 before tax. In India, ₹112 with GST. <a href="https://opendirector.co/pricing">opendirector.co/pricing</a></td></tr>
<tr><td>Higgsfield</td><td>Credits quoted by Higgsfield for a 10-second clip × $129 ÷ 3,000 credits (Ultra, monthly, after the first-month offer). <a href="https://higgsfield.ai/pricing.md">higgsfield.ai/pricing.md</a></td></tr>
<tr><td>Magnific</td><td>Credits on its price page × ₹7,350 ÷ 125,000 credits (Pro, monthly, before tax). <a href="https://www.magnific.com/pricing">magnific.com/pricing</a></td></tr>
<tr><td>fal</td><td>Price on each model’s page. Seedance is billed by tokens: width × height × 24 ÷ 1,024 for each second. <a href="https://fal.ai/models">fal.ai/models</a></td></tr>
<tr><td>OpenRouter</td><td>Model price + the 5.5% fee for adding credits by card. <a href="https://openrouter.ai/pricing">openrouter.ai/pricing</a></td></tr>
</table><p class="fine">All read on {P['read']}. Every dollar price is before tax. Higgsfield is its US price; India can differ. Magnific is converted at $1 = ₹{INR}. Clips made from text or pictures, with sound where the model makes it. Using a video as a reference is priced differently on every platform. These prices change often, so check again before you budget.</p></div></section>'''
W['start']='''<section><div class="glow" style="left:1000px;top:500px;width:800px;height:500px;background:rgba(255,61,139,.16)"></div>'''+hd('Next step','Start with <em>one of each format</em>')+'''<div class="body"><div class="st">
<div><p class="no">1</p><h3>Send four scripts</h3><p>One for each format you make: voiceover, talking, animated and drama.</p></div>
<div><p class="no">2</p><h3>Make them on OpenDirector</h3><p>Use the model we picked for each format, so you see the quality and the real bill.</p></div>
<div><p class="no">3</p><h3>Compare the bill</h3><p>Put it next to what the same four videos cost you today. Then decide.</p></div>
</div><a class="link" href="https://opendirector.co">opendirector.co</a></div></section>'''
order=['cover','formats','vo','minute','newest','others','images','plans','sources','start']
for k in order: (R/f'src/slides/{k}.html').write_text(W[k])
(R/'src/deck.json').write_text(json.dumps({'title':'OpenDirector for Zudo · AI video prices','meta':'OpenDirector · Prices for Zudo · 23 Dec 2026','order':order,'sections':[{'name':'Intro','start':'cover'},{'name':'Your formats','start':'formats'},{'name':'Price comparison','start':'newest'},{'name':'Plans','start':'plans'},{'name':'Sources','start':'sources'},{'name':'Next step','start':'start'}]},indent=1))
for n,T,m in (('video $/10s',V,10),('image',I,1)):
    print(n)
    for k,c in T.items(): print(f'{k:34}',{x:round(c[x]*m,3) for x in c if c[x]}, 'OD vs', {x:f'{(c["od"]/c[x]-1)*100:+.0f}%' for x in C[1:] if c[x]})
