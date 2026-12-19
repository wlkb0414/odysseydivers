import json,subprocess
slots=[(0.0,2.5),(2.5,5.0),(5.0,7.5),(7.5,10.5),(10.5,13.0),(13.0,16.0),(16.0,19.0),(19.0,22.0),(22.0,25.0)]
voice={0:1,1:2,2:3,4:4,5:5,7:6,8:7}
minlen=[1.9,2.6,1.5,2.2,2.3,2.2,2.4,3.9,0]
d=lambda i:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/t{i}.wav']))
knots=[(0.0,0.0)]; real=0.0; starts={}; talk={}; real_start={}
for k,(a,b) in enumerate(slots):
    lead=0.9 if k==8 else 0.12; tail=1.6 if k==8 else 0.25
    L=minlen[k]
    if k in voice:
        dv=d(voice[k]); L=max(L,lead+dv+tail)
        starts[voice[k]]=real+lead; talk[str(k)]=[lead/L,(lead+dv)/L]
    real_start[k]=real
    real+=L; knots.append((real,b))
json.dump({"knots":knots,"starts":starts,"talk":talk,"dur":real,"real_start":real_start},open('timemap.json','w'),indent=1)
print(round(real,2),{k:round(v,2) for k,v in starts.items()})
