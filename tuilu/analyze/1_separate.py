import sys,torch,soundfile as sf
from demucs.pretrained import get_model
from demucs.apply import apply_model
torch.set_num_threads(4); d=sys.argv[1]; x,sr=sf.read(d+'/song.wav',dtype='float32'); x=torch.tensor(x.T); r=x.mean(0); m=get_model('htdemucs')
with torch.inference_mode(): o=apply_model(m,((x-r.mean())/r.std())[None],shifts=0,overlap=.15,num_workers=0)[0]*r.std()+r.mean()
for n,s in zip(m.sources,o): sf.write(f'{d}/{n}.wav',s.T.numpy(),sr)
print('sep ok',m.sources)
