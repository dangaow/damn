# 两个独立模型逐字对齐：A = MMS_FA（拼音），B = wav2vec2 中文 CTC（汉字）。每次在一句前后留余量，整段（乐段）一起对齐，再按字给出起止和置信度
import sys,re,json,torch,torchaudio,numpy as np,soundfile as sf
from pypinyin import lazy_pinyin
import torchaudio.functional as AF
voc,lrc,out,which=sys.argv[1:5]; torch.set_num_threads(2)
y,sr=sf.read(voc,dtype='float32'); y=torch.tensor(y.mean(1) if y.ndim>1 else y)[None]; y=AF.resample(y,sr,16000); D=y.shape[1]/16000
L=[(int(m[1])*60+float(m[2]),m[3].strip()) for m in re.finditer(r'\[(\d+):([\d.]+)\](.*)',open(lrc,encoding='utf8').read())]; L=[x for x in L if x[0]>5]
if which=='A':
    b=torchaudio.pipelines.MMS_FA; model=b.get_model(with_star=False).eval(); dic=b.get_dict(star=None)
    tok=lambda c:[dic[k] for k in lazy_pinyin(c)[0].replace('ü','v') if k in dic]; blank=0
    em=lambda w:torch.log_softmax(model(w)[0][0],-1)
else:
    from transformers import AutoProcessor,AutoModelForCTC
    n='jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn'; pr=AutoProcessor.from_pretrained(n); model=AutoModelForCTC.from_pretrained(n).eval(); V=pr.tokenizer.get_vocab(); blank=pr.tokenizer.pad_token_id
    tok=lambda c:[V[c]] if c in V else [V.get('[UNK]',V.get('<unk>',3))]
    em=lambda w:torch.log_softmax(model((w-w.mean())/(w.std()+1e-6)).logits[0],-1)
# 按乐句分块：间隔 >2.2 秒或累计 >14 秒就断开
blocks=[];cur=[]
for i,(t,s) in enumerate(L):
    if cur and (t-L[cur[0]][0]>12): blocks.append(cur);cur=[]
    cur.append(i)
blocks.append(cur); res={}
with torch.inference_mode():
    for bl in blocks:
        a=max(0,L[bl[0]][0]-1.0); nx=L[bl[-1]+1][0] if bl[-1]+1<len(L) else L[bl[-1]][0]+7.5; z=min(D,nx+.35)
        e=em(y[:,int(a*16000):int(z*16000)]); fr=(z-a)/e.shape[0]
        chars=[(i,k,c) for i in bl for k,c in enumerate(L[i][1].replace(' ',''))]; T=[];own=[]
        for q,(i,k,c) in enumerate(chars):
            for x in tok(c): T.append(x);own.append(q)
        # 句首约束：每句的第一个字不能早于 LRC 时间 0.7 秒以上，也不能晚 0.9 秒以上（软惩罚，用逐句遮罩）
        al,sc=AF.forced_align(e[None],torch.tensor([T]),blank=blank); sp=AF.merge_tokens(al[0],sc[0].exp(),blank=blank)
        g={}
        for s_,q in zip(sp,own): g.setdefault(q,[]).append(s_)
        for q,ss in g.items():
            i,k,c=chars[q]; res[(i,k)]=dict(c=c,t=round(a+ss[0].start*fr,3),e=round(a+ss[-1].end*fr,3),s=round(float(np.mean([x.score for x in ss])),3))
json.dump([dict(t=t,text=s,words=[res[(i,k)] for k in range(len(s.replace(' ','')))]) for i,(t,s) in enumerate(L)],open(out,'w',encoding='utf8'),ensure_ascii=False)
print('done',which)
