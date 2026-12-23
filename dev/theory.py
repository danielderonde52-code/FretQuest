"""Maakt theory.html (Engelse handleiding):  python3 dev/theory.py
Neemt stijl, figuren en tabelcode uit theorie.html, de Engelse tekst uit dev/theory_body.html en de namen uit ENG in index.html.
Draai dit na elke wijziging in een van die drie. Bewerk theory.html zelf niet."""
import os, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
s, body, app = rd('theorie.html'), rd('dev/theory_body.html'), rd('index.html')
def R(a, b):
    global s
    assert s.count(a) == 1, f'{s.count(a)}x: {a[:80]}'
    s = s.replace(a, b)
a, b = s.index('<div class="wrap">'), s.index('<script>\n(function(){')
s = s[:a] + body + '\n' + s[b:]
R('<html lang="nl">', '<html lang="en">'); R('<title>FretQuest Theorie</title>', '<title>FretQuest Theory</title>')
# de lesteksten zelf staan niet op de pagina, alleen hun diagrammen
i, j = s.index('const LESSONS=['), s.index('/* ---------- figuren')
s = s[:i] + re.sub(r"\{h:'[^']*',p:'[^']*',\s*b:", '{b:', s[i:j]) + s[j:]
# namen en toelichtingen van de patronen: dezelfde als in de app
i = app.index('const ENG={'); F = dict((k, (n, t)) for k, n, t in re.findall(r"(\w+):\['([^']*)'(?:,'([^']*)')?\]", app[app.index(' F:{', i):app.index(' LENS:{', i)]))
i = s.index('const F={'); j = s.index('\n};', i); blok = s[i:j]
for k, (n, t) in F.items():
    m = re.search(rf"\n  {k}:\{{.*", blok); assert m, k
    l = re.sub(r"n:'[^']*'", lambda _: f"n:'{n}'", m[0], count=1); l = re.sub(r"tip:'[^']*'", lambda _: f"tip:'{t}'", l)
    blok = blok.replace(m[0], l)
