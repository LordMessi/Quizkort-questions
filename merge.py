#!/usr/bin/env python3
"""Builds questions/<game>/<category>.txt and index.json from the files in sources/.
Run it in the root of the repo after adding or changing a source file."""
import glob,re,collections,hashlib,json,os,datetime
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def read(files):
    for f in sorted(glob.glob(files)):
        c=None
        for l in open(f,encoding='utf-8').read().splitlines():
            l=l.strip()
            if not l: continue
            x=l.split('|')
            if l.startswith('#'): c=(x[0][1:],x[1]); continue
            assert len(x)==2 and c,(f,l)
            yield c,x[0].strip(),x[1].strip(),f
# facts the writers said they could not confirm
unsure=['vildsvinehegn','havørnen.*1995','revselse','niårig|ni års|ni år ','Folkekirkens Nødhjælp','Hjort Frederiksen','Flyttemand Olsen','Rottehullet','Valhalla Murders','Danmarks Liberale','Bajer','[Pp]ickleball',
'søde kløe','Arresø','Nakskov','ældste by','Ottawa.*1857|1857.*Ottawa','Meryl Streep','Rødovrevej','Skautrup','Pingo','Jan Linnebjerg','Berdino|Cirkus Arena','Jesperhus','[Gg]lobus','Yatzy.*63|63.*Yatzy','[Kk]agemand','tinbryllup','Egoland',
'ren sol','Griffith','Jyllands Park','Gammel Dansk','[Ww]ienerbrød.*1850|1850.*[Ww]ienerbrød','Hannah Ryggen','Bjerke','fårehyrde','syv slags','Fynboerne',
'Re-Sepp','Liva Weel|Man binder os','Mols Bjerge','bæver.*1999','Rubjerg','Krogh','Far til fire','Jungledyret','Nik ?& ?Jay','Cirkusrevyen']
unsure_re=re.compile('|'.join(unsure))
muddle=re.compile(r'\bnej\b,|– nej| - nej|svar:|\.\.\. ?hvad|\beller rettere\b')
stop=set('hvad hvem hvilken hvilket hvilke hedder den det der en et i på af og til som med for fra er var blev kaldes man har havde dansk danske'.split())
norm=lambda s: re.sub(r'[^\wæøå ]','',re.sub(r'\(.*?\)','',s.lower())).strip()
toks=lambda s: {w[:6] for w in norm(s).split() if w not in stop}
kept=collections.defaultdict(list); byans=collections.defaultdict(list); why=collections.Counter(); dups=[]
def admit(c,q,a,new,checked=False):
    if new and not checked:
        if unsure_re.search(q+' '+a): why['unsure']+=1; return
        if muddle.search(q) or muddle.search(a): why['muddled']+=1; return
        na=norm(a)
        if len(na)>3 and not re.match('(Nævn|Er |Var )',q) and ' eller ' not in q and re.search(r'\b'+re.escape(na)+r'\b',norm(q)): why['answer in question']+=1; return
    t=toks(q)
    for q2,t2 in byans[(c[0],norm(a))]:
        if t and t2 and len(t&t2)/len(t|t2)>=0.3: why['duplicate']+=1; dups.append((a,q,q2)); return
    for q2,a2,t2,_ in kept[c]:
        if t and t2 and len(t&t2)/len(t|t2)>=0.75: why['duplicate']+=1; dups.append((a,q,q2)); return
    byans[(c[0],norm(a))].append((q,t)); kept[c].append((q,a,t,new))
for c,q,a,f in read('sources/svaer*.txt'): admit(c,q,a,False)
for c,q,a,f in read('sources/n*.txt'): admit(c,q,a,True,f.endswith(('n9.txt','n10.txt','n11.txt','n12.txt','n13.txt')))
# Questions from matching categories are copied to the six colours (duplicates across the two games are fine).
COLOUR={'Geografi':'Geografi','Historie':'Historie',
        'Film':'Underholdning','TV-serier':'Underholdning','Musik':'Underholdning','Underholdning':'Underholdning',
        'Kunst':'Kunst og litteratur','Litteratur':'Kunst og litteratur',
        'Natur':'Natur og videnskab','Videnskab':'Natur og videnskab','Krop og sundhed':'Natur og videnskab',
        'Sport':'Sport og fritid','Spil':'Sport og fritid'}
for c,v in list(kept.items()):
    if c[0]=='fire' and c[1] in COLOUR:
        for q,a,t,new in v: admit(('seks',COLOUR[c[1]]),q,a,True,True)
def slug(name):
    for a,b in (('æ','ae'),('ø','oe'),('å','aa')): name=name.lower().replace(a,b)
    return re.sub(r'[^a-z0-9]+','-',name).strip('-')
try: old={(e['game'],e['category']):e for e in json.load(open('index.json',encoding='utf-8'))['files']}
except FileNotFoundError: old={}
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
files=[]
for game in ('seks','fire'):
    os.makedirs('questions/'+game,exist_ok=True)
    for c,v in kept.items():
        if c[0]!=game: continue
        path=f'questions/{game}/{slug(c[1])}.txt'
        data=('\n'.join([f'#{game}|{c[1]}']+[f'{q}|{a}' for q,a,t,new in v])+'\n').encode()
        open(path,'wb').write(data)
        sha=hashlib.sha256(data).hexdigest()
        before=old.get(c)
        files.append({'game':game,'category':c[1],'file':path,'count':len(v),'sha256':sha,
                      'updated':before['updated'] if before and before['sha256']==sha else now})
# The six colours keep the order of the real card.
order=['Geografi','Underholdning','Historie','Kunst og litteratur','Natur og videnskab','Sport og fritid']
files.sort(key=lambda e:(e['game']!='seks', order.index(e['category']) if e['game']=='seks' else 0))
json.dump({'files':files},open('index.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(dict(why))
for e in files: print(e['game'],e['category'],e['count'])
print('total',sum(e['count'] for e in files))
