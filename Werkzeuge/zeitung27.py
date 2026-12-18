"""Baut die Rubrik „Zeitung von vor 100 Jahren“ für 22.2.–23.12.2027.
Eingaben in <extras>: zeitung27-a.tsv (Schlüssel = Tag aus zeitung27-pick.txt), zeitung27-b.tsv
(Schlüssel = Textstück aus zeitung27-left1/-cdez/-caug.txt), zeitung27-blaetter.json (ID -> Zeitungsname).
Aufruf: python3 -I zeitung27.py <assets> <extras> [--liste]"""
import json,sys,datetime
A,E=sys.argv[1],sys.argv[2].rstrip('/')+'/'
U="https://www.deutsche-digitale-bibliothek.de/newspaper/item/"
MON=["Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"]
pool=[l.rstrip('\n') for f in ('zeitung27-left1.txt','zeitung27-cdez.txt','zeitung27-caug.txt','zeitung27-cmj.txt') for l in open(E+f)]
P={l.split('|')[0]:l.rstrip('\n').split('|') for l in open(E+'zeitung27-pick.txt') if 'LEER' not in l}
NAM=json.load(open(E+'zeitung27-blaetter.json'))
items=[]
for l in open(E+'zeitung27-a.tsv'):
  md,src,t,x=l.rstrip('\n').split('\t')
  if src: d,u=src.split(':',1)
  else: d,u=P[md][1],P[md][3]
  items.append((d,u,t,x))
for l in open(E+'zeitung27-b.tsv'):
  k,t,x=l.rstrip('\n').split('\t')
  h=[p for p in pool if k in p][0].split('|',3)
  items.append((h[0],h[2],t,x))
days=[datetime.date(1927,2,22)+datetime.timedelta(i) for i in range(305)]
# optimale monotone Zuordnung (sortiert, Kosten |Ereignistag - Kalendertag|) per DP
its=sorted(items);n,m=len(its),len(days);INF=10**9
ev=[datetime.date.fromisoformat(i[0])-datetime.timedelta(1) for i in its]
dp=[[INF]*(m+1) for _ in range(n+1)];dp[0][0]=0
for i in range(1,n+1):
  dp[i][0]=0
  for j in range(1,min(i,m)+1):
    a=dp[i-1][j];b=dp[i-1][j-1]+abs((ev[i-1]-days[j-1]).days)
    dp[i][j]=min(a,b)
plan={};i,j=n,m
while j>0:
  if dp[i][j]==dp[i-1][j] and i-1>=j: i-=1
  else: plan[days[j-1]]=its[i-1];i-=1;j-=1
free=set(days)-set(plan)
print('belegt',len(plan),'frei',sorted(str(z) for z in free),file=sys.stderr)
H=A+'/content/historie.json';h=json.load(open(H))
rows=[]
for k in sorted(plan):
  d,u,t,x=plan[k];dd=datetime.date.fromisoformat(d)
  kopf=f"{NAM.get(u.split('?')[0],'Zeitung')}, {dd.day}. {MON[dd.month-1]} 1927"
  key='2027-'+k.strftime('%m-%d')
  h['tage'].setdefault(key,{})['zeitung']={"kopf":kopf,"blatt":"Deutsches Zeitungsportal","url":U+u,"meldungen":[{"titel":t,"text":x}]}
  rows.append((key,kopf,t,x,U+u))
json.dump(h,open(H,'w'),ensure_ascii=False,indent=1)
if '--liste' in sys.argv:
  with open(E+'zeitung27-liste.md','w') as f:
    for key,kopf,t,x,url in rows: f.write(f"**{key}** · {kopf}\n**{t}** {x} [Scan]({url})\n\n")
print('ok',len(rows))
