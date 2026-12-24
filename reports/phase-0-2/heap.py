import re, glob, subprocess,os
def read(n):
 data=open(n).read().splitlines()
 r={}
 for l in data:
  m=re.match(r"\s*(\d+):\s+(\d+) \[.*?\] @ (.*)",l)
  if m:r[m[3]]=(int(m[1]),int(m[2]))
 return r,data
a,_=read('.lab/h/heap.0002.heap')
b,lines=read(sorted(glob.glob('.lab/h/heap.*heap'))[-1])
maps=[]
for l in lines:
 m=re.match("([0-9a-f]+)-([0-9a-f]+) r.xp ([0-9a-f]+) .*?(/.*)",l)
 if m:maps.append((*[int(m[i],16) for i in range(1,4)],m[4]))
for delta,size,key in sorted([(v[0]-a.get(k,(0,0))[0],v[1]-a.get(k,(0,0))[1],k) for k,v in b.items()],reverse=True)[:6]:
 print(delta,size)
 for addr in key.split()[:6]:
  ptr=int(addr,16)
  for start,end,off,path in maps:
   if start<=ptr<end:
    name=subprocess.check_output(['addr2line','-f','-C','-e',path,hex(ptr-start+off)],text=True).splitlines()[0].replace("pxrInternal_v0_26_11__pxrReserved__::","")
    print(os.path.basename(path),name[:114])
