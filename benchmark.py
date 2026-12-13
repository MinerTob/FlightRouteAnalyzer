from engine import calc
from time import perf_counter
from statistics import median
for n in [3,12,32]:
    p=[['',float(i),i*4.] for i in range(n)]
    times=[]
    for i in range(16):
        p[n//2][1]+=0.013
        start=perf_counter()
        calc(p,[],[480,0,0,0,35000,15,20,20])
        times.append(1000*(perf_counter()-start))
    print(n,round(median(times[1:]),2),flush=True)
