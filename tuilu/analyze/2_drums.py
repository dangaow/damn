import sys,json,numpy as np,librosa
from scipy.signal import find_peaks,butter,sosfiltfilt
d,sr=librosa.load(sys.argv[1]+'/drums.wav',sr=22050); h=128; fr=sr/h
def env(lo,hi):
    x=sosfiltfilt(butter(4,[lo,hi],'band',fs=sr,output='sos'),d); e=librosa.feature.rms(y=x,frame_length=512,hop_length=h)[0]; return e/np.percentile(e,99.5)
def on(e,th,gap):
    o=np.maximum(np.diff(e,prepend=0,n=1),0); o=np.convolve(o,np.ones(4),'same'); p,_=find_peaks(o,height=th,prominence=th*.6,distance=int(gap*fr)); return p/fr
b,_=librosa.load(sys.argv[1]+'/bass.wav',sr=22050); d0=d; d=d+b; k1=on(env(35,120),.22,.14); d=d0; k2=on(env(35,160),.10,.14); ck=on(env(1500,6000),.08,.08)
k=np.array([round(x/.2)*.2 for x in k1 if abs(x/.2-round(x/.2))<.3]); k=np.unique(np.round(k,2)); k=np.array([x for x in k if 25.5<x<76.7 or 102.3<x<153.5]); s_=env(180,420); n_=env(2500,8000); sn=on(np.minimum(s_,n_)*1.0,.30,.2)
def off(a): q=(a/.1+.5)//1*.1; return np.abs(a-q)
print('k1',len(k1),'k2',len(k2)); print('kick',len(k),'snare',len(sn)); print('kick 25-32',np.round(k[(k>25)&(k<32)],2)); print('snare 25-38',np.round(sn[(sn>25)&(sn<38)],2)); 
print('snare phase in 3.2 bar',np.histogram(sn%3.2/3.2*16,bins=16,range=(0,16))[0]); print('kick phase',np.histogram(k%3.2/3.2*16,bins=16,range=(0,16))[0])
y,_=librosa.load(sys.argv[1]+'/song.wav',sr=22050); M=librosa.feature.melspectrogram(y=y,sr=22050,n_fft=2048,hop_length=735,n_mels=20,fmin=50,fmax=8000); M=librosa.power_to_db(M,ref=np.max); M=np.clip((M+55)/50,0,1)
a,b=int(118*30),int(124*30)
json.dump(dict(kicks=np.round(k,3).tolist(),snares=np.round(sn,3).tolist(),spec0=118,spec=np.round(M[:,a:b].T,2).tolist()),open(sys.argv[2],'w'))