s = s[:i] + blok + s[j:]
R("'')+'-vorm':'';}", "'')+' shape':'';}"); R("cap:L+'-vorm'", "cap:L+' shape'"); R('aria-label="Gitaarhals, fret ${lo} tot ${hi}"', 'aria-label="Guitar neck, fret ${lo} to ${hi}"'); R("b.textContent='Speel af'", "b.textContent='Play'")
T = s.index('/* ---------- tabellen'); kop, s = s[:T], s[T:]
for x, y in [
 ("['prime','kleine secunde','grote secunde','kleine terts','grote terts','reine kwart','tritonus','reine kwint','kleine sext','grote sext','kleine septiem','grote septiem','octaaf']", "['unison','minor second','major second','minor third','major third','perfect fourth','tritone','perfect fifth','minor sixth','major sixth','minor seventh','major seventh','octave']"),
 ("['Trap','Naam','Frets','Vanaf C']", "['Degree','Name','Frets','From C']"), ("i===6?'♭5 of ♯4':DEGN", "i===6?'♭5 or ♯4':DEGN"), ("'G♭ of F♯'", "'G♭ or F♯'"),
 ("['Soort','Formule','Opbouw','Vanaf C','Klank']", "['Type','Formula','Construction','From C','Sound']"),
 ("['Majeur',degs('maj'),'grote terts, dan kleine terts',notes('maj',0),'helder, stabiel']", "['Major',degs('maj'),'major third, then minor third',notes('maj',0),'bright, stable']"),
 ("['Mineur',degs('min'),'kleine terts, dan grote terts',notes('min',0),'donker, stabiel']", "['Minor',degs('min'),'minor third, then major third',notes('min',0),'dark, stable']"),
 ("['Verminderd',degs('dim'),'twee kleine tertsen',notes('dim',0),'gespannen, wil oplossen']", "['Diminished',degs('dim'),'two minor thirds',notes('dim',0),'tense, wants to resolve']"),
 ("['Overmatig',degs('aug'),'twee grote tertsen',notes('aug',0),'zwevend, onrustig']", "['Augmented',degs('aug'),'two major thirds',notes('aug',0),'suspended, restless']"),
 ("['Akkoord','Formule','Vanaf A','Drieklank plus']", "['Chord','Formula','From A','Triad plus']"), ("'majeur met een grote 7'", "'major with a major 7'"), ("'7 (dominant)',degs('dom7'),notes('dom7',9),'majeur met een ♭7'", "'7 (dominant)',degs('dom7'),notes('dom7',9),'major with a ♭7'"), ("'mineur met een ♭7'", "'minor with a ♭7'"), ("'verminderd met een ♭7'", "'diminished with a ♭7'"),
 ("['Majeur','Noten','Voortekening','Relatieve mineur']", "['Major','Notes','Key signature','Relative minor']"), ("' kruis':' kruisen'", "' sharp':' sharps'"), ("' mol':' mollen'", "' flat':' flats'"), (":'geen',nn(r+9", ":'none',nn(r+9"), ("+' mineur']", "+' minor']"),
 ("['C majeur'].concat(dC.map(x=>x.num)),['drieklank'].concat(dC", "['C major'].concat(dC.map(x=>x.num)),['triad'].concat(dC"), ("['A mineur'].concat(dA.map(x=>x.num)),['drieklank'].concat(dA", "['A minor'].concat(dA.map(x=>x.num)),['triad'].concat(dA"), ("['C majeur'].concat(dC.map(x=>x.sev)),['A mineur']", "['C major'].concat(dC.map(x=>x.sev)),['A minor']"),
 ("'helder, de gewone majeurklank','het uitgangspunt'", "'bright, the ordinary major sound',''"), ("'mineur, maar lichter en beweeglijk','rock, blues, funk'", "'minor, but lighter and more mobile',''"), ("'donker en dreigend','metal, flamenco'", "'dark and menacing',''"), ("'zwevend, dromerig','filmmuziek, instrumentale rock'", "'floating, dreamy',''"), ("'majeur met een ruw randje','bluesrock, hardrock'", "'major with a rough edge',''"), ("'de gewone mineurklank','rock, metal, ballads'", "'the ordinary minor sound',''"), ("'instabiel, zonder rustpunt','zelden als toonsoort'", "'unstable, with no resting point',''"),
 ("['Modus','Formule','Familie','Kleurnoot','Begint op trap','Klank']", "['Mode','Formula','Family','Color note','Starts on degree','Sound']"), ("'Ionisch (majeur)'", "'Ionian (major)'"), ("'Aeolisch (mineur)'", "'Aeolian (minor)'"), ("mi?'mineur':'majeur'", "mi?'minor':'major'"), ("?'geen':f.ch", "?'none':f.ch"), ("join(' en '),n+' van majeur'", "join(' and '),n+' of major'"),
 ("['Trap','Karakter','Neiging']", "['Degree','Character','Tendency']"),
 ("['1','volledige rust, thuis','blijft'],['5','stabiel en open','blijft, of valt naar 1'],['3','stabiel en helder, maakt het majeur','blijft'],['♭3','stabiel en donker, maakt het mineur','blijft']", "['1','complete rest, home','stays'],['5','stable and open','stays, or falls to 1'],['3','stable and bright, makes it major','stays'],['♭3','stable and dark, makes it minor','stays']"),
 ("['2','licht zwevend','zakt naar 1'],['4','hangt, zoekt steun','zakt naar 3 of ♭3'],['6','warm, licht','zakt naar 5'],['♭6','zwaar, droevig','zakt een halve toon naar 5']", "['2','floating slightly','falls to 1'],['4','hangs, looks for support','falls to 3 or ♭3'],['6','warm, light','falls to 5'],['♭6','heavy, sad','falls a half step to 5']"),
 ("['♭7','ruw, bluesachtig','stijgt naar 1 of zakt naar 5'],['7','scherp, sterk gespannen','stijgt een halve toon naar 1'],['♭2','donker, dreigend','zakt een halve toon naar 1'],['♭5 of ♯4','wrang, onrustig','schuift naar 5 of 4']", "['♭7','rough, bluesy','rises to 1 or falls to 5'],['7','sharp, very tense','rises a half step to 1'],['♭2','dark, menacing','falls a half step to 1'],['♭5 or ♯4','harsh, restless','moves to 5 or 4']"),
 ("['Patroon','Formule','Vanaf A','Toelichting']", "['Pattern','Formula','From A','Notes']"), ("?'Drieklank':", "?'Triad':"), ("?'Septiemakkoord':", "?'Seventh chord':"), ("'Grondtoon en kwint'", "'Root and fifth'"),
]: R(x, y)
open(os.path.join(ROOT, 'theory.html'), 'w', encoding='utf-8').write(kop + s)
print('theory.html gemaakt')
