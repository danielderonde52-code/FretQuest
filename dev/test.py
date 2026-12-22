"""FretQuest rooktest. Gebruik:  python3 dev/test.py   (vereist: pip install playwright, en een Chromium)
Laadt index.html in een headless browser en controleert theorie, oefeningen, uitleg, telefoonopmaak en rondleiding.
Eindigt met 'ALLES GOED' of een lijst fouten (exitcode 1)."""
import asyncio, os, sys
from playwright.async_api import async_playwright
URL = 'file://' + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html')
fails = []
def check(name, ok, info=''):
    print(('ok   ' if ok else 'FOUT ') + name + (' ' + str(info) if info and not ok else ''))
    if not ok: fails.append(name)

THEORY = """()=>{const h=__hk,bad=[];let n=0;
  const LC={all:1,pos:5,nps:7,set:4,str:6};
  for(const fid of Object.keys(h.F))for(let root=0;root<12;root++)for(const t of Object.keys(LC)){
    if(t==='nps'&&h.F[fid].iv.length!==7)continue;
    for(let i=0;i<LC[t];i++){let L;try{L=h.getLens(fid,root,{t,i});}catch(e){bad.push('exception '+fid+root+t+i+': '+e.message);continue;}
      n++;if(!L.notes.length&&t!=='set')bad.push('leeg '+fid+' '+root+' '+t+i);
      for(const x of L.notes){const iv=((h.OPEN[x.s]+x.f-root)%12+12)%12;
        if(iv!==x.iv||!h.F[fid].iv.includes(iv))bad.push('verkeerde noot '+fid+root+t+i);if(x.f<0)bad.push('fret<0 '+fid+root+t+i);}}}
  return{n,bad:bad.slice(0,8)};}"""
DRILLS = """()=>{const h=__hk,bad=[];let n=0;
  const mats=['pow','chr','maj','min','dim','aug','maj7','dom7','m7','m7b5','pmin','pmaj','blues','ion','dor','phr','lyd','mix','aeo','loc','hmin','phd'];
  for(const d of Object.keys(h.DR)){if(h.DR[d].jam)continue;
    for(const fid of (h.DR[d].free?['maj']:mats))for(const t of (h.DR[d].nolens||h.DR[d].free?['all']:h.DR[d].fixlens?['pos']:['all','pos','set','str','nps'])){
      if(t==='set'&&h.F[fid].iv.length!==3)continue;if(t==='nps'&&h.F[fid].iv.length!==7)continue;
      Object.assign(h.run,{drill:d,fid,lens:{t,i:0},rk:true,rp:true,hint:true,ear:h.DR[d].ear?{root:3,last:null}:null,key:d});
      for(let k=0;k<6;k++){let q;try{q=h.DR[d].make();}catch(e){bad.push(d+' '+fid+' '+t+': '+e.message);break;}n++;
        if(q.type==='choice'&&q.choices.filter(c=>c.ok).length!==1)bad.push(d+' '+fid+' niet precies een goed antwoord');
        if(q.type==='tap'&&!q.targets.length)bad.push(d+' '+fid+' '+t+' geen doelen');
        if(q.type==='play'&&!q.seq.length)bad.push(d+' '+fid+' '+t+' lege reeks');}}}
  /* dichtstbijzijnde drieklank: alleen diatonische majeur- en mineurakkoorden, elke ligging klopt, de kortste weg is echt de kortste */
  for(const q of ['maj','min'])for(const sch of h.SCH[q])for(const [v,k] of sch)for(const iv of h.F[k].iv)if(!h.F[q==='maj'?'ion':'aeo'].iv.includes((v+iv)%12))bad.push('schema buiten de toonsoort '+q+v+k);
  for(const q of ['maj','min'])for(let r=0;r<12;r++)for(let a=0;a<4;a++){const V=h.triV(r,q,a);if(V.length<3)bad.push('te weinig liggingen '+q+r+a);
    for(const v of V){n++;if(v.some((x,i)=>x.s!==a+i)||v.map(x=>((h.OPEN[x.s]+x.f-r)%12+12)%12).sort((x,y)=>x-y).join()!==h.F[q].iv.join())bad.push('ligging '+q+r+a);}}
  Object.assign(h.run,{drill:'dicht',rk:true,rp:false,hint:true,dk:null});
  for(const q of ['maj','min'])for(let a=0;a<4;a++)for(let k=0;k<40;k++){h.run.fid=q;h.run.lens={t:'set',i:a};h.run.dk=null;const x=h.DR.dicht.make(),D=h.run.dk;n++;
    if(!x.best.length||x.V.some(v=>v.reduce((t,m,i)=>t+Math.abs(m.f-D.cur[i].f),0)<x.min)||x.min>6)bad.push('kortste weg '+q+a+' '+x.min);}
  for(const q of ['maj','min'])for(const sch of h.SCH[q])for(let r=0;r<12;r++)for(let a=0;a<4;a++){n++;if(!h.dkStart(sch.map(([v,k])=>({r:(r+v)%12,q:k})),a).length)bad.push('geen soepele start '+q+r+a);}
  /* akkoorden in de toonsoort: bekende rijen, alle twaalf toonsoorten, en elke vraag heeft zeven of vier verschillende antwoorden */
  const rij=(q,k)=>h.toonAkk(q,k).map(c=>c.num+c.n).join(' ');
  if(rij('maj',0)!=='IC iiDm iiiEm IVF VG viAm vii°Bdim')bad.push('C majeur: '+rij('maj',0));
  if(rij('maj',7)!=='IG iiAm iiiBm IVC VD viEm vii°F♯dim')bad.push('G majeur: '+rij('maj',7));
  if(rij('min',9)!=='iAm ii°Bdim IIIC ivDm vEm VIF VIIG')bad.push('A mineur: '+rij('min',9));
  for(const q of ['maj','min'])for(let r=0;r<12;r++){Object.assign(h.run,{drill:'toon',fid:q,rk:false});h.cfg.root=r;h.run.tk=null;
    for(let k=0;k<40;k++){const x=h.DR.toon.make(),ls=x.choices.map(c=>c.l);n++;if(new Set(ls).size!==ls.length||x.choices.filter(c=>c.ok).length!==1||![4,7].includes(ls.length)||/undefined/.test(JSON.stringify(x)))bad.push('toonsoort '+q+r);
      const eigen=h.toonAkk(q,r).map(c=>c.n);if(ls.length===4&&ls.filter(l=>!eigen.includes(l)).join()!==x.choices.find(c=>c.ok).l)bad.push('vreemd akkoord '+q+r+ls);}}
  h.cfg.root=9;h.run.tk=null;
  for(const st of h.STAGES)for(const p of st.dr)if(p[1]&&/Metal|Blackmore/.test(st.t+st.why))bad.push('oude tekst '+st.t);
  h.run.dk=null;h.run.ear=null;return{n,bad:bad.slice(0,8)};}"""
