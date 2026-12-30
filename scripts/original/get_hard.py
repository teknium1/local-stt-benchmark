import json,urllib.request,urllib.parse,io,pathlib,sys,av,numpy as np,soundfile as sf
R=pathlib.Path(sys.argv[1]); R.mkdir(parents=True,exist_ok=True); out=[]
def load(b):
    c=av.open(io.BytesIO(b)); rs=av.AudioResampler(format='flt',layout='mono',rate=16000); x=[]
    for f in c.decode(audio=0):
        for g in rs.resample(f): x.append(g.to_ndarray().ravel())
    for g in rs.resample(None): x.append(g.to_ndarray().ravel())
    return np.concatenate(x)
def rows(ds,cfg,split,off,n):
    q=urllib.parse.urlencode(dict(dataset=ds,config=cfg,split=split,offset=off,length=n))
    return json.load(urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+q,timeout=120))['rows']
def take(name,ds,cfg,split,offs,key,lo,hi,want,pred=lambda r:True):
    k=0
    for off in offs:
        try: rr=rows(ds,cfg,split,off,50)
        except Exception as e: print(name,off,repr(e)[:150]); continue
        for r in rr:
            r=r['row']
            if not pred(r): continue
            try: a=load(urllib.request.urlopen(r['audio'][0]['src'],timeout=60).read())
            except Exception as e: print('dec',repr(e)[:100]); continue
            s=len(a)/16000
            if not lo<=s<=hi: continue
            p=R/f'{name}{k:03}.wav'; sf.write(p,a,16000,subtype='PCM_16'); k+=1
            out.append(dict(lang='en' if name!='noise' else 'none',set=name,wav=str(p),ref=r[key] if key else '',sec=s))
            if k>=want: print(name,k); return
    print(name,k)
D='hf-audio/open-asr-leaderboard'
take('ami',D,'ami','test',range(0,12000,1500),'text',3,30,60)
take('earnings22',D,'earnings22','test',range(0,2500,300),'text',3,30,60)
take('noise','ashraq/esc50','default','train',range(0,2000,400),None,1,30,60,lambda r:r['category'] not in('laughing','crying_baby','sneezing','coughing'))
json.dump(out,open(R/'manifest.json','w'),ensure_ascii=False)
