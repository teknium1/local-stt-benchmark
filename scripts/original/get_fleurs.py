import sys, tarfile, io, csv, json, urllib.request, pathlib, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(sys.argv[1]); N=int(sys.argv[2])
L={'en':'en_us','es':'es_419','fr':'fr_fr','de':'de_de','pt':'pt_br','it':'it_it','ru':'ru_ru','uk':'uk_ua','pl':'pl_pl','zh':'cmn_hans_cn','ja':'ja_jp','ko':'ko_kr','hi':'hi_in','ar':'ar_eg','tr':'tr_tr','vi':'vi_vn','id':'id_id','nl':'nl_nl'}
B='https://huggingface.co/datasets/google/fleurs/resolve/main/data/'
def get(kv):
    k,c=kv; d=R/k; d.mkdir(parents=True,exist_ok=True); out=[]
    ref={}
    for r in urllib.request.urlopen(B+c+'/test.tsv',timeout=60).read().decode().splitlines():
        p=r.split('\t'); ref[p[1]]=(p[2],p[3])
    with urllib.request.urlopen(B+c+'/audio/test.tar.gz',timeout=120) as u, tarfile.open(fileobj=u,mode='r|gz') as t:
        for m in t:
            n=pathlib.PurePosixPath(m.name).name
            if not m.isfile() or n not in ref: continue
            a,sr=sf.read(io.BytesIO(t.extractfile(m).read()),dtype='float32'); assert sr==16000
            sf.write(d/f'{len(out):03}.wav',a,sr,subtype='PCM_16'); out.append(dict(lang=k,wav=str(d/f'{len(out):03}.wav'),ref=ref[n][1] if k not in('zh','ja') else ref[n][0],raw=ref[n][0],sec=len(a)/sr))
            if len(out)>=N: break
    return out
rows=[]
with ThreadPoolExecutor(6) as ex:
    for o in ex.map(get,L.items()): rows+=o; print(o[0]['lang'],len(o),round(sum(x['sec'] for x in o)))
json.dump(rows,open(R/'manifest.json','w'),ensure_ascii=False)