LESSONS = """()=>{const h=__hk,bad=[];let n=0;
  if(h.LESSONS.length!==h.STAGES.length)bad.push('aantal lessen != aantal stappen');
  h.LESSONS.forEach((L,i)=>L.forEach((x,j)=>{let bs;try{bs=x.b();}catch(e){bad.push('les '+i+'.'+j+': '+e.message);return;}
    bs.forEach(b=>{n++;for(const d of b.dots)if(d.f<0||d.f>22||d.s<0||d.s>5)bad.push('stip buiten hals '+i+'.'+j);});}));
  for(const st of h.STAGES)for(const p of st.dr){if(!h.DR[p[0]])bad.push('onbekende oefening '+p[0]);if(p[1]&&!h.F[p[1]])bad.push('onbekend materiaal '+p[1]);if(!h.HOW[p[0]])bad.push('geen denkstap '+p[0]);}
  return{n,bad:bad.slice(0,8)};}"""
ANSWER = """async()=>{const r=__hk.run,q=r.q;await new Promise(z=>setTimeout(z,470));
  if(q.type==='choice')document.querySelectorAll('#prChoices .choice')[q.choices.findIndex(c=>c.ok)].click();
  else if(q.type==='tri')for(const t of q.best[0])document.querySelector(`#prBoard .tap[data-s='${t.s}'][data-f='${t.f}']`).dispatchEvent(new MouseEvent('click',{bubbles:true}));
  else if(q.type==='tap')for(const t of q.targets)document.querySelector(`#prBoard .tap[data-s='${t.s}'][data-f='${t.f}']`).dispatchEvent(new MouseEvent('click',{bubbles:true}));
  else{r.muteUntil=0;for(const t of q.seq.slice())__hk.heard(t.midi,t.s,t.f);}
  await new Promise(z=>setTimeout(z,40));
  const fit=e=>{const b=e.getBoundingClientRect();return e.hidden||b.width===0||(b.left>=-1&&b.top>=-1&&b.right<=innerWidth+1&&b.bottom<=innerHeight+1);};
  const ok=['prNext','prStop','prChoices','prBoard','prBig'].every(id=>fit(document.getElementById(id)));
  document.getElementById('prNext').click();return ok;}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        # 1. inhoud
        pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(400)
        for name, js in [('theorie: elke noot in elke lens klopt', THEORY), ('oefeningen: elke vraag is geldig', DRILLS), ('uitleg en leerpad', LESSONS)]:
            r = await pg.evaluate(js); check(f'{name} ({r["n"]} gevallen)', not r['bad'], r['bad'])
        await pg.close()
        # 2. rondleiding past op elk formaat en start maar één keer
        for w, h in [(800, 360), (740, 300), (390, 780), (320, 560), (1100, 800)]:
            ctx = await b.new_context(viewport={'width': w, 'height': h}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(300); bad = []
            if not await pg.is_visible('#tourCard'): bad.append('start niet')
            else:
                while await pg.is_visible('#tourCard'):
                    await pg.wait_for_timeout(300)
                    ok = await pg.evaluate("""()=>{const c=tourCard.getBoundingClientRect(),h=tourHole.getBoundingClientRect();let ok=c.left>=0&&c.right<=innerWidth&&c.top>=0&&c.bottom<=innerHeight&&(tourHole.className==='none'||h.bottom<=c.top);
                      tourCard.querySelectorAll('h3,p,button').forEach(e=>{if(e.hidden)return;const q=e.getBoundingClientRect();if(q.left<c.left-.5||q.right>c.right+.5||q.bottom>c.bottom+.5)ok=false;});return ok;}""")
                    if not ok: bad.append(await pg.inner_text('#tourH'))
                    await pg.click('#tourNext')
                await pg.reload(); await pg.wait_for_timeout(300)
                if await pg.is_visible('#tourCard'): bad.append('start opnieuw na afronden')
            check(f'rondleiding {w}x{h}', not bad, bad); await ctx.close()
        # 3. een ronde van elke oefening op een liggende telefoon: alles blijft in beeld, ronde eindigt met een score
        ctx = await b.new_context(viewport={'width': 800, 'height': 360}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(300); await pg.click('#tourSkip')
        drills = await pg.evaluate("()=>Object.keys(__hk.DR).filter(d=>!__hk.DR[d].jam)")
        for d in drills:
            await pg.evaluate(f"()=>{{const h=__hk;h.ui.drill='{d}';h.cfg.fid=h.DR['{d}'].ear?'pmin':'aeo';h.cfg.lens={{t:'pos',i:0}};h.ui.auto=false;h.ui.reps={{'{d}':5}};document.getElementById('t-oef').click();document.querySelector('[data-ex={d}]').click();}}"); fit = True
            for _ in range(5): fit = (await pg.evaluate(ANSWER)) and fit
            score = await pg.inner_text('#dScore') if await pg.is_visible('#prDone') else '(niet afgerond)'
            check(f'ronde {d}: {score}', fit and score == '5 / 5', 'buiten beeld' if not fit else score)
        await ctx.close()
        # 4. bediening: beginpunt kiezen, een tik begint meteen, stoppen brengt je terug, Start staat bovenaan de instellingen
        for w, h in [(800, 360), (390, 780), (1200, 800)]:
            ctx = await b.new_context(viewport={'width': w, 'height': h}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(300); await pg.click('#tourSkip'); bad = []
            if not await pg.is_visible('#startQ'): bad.append('geen beginvraag')
            for st in [0, 1, 2, 3, 5]:
                await pg.click('#startBtn'); await pg.click(f"#startL [data-b='{st}']")
                r = await pg.evaluate("()=>({cur:__hk.plan().cur,open:[...document.querySelectorAll('#stages details')].findIndex(d=>d.open),sub:__hk.plan().cards[0][2],n:__hk.plan().cards.length})")
                if r['cur'] != st or r['open'] != st or r['n'] < 3 or await pg.is_visible('#startQ'): bad.append(f'beginpunt {st}: {r}')
            for i in range(10):   # elke stap: hooguit een handvol knoppen, en via de soorten is elke oefening te bereiken
                r = await pg.evaluate("""i=>{const d=document.querySelectorAll('#stages details')[i];d.open=true;const n=d.querySelectorAll('.sbody button').length,js=new Set();
                  for(const k of [...d.querySelectorAll('[data-gr]')].map(b=>b.dataset.gr)){d.querySelector(`[data-gr=${k}]`).click();d.querySelectorAll('.exrow').forEach(b=>js.add(b.dataset.p));}
                  const w=document.documentElement.scrollWidth<=innerWidth;d.querySelector('[data-gr][aria-expanded=true]').click();d.open=false;return{n,all:js.size===__hk.STAGES[i].dr.length,w};}""", i)
                if r['n'] > 5 or not r['all'] or not r['w']: bad.append(f'stap {i + 1}: {r}')
            # voorstel van vandaag verbergen: blijft weg na herladen, het knopje blijft in beeld
            await pg.wait_for_timeout(800)   # het meeschuiven van de vorige stap laten uitlopen
            await pg.evaluate("scrollTo({top:0,behavior:'instant'})")
            zicht = """()=>{const v=id=>document.getElementById(id).getBoundingClientRect().height>0,r=dayBtn.getBoundingClientRect();return [v('sesStart'),v('today'),r.height>0&&r.top>=0&&r.bottom<=innerHeight&&r.right<=innerWidth].join()}"""
            for stap, verwacht in [('begin', 'true,true,true'), ('weg', 'false,false,true'), ('herladen', 'false,false,true'), ('terug', 'true,true,true')]:
                if stap in ('weg', 'terug'): await pg.click('#dayBtn')
                if stap == 'herladen': await pg.reload(); await pg.wait_for_timeout(300)
                r = await pg.evaluate(zicht)
                if r != verwacht: bad.append(f'voorstel {stap}: {r} scroll {await pg.evaluate("scrollY")}')
            await pg.evaluate("()=>{document.querySelector('#stages details:nth-child(6)').open=true}"); await pg.click("#stages [data-gi='5'][data-gr='s']")
            await pg.wait_for_timeout(700)
            if not await pg.evaluate("()=>{const r=document.querySelector('.exrow').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}"): bad.append('opengeklapte lijst buiten beeld')
            chip = pg.locator("#stages .exrow[data-st='5'][data-p='1']"); await chip.click()
            if not await pg.is_visible('#prRun') or await pg.evaluate("()=>__hk.run.fid+__hk.run.lens.t+scrollY") != 'minset0': bad.append('tik begint niet meteen')
            await pg.click('#prStop')
            if not await chip.is_visible(): bad.append('stoppen brengt niet terug naar de stap')
            await pg.click("#stages [data-les='5']"); await pg.click("[data-lp='0']"); await pg.click('#prStop')
            if not await pg.is_visible('#lesBody'): bad.append('stoppen brengt niet terug naar de uitleg')
            await pg.click('#t-oef')
            for d in await pg.evaluate("()=>Object.keys(__hk.DR)"):
                await pg.click(f"[data-gear='{d}']")
                if not await pg.evaluate("()=>{const r=prStart.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&document.documentElement.scrollWidth<=innerWidth}"): bad.append('Start buiten beeld: ' + d)
                await pg.click('#prStart')
                if not await pg.is_visible('#prRun'): bad.append('start niet: ' + d)
                await pg.click('#prStop')
            # dichtstbijzijnde drieklank: een omweg is goed, met uitleg; de volgende vraag vertrekt vanaf de kortste weg
            r = await pg.evaluate("""async()=>{const h=__hk;h.ui.auto=true;document.querySelector('[data-ex=dicht]').click();const q=h.run.q,v=q.V.find(w=>!q.best.includes(w));await new Promise(z=>setTimeout(z,470));
              for(const t of v)document.querySelector(`#prBoard .tap[data-s='${t.s}'][data-f='${t.f}']`).dispatchEvent(new MouseEvent('click',{bubbles:true}));
              const o={ok:h.run.res[0]&&h.run.res[0].ok,fb:prFb.textContent,next:!prNext.hidden,cur:q.best.includes(h.run.dk.cur)};prStop.click();return o;}""")
            if not (r['ok'] and r['next'] and r['cur'] and 'dichterbij' in r['fb']): bad.append(f'omweg: {r}')
            await pg.reload(); await pg.wait_for_timeout(300)
            if await pg.is_visible('#startQ'): bad.append('beginvraag komt terug')
            check(f'bediening {w}x{h}', not bad, bad); await ctx.close()
        check('geen JavaScript-fouten', not errs, errs[:3]); await b.close()
    print('\nALLES GOED' if not fails else f'\n{len(fails)} FOUT(EN): ' + '; '.join(fails)); sys.exit(1 if fails else 0)
asyncio.run(main())
