import sys,json,numpy as np,librosa
from scipy.signal import butter,sosfiltfilt,find_peaks
S=sys.argv[1]; A=json.load(open(S+'/alA.json'));B=json.load(open(S+'/alB.json')); log=[]
for i,(a,b) in enumerate(zip(A,B)):
    w=a['words'];n=len(w)
    for k in range(n):
        x,y=w[k]['t'],b['words'][k]['t']
        if abs(x-y)>.1:
            pv=w[k-1]['t'] if k else None; nx=w[k+1]['t'] if k+1<n else None
            c=lambda q:(abs(q-pv-.2) if pv else 0)+(abs(nx-q-.2) if nx else 0)   # 哪个和前后字的间隔更像他的语速
            v=min([x,y]+([nx-.2] if k==0 else []),key=c); log.append((i,w[k]['c'],x,y,round(v,2))); w[k]['t']=v
        w[k]['t']=round(w[k]['t']-.03,3)                                         # 眼睛要比耳朵早一点点看到
    for k in range(n): w[k]['e']=round(min(w[k+1]['t'] if k+1<n else 1e9,max(w[k]['e'],w[k]['t']+.12)),3)
print(*log,sep='\n'); T=[x['t'] for a in A for x in a['words']]; print('monotonic',all(p<q for p,q in zip(T,T[1:])))
sr=22050; low,_=librosa.load(S+'/sep/bass.wav',sr=sr); x=sosfiltfilt(butter(4,[35,120],'band',fs=sr,output='sos'),low); e=librosa.feature.rms(y=x,frame_length=512,hop_length=110)[0]; r=np.maximum(np.diff(np.log(e+2e-3),prepend=0),0); r=np.convolve(r,np.ones(8),'same'); t=np.arange(len(r))*110/sr
K=[]
for g in np.arange(0,197,.2):
    if not(25.5<g<76.7 or 102.3<g<153.5): continue
    m=np.abs(t-g)<.05; v=r[m].max()
    ph=round((g%3.2)/.2)%16
    if v>(.45 if ph in(0,6,10) else .9): K.append(round(float(g),2))
print('kicks',len(K),[round(v,1) for v in K[:14]]); print('phase',np.histogram(((np.array(K)%3.2)/.2+.5)%16,bins=16,range=(0,16))[0])
dj=json.load(open(S+'/drums.json')); sn=[s for s in dj['snares'] if 25.5<s<76.7 or 102.3<s<153.5]
sn=[round(g*1.6+.8,2) for g in range(0,200) if (33.6<=g*1.6+.8<76.7 or 102.3<g*1.6+.8<153.5) and min(abs(np.array(dj['snares'])-(g*1.6+.8)))<.1 or 34<g*1.6+.8<76.2 or 104<g*1.6+.8<153]; print('snares',len(sn))
voc,_=librosa.load(S+'/sep/vocals.wav',sr=sr); ve=librosa.feature.rms(y=voc,frame_length=1470,hop_length=735)[0]; ve=np.round(np.clip(ve/np.percentile(ve,97),0,1),2).tolist()
json.dump(dict(title='退路',duration=197.47,lyrics=A,kicks=K,snares=sn,spec0=dj['spec0'],spec=dj['spec'],vocal=ve),open(S+'/data.json','w'),ensure_ascii=False)
open('data.js','w',encoding='utf8').write('window.MV_DATA='+open(S+'/data.json').read()+';')
