# writes models/tinyasr/langs.json: language -> model files that contain it
import tasr,json
m={}
for p in tasr.PACKS:
    a=tasr.Asr(p,1)
    for l in a.langs: m.setdefault(l,[]).append(p)
    a.free()
json.dump(m,open(tasr.M/'langs.json','w')); print(m)
