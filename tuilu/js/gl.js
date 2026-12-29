'use strict';
const GLX = (() => {
  const cv = document.createElement('canvas'); cv.width = PW; cv.height = PH;
  const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); if (!gl) throw new Error('需要 WebGL2');
  gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear');
  const VS = `#version 300 es
  in vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }`;
  const HD = `#version 300 es
  precision highp float; in vec2 uv; out vec4 o; uniform vec2 res; uniform float time;
  float h21(vec2 p){ vec3 a=fract(vec3(p.xyx)*.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
  float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
  float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*vn(p); p=p*2.03+17.1; a*=.5; } return s; }`;
  const SCENE = HD + `
  uniform sampler2D layer,decal; uniform mat3 cam; uniform vec2 cp; uniform vec3 lampC,season;
  uniform float F,R,rowN,P,mouth,bend,lampK,dead,lfar,ring,ringOn,ringR,blue,dawn,hit,outK,gain,flood,fire,fireZ,sig,dim,pierce,dream;
  const float GAP=7.,CY=.15,FL=-2.15,LEN=42.; const vec3 SOD=vec3(1.,.56,.17),GRN=vec3(.10,1.,.52);
  float alive(float n){ return mix(1.,step(.25,h21(vec2(n,3.)))*lampK,dead); }
  // 下面的坐标都以镜头为原点（世界坐标减去 cp）
  vec3 lampPos(float z){ return vec3(2.35*R/3.05+bend*z*z-cp.x,1.55*R/3.05-cp.y,z); }
  vec3 signPos(float z){ return vec3(-2.62*R/3.05+bend*z*z-cp.x,.62-cp.y,z); }
  float scatter(vec3 rd,vec3 l,float tm){ float b=dot(l,rd),h=sqrt(max(dot(l,l)-b*b,.0012)); return (atan((tm-b)/h)+atan(b/h))/h; }
  vec3 lights(vec3 pos,vec3 n,vec3 rd,float gloss){
    vec3 c=vec3(0.); float k=floor((P-pos.z)/GAP+.5);
    for(int i=-2;i<=2;i++){ float id=k+float(i),z=P-id*GAP; if(mouth>=0.&&blue<.5&&z<mouth||z>lfar) continue;
      vec3 l=lampPos(z)-pos; float d2=dot(l,l)+.12; vec3 L=l/sqrt(d2),r=reflect(rd,n); float wn=exp(-d2/70.);
      c+=lampC*alive(id)*wn*(max(dot(n,L),0.)/d2*3.2+pow(max(dot(r,L),0.),38.)*gloss/(1.+d2*.05)*1.4);
      if(mod(id,8.)<.5){ l=signPos(z)-pos; d2=dot(l,l)+.12; L=l/sqrt(d2); c+=GRN*exp(-d2/45.)*(max(dot(n,L),0.)/d2*1.7+pow(max(dot(r,L),0.),30.)*gloss*.6)*(1.-blue); } }
    return c; }
  vec3 sky(vec3 rd){
    float y=max(rd.y,0.); vec3 a=mix(vec3(.004,.010,.014),vec3(.020,.060,.055),exp(-y*7.)),b=mix(vec3(.004,.008,.085),vec3(.03,.10,.62),exp(-y*4.5)); vec3 c=mix(a,b,blue)*season;
    c+=dawn*(vec3(1.,.42,.10)*exp(-y*24.)*.50*exp(-rd.x*rd.x*14.)+vec3(.85,.30,.20)*exp(-y*11.)*.10*exp(-rd.x*rd.x*3.)+vec3(.02,.15,.13)*exp(-y*3.)*.55);
    float n=fbm(rd.xy*vec2(3.,11.)/(.25+y)+vec2(time*.006,0.)); c*=.62+.75*n;
    vec2 g=rd.xy/max(rd.z,.1)*190.; float s=h21(floor(g)); c+=vec3(.8,.9,1.)*step(.9975,s)*smoothstep(.5,.1,length(fract(g)-.5))*.35*(1.-dawn)*(1.-fire)*smoothstep(.03,.25,y);
    c=mix(c,vec3(.004,.05,.022)*(.6+n)+GRN*exp(-y*9.)*.16,sig);
    if(fire>0.){ float hgt=.05+.42*fbm(vec2(rd.x*3.2,time*.9))*fire, v=y/hgt; float w=fbm(vec2(rd.x*13.+fbm(vec2(rd.x*7.,y*9.-time*2.2))*2.2,y*8.-time*3.4)); float fl=smoothstep(.0,.55,w*1.35-v*.85)*step(0.,rd.z);
      c=mix(c,vec3(.03,.006,.002),fire*.85)+fire*(vec3(1.,.17,.02)*fl*.85+vec3(1.,.55,.16)*pow(fl,5.)*1.5+vec3(1.,.20,.03)*exp(-y*7.)*.12); }
    return c; }
  vec3 ringLight(vec3 pos,float z){
    vec2 q=pos.xz-vec2(0.,13.-(11.5-ringR)*.85); float r=length(q),a=atan(q.x,-q.y)/6.2832; a=a<0.?a+1.:a;
    float w=.035+z*.0022,d=abs(r-ringR+.10*sin(a*90.)),done=smoothstep(ring+.002,ring-.002,a),line=exp(-d*d/(w*w)),da=min(abs(a-ring),1.-abs(a-ring)),head=exp(-pow(da*72.,2.)-d*d*1.6)*step(ring,.998),fl=.65+.7*fbm(vec2(a*160.,time*3.));
    return ((vec3(.10,.09,.08)*line)*(1.-done)+vec3(1.,.30,.05)*(line*6.5*fl+exp(-d*1.1)*.26*fl)*done+vec3(1.,.82,.55)*head*7.)*ringOn; }
  vec4 dec(float u,float wz,float z){ if(z>LEN-3.) return vec4(0.); return textureLod(decal,vec2(u,1.-fract(wz/LEN)),clamp(log2(z*.16),0.,3.))*smoothstep(LEN-3.,LEN-14.,z); }
  void main(){
    vec2 q=(uv-vec2(.5,.53))*vec2(res.x/res.y,1.); vec3 rd=normalize(cam*vec3(q,F)); vec2 d=rd.xy/max(rd.z,.02); float hy=rd.y; bool open=mouth>=0.;
    float cy=CY-cp.y,fl0=FL-cp.y; vec3 col=vec3(0.),n=vec3(0,1,0); int hs=0; float z=1e3, zf=hy<-.0005?fl0/d.y:1e3;
    float zt=140.,za=.05; for(int i=0;i<34;i++){ float zb=za*1.27; vec2 v=d*zb-vec2(bend*zb*zb-cp.x,cy); if(dot(v,v)>R*R){ float lo=za,hi=zb; for(int j=0;j<7;j++){ float m=(lo+hi)*.5; v=d*m-vec2(bend*m*m-cp.x,cy); if(dot(v,v)>R*R) hi=m; else lo=m; } zt=(lo+hi)*.5; break; } za=zb; if(za>140.) break; }
    bool hole=true;
    if(open){ if(blue>.5||mouth>400.) hole=false; else { vec2 pm=d*mouth-vec2(bend*mouth*mouth-cp.x,cy); hole=length(pm)<R&&zt>mouth-.01&&mouth>.02||mouth<.05; if(hy<0.&&zf<mouth) hole=false; } }
    if(hole){ if(zf<zt){ z=zf; hs=1; } else { z=zt; hs=2; } } else if(zf<900.){ z=zf; hs=1; }
    bool outd=open&&!hole;
    if(outd&&blue<.5&&mouth<400.){ vec2 pm=d*mouth-vec2(bend*mouth*mouth-cp.x,cy); float rr=length(pm),hill=9.*exp(-pm.x*pm.x/520.)+1.5*vn(vec2(pm.x*.12,2.))+.5*vn(vec2(pm.x*.6,7.));
      if(pm.y<hill&&(hy>0.||zf>mouth)){ hs=3; z=mouth; float arch=smoothstep(.62,.5,abs(rr-R-.35)),st=.6+.4*step(.08,fract(atan(pm.y,pm.x)*5.5)); col=vec3(.004,.010,.010)*(1.+fbm(pm*.9)*1.6)+SOD*arch*st*.09*exp(-mouth*.012)+SOD*.05*exp(-max(rr-R,0.)*.55); } }
    vec3 pos=vec3(d*z,z); float wz=P-z,bx=pos.x+cp.x-bend*z*z,wy=pos.y+cp.y,aa=z/res.y/F*1.2;
    if(hs==2){ vec2 rel=vec2(bx,wy-CY); n=vec3(-rel/R,0.); float ang=atan(rel.y,rel.x),sg=abs(fract(wz/1.75)-.5)*2.,seam=smoothstep(.93-min(aa*2.,.4),.99,sg),aw=min(abs(ang),3.1416-abs(ang)*.0)*.0+ang;
      float g=fbm(vec2(wz*.55,abs(ang)*3.)),drip=fbm(vec2(wz*2.6,abs(ang)*.7+3.)); vec3 alb=mix(vec3(.30,.33,.30),vec3(.15,.19,.17),g)*(.45+.95*drip*drip+.25*drip)*(1.-.7*seam);
      float cab=0.; for(int i=0;i<4;i++){ float y0=-.45-float(i)*.19+.06*sin(wz*1.795+float(i)); cab=max(cab,smoothstep(.05+aa,.03,abs(wy-y0))*step(bx,0.)); }
      alb*=1.-.82*cab; alb=mix(alb,vec3(.5),smoothstep(.04+aa,0.,abs(wy+1.25))*.5);
      vec3 li=lights(pos,n,rd,.25+.5*drip); col=alb*li*1.35;
      if(ang>-.42&&ang<.62){ vec4 t=dec(mix(.25,.625,(ang+.42)/1.04),wz,z); float worn=.72+.28*smoothstep(.25,.6,drip); vec3 tc=t.rgb/max(t.a,.01); col=mix(col,tc*(li*.62+.42*exp(-max(z-3.,0.)*.22)+.05)*worn/clamp(dim,.16,1.),t.a*.95); }
      if(fireZ>-50.){ float dz=(z-fireZ)/(1.2+fireZ*.05); float fb=fbm(vec2(ang*5.,wz*1.2-time*3.)); col+=(vec3(1.,.28,.04)*3.2*fb+vec3(1.,.7,.3)*pow(fb,4.)*9.)*exp(-dz*dz)+vec3(1.,.25,.05)*.35*exp(-abs(dz)*.45)*alb*3.; } }
    if(hs==1){ n=normalize(vec3((vn(vec2(bx*7.,wz*7.))-.5)*.10,1.,(vn(vec2(bx*7.+9.,wz*7.))-.5)*.10));
      float g=fbm(vec2(bx*2.2,wz*2.2)); vec3 alb=vec3(.13,.14,.13)*(.5+g); float wet=mix(smoothstep(.42,.62,fbm(vec2(bx*.8,wz*.5))),1.,flood),slab=smoothstep(.30,.27,abs(fract(wz/.7)-.5))*smoothstep(1.32,1.28,abs(bx)); slab=mix(slab,.55*smoothstep(1.4,1.2,abs(bx)),clamp(aa*4.,0.,1.))*(1.-.7*flood);
      float rip=(fbm(vec2(bx*1.6,wz*3.+time*.5))-.5)*.05/(1.+z*.02); vec3 r=normalize(vec3(rd.x+rip,-rd.y+abs(rip)*.4,rd.z)),li;
      if(outd){ li=lights(pos,n,rd,1.6)*step(.5,blue); col=sky(r)*(.72+.2*blue)*mix(1.,.35,exp(-z*.06)); col+=alb*slab*mix(vec3(.05,.08,.08),vec3(.10,.2,.7)*season,blue)*.8;
        if(blue<.5&&mouth<400.) col+=SOD*.55*exp(-abs(pos.x)*.9)*exp(-max(mouth-z,0.)*.05)/(1.+mouth*.05);
        col+=alb*li*.9;
        for(int i=0;i<11;i++){ float a=clamp(rowN-float(i),0.,1.); if(a<=0.) break; vec3 lp=vec3(2.35-cp.x,1.55-cp.y,4.5+7.*float(i)),l=lp-pos; float d2=dot(l,l)+.3; col+=SOD*a*(scatter(r,l,60.)*.016+.5*alb*1.2/d2*2.15/sqrt(d2)); }
        col+=ringLight(vec3(pos.x+cp.x,0.,z),z)+GRN*sig*.05; }
      else { alb=mix(alb,vec3(.26,.25,.22)*(.6+.6*g),slab); li=lights(pos,n,rd,wet*1.2); col=alb*li*1.5;
        if(flood>0.) for(int i=0;i<9;i++){ float id=floor(P/GAP)-float(i),lz=P-id*GAP; vec3 l=lampPos(lz)-pos; col+=lampC*flood*alive(id)*(scatter(r,l,40.)*.030+pow(max(dot(normalize(l),r),0.),900.)*1.6*exp(-lz*.02)); } }
      // 漆在地上的字：小字在两根铁轨之间，大字铺满路基
      vec4 t=vec4(0.); if(abs(bx)<.65) t=dec(mix(.0,.25,(bx+.65)/1.3),wz,z); if(abs(bx)<2.6){ vec4 t2=dec(mix(.625,1.,(bx+2.6)/5.2),wz,z); t=mix(t,t2,t2.a); }
      if(t.a>.002){ float worn=.70+.30*smoothstep(.30,.55,g); vec3 tc=t.rgb/max(t.a,.01); col=mix(col,tc*(min(li,vec3(2.5))*.85+.62*exp(-max(z-5.,0.)*.13)+.12+.25*blue)*worn/clamp(dim,.16,1.),t.a*.96); }
      float rl=min(abs(bx-.74),abs(bx+.74)),rw=.036,rail=smoothstep(rw+aa,rw-min(aa,.02),rl)*min(1.,.05/aa+.12)*(outK>0.?smoothstep(0.,6.,mix(90.,-6.,outK)-z+6.):1.),zl=mod(P-z,GAP)/GAP;
      vec3 rc=lampC*(.10+1.5*pow(1.-abs(zl-.5)*2.,3.)*exp(-z*.02))+.02; if(outd&&blue<.5) rc=mix(vec3(.25,.42,.38)*.35,SOD*.8,exp(-max(mouth-z,0.)*.06)*step(mouth,400.)); rc+=dawn*vec3(1.,.55,.2)*.8*exp(-20./z)+vec3(1.,.3,.06)*(.5*ringOn*ring+1.6*fire); rc=mix(rc,GRN*1.3,sig);
      col=mix(col,rc,rail); }
    if(hs==0){ z=600.; col=sky(rd); }
    float len=z/max(rd.z,.02),fogK=outd?.012:.026; vec3 fogC=mix(vec3(.010,.034,.030),vec3(.01,.03,.16)*season,blue);
    if(!(outd&&blue<.5)) col=mix(mix(fogC*(.6+.5*lampK),vec3(.10,.02,.004),fire),col,exp(-z*(blue>.5?(sig>.5||fire>0.?.001:.004):.017)));
    if(!open||hole||blue>.5){ float k=floor(P/GAP);
      for(int i=0;i<15;i++){ float id=k-float(i)+1.,lz=P-id*GAP; if(open&&blue<.5&&lz<mouth) continue; if(lz<-6.||lz>lfar) continue; vec3 lp=lampPos(lz); float al=alive(id)*exp(-max(lz,0.)*.012)*(1.-sig);
        col+=lampC*scatter(rd,lp,len)*fogK*al;
        if(lz>.2&&lz<z+.6){ vec2 dl=d*lz-lp.xy; float w=lz*1.2/res.y,tube=smoothstep(.075+w,.05,abs(dl.y))*smoothstep(.34+w,.31,abs(dl.x)); col+=mix(lampC,vec3(1.),.45)*tube*5.*al; }
        if(blue<.5&&mod(id,8.)<.5) col+=GRN*scatter(rd,signPos(lz),len)*fogK*.55; } }
    if(open&&rowN>0.) for(int i=0;i<11;i++){ float a=clamp(rowN-float(i),0.,1.); if(a<=0.) break; float lz=4.5+7.*float(i); vec3 lp=vec3(2.35-cp.x,1.55-cp.y,lz); col+=SOD*a*scatter(rd,lp,len)*.013; vec2 dl=d*lz-lp.xy; float w=lz*1.2/res.y; col+=mix(SOD,vec3(1.),.45)*a*5.*smoothstep(.075+w,.05,abs(dl.y))*smoothstep(.34+w,.31,abs(dl.x)); }
    col*=(1.+hit*.25)*dim; if(pierce>0.) col+=vec3(1.,.93,.85)*(.006+pierce*pierce*.11)/(length(q-vec2(bend*900.*F,0.))+.02)*pierce;
    vec4 L=texture(layer,uv); o=vec4((col*(1.-L.a*.92)+L.rgb*L.rgb*1.9)*gain,1.); }`;
  // ---- 固定机位的场景
  const SH = HD + `
  uniform sampler2D layer; uniform float gain,mode; uniform float spec[20];
  void fin(vec3 col){ vec4 L=texture(layer,uv); o=vec4((col*(1.-L.a)+L.rgb*L.rgb*1.7)*gain,1.); }`;
  const CORR = SH + `
  uniform float P,grn,zs; const float WX=1.95,TOP=1.35,BOT=1.45; float tubeOn(float id){ float h=h21(vec2(id,5.)); return h<.16?.12+.5*step(.55,h21(vec2(floor(time*9.),id))):1.; }
  vec3 lit(vec3 p,vec3 n){ vec3 c=vec3(0.); float k=floor((P-p.z)/4.); for(int i=-2;i<=2;i++){ float id=k+float(i),z=P-id*4.-2.; vec3 l=vec3(clamp(p.x,-.6,.6),TOP-.08,z)-p; float d2=dot(l,l)+.08; c+=vec3(.62,1.,.80)*tubeOn(id)*(1.-.97*grn)*max(dot(n,l)/sqrt(d2),0.)/d2*.95; }
    vec3 l=vec3(clamp(p.x,-.9,.9),.75,zs-.1)-p; float d2=dot(l,l)+.1; c+=vec3(.08,1.,.48)*grn*max(dot(n,l)/sqrt(d2)*.8+.2,0.)/d2*2.6; return c; }
  void main(){ vec2 q=(uv-vec2(.5,.53))*vec2(res.x/res.y,1.); vec2 d=q/.9; vec3 rd=normalize(vec3(d,1.));
    float zx=WX/max(abs(d.x),1e-4),zy=(d.y>0.?TOP:BOT)/max(abs(d.y),1e-4),z=min(min(zx,zy),90.); vec3 n=zx<zy?vec3(-sign(d.x),0,0):vec3(0,-sign(d.y),0); bool rib=false; float k0=floor(P/4.);
    for(int i=0;i<22;i++){ float rz=P-(k0-float(i))*4.; if(rz<.2) continue; if(rz>z) break; vec2 v=d*rz; if(abs(v.x)>WX-.20||v.y>TOP-.17){ z=rz; n=vec3(0,0,-1); rib=true; break; } }
    vec3 p=vec3(d*z,z); float wz=P-z,aa=z/res.y*1.6; vec3 alb=vec3(.42,.50,.45); bool fl=!rib&&n.y>.5;
    if(!rib&&abs(n.x)>.5){ vec2 g=vec2(wz,p.y)/vec2(.30,.15); g.x+=.5*mod(floor(g.y),2.); vec2 f=abs(fract(g)-.5); float gr=max(smoothstep(.5-.03-aa*3.,.5,f.x),smoothstep(.5-.06-aa*6.,.5,f.y))*exp(-z*.12); alb=mix(vec3(.50,.60,.54),vec3(.20,.25,.22),gr)*(.75+.35*h21(floor(g)))*(.55+.6*fbm(vec2(wz*.6,p.y*2.))); alb=mix(alb,vec3(.10,.28,.20),smoothstep(-.52,-.54,p.y)*.8); }
    else if(fl){ alb=vec3(.16,.19,.17)*(.6+.7*fbm(p.xz*vec2(2.,0.)+vec2(0.,wz*2.))); float ty=abs(p.x); if(ty<.22){ vec2 f=fract(vec2(p.x,wz)/.11)-.5; alb=mix(vec3(.50,.40,.08),vec3(.75,.62,.16),smoothstep(.36,.24,length(f))*exp(-z*.2)); } }
    else if(!rib) alb=vec3(.22,.26,.24);
    vec3 li=lit(p+n*.01,n)+vec3(.012,.020,.016); vec3 col=alb*li;
    if(fl){ float w=.02+.05*fbm(vec2(p.x*3.,wz*3.)); for(int i=0;i<14;i++){ float id=k0-float(i),lz=P-id*4.-2.; if(lz<.3) continue; vec2 v=vec2(d.x,-d.y)*lz; vec2 c=vec2(0.,TOP-.08+2.*BOT); v.y=-d.y*lz; float dy=abs(v.y-c.y+0.)/(w*lz*2.+.10),dx=max(abs(v.x)-.6,0.)/(w*lz+.04); col+=vec3(.6,1.,.8)*tubeOn(id)*(1.-grn)*.16*exp(-dy*dy-dx*dx)*exp(-lz*.05); }
      vec2 v=vec2(d.x,-d.y)*zs; float dy=abs(v.y-(.80+2.*BOT))/.75,dx=max(abs(v.x)-.95,0.)/.22; col+=vec3(.08,1.,.48)*grn*.55*exp(-dy*dy-dx*dx); }
    for(int i=0;i<18;i++){ float id=k0-float(i),lz=P-id*4.-2.; if(lz<.3||lz>z+.4) continue; vec2 v=d*lz; float w=lz*1.4/res.y; col+=vec3(.75,1.,.88)*tubeOn(id)*(1.-.985*grn)*2.6*smoothstep(.045+w,.03,abs(v.y-(TOP-.08)))*smoothstep(.6+w,.58,abs(v.x))*exp(-lz*.02); }
    col=mix(vec3(.010,.030,.020)*(1.-.6*grn),col,exp(-z*.045)); fin(col*1.5); }`;
  // ---- 立体场景共用：光线步进。每个场景自己写 map()
  const BX = SH + `
  float bx(vec3 p,vec3 b){ vec3 q=abs(p)-b; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.); }
  float bx2(vec2 p,vec2 b){ vec2 q=abs(p)-b; return length(max(q,0.))+min(max(q.x,q.y),0.); }`;
  const RM = `
  vec3 nrm(vec3 p,float e){ vec2 k=vec2(1.,-1.); return normalize(k.xyy*map(p+k.xyy*e)+k.yyx*map(p+k.yyx*e)+k.yxy*map(p+k.yxy*e)+k.xxx*map(p+k.xxx*e)); }
  float occ(vec3 p,vec3 n){ float a=0.,s=1.; for(int i=1;i<=4;i++){ float h=.05*float(i*i)*.8; a+=(h-map(p+n*h))*s; s*=.6; } return clamp(1.-2.2*a,0.,1.); }
  float mar(vec3 ro,vec3 rd,float t,float far,int n,float k){ for(int i=0;i<n;i++){ float d=map(ro+rd*t); if(d<.0009*t+.0004) break; t+=d*k; if(t>far) break; } return t; }
  float shad(vec3 p,vec3 l,float far,float k){ float r=1.,t=.04; for(int i=0;i<34;i++){ float h=map(p+l*t); r=min(r,k*h/t); t+=clamp(h,.02,.5); if(r<.003||t>far) break; } return clamp(r,0.,1.); }
  vec3 ray(float F){ vec2 q=(uv-vec2(.5,.53))*vec2(res.x/res.y,1.); return normalize(vec3(q,F)); }`;
  // 夜里没人的车厢
  const CAR = BX + `uniform float k1,k2,k3; float gl0;
  float map(vec3 p){ float x=abs(p.x),y=p.y; float bay=mod(p.z,6.6),zr=mod(p.z,2.2)-1.1; bool door=bay>4.4;
    float hole=door?bx2(vec2(abs(zr)-.36,y-.12),vec2(.25,.44))-.05:bx2(vec2(zr,y-.14),vec2(.86,.36))-.07; float d=max(1.42-x,-hole); d=min(d,1.49-x); d=min(d,min(y+1.35,.98-y)); d=min(d,(2.06-x-y)*.707); d=min(d,18.2-p.z);
    float bz=abs(bay-2.2)-1.92; d=min(d,max(bx2(vec2(x-1.22,y+.93),vec2(.23,.055))-.03,bz)); d=min(d,max(bx2(vec2(x-1.39,y+.62),vec2(.035,.23))-.03,bz)); d=min(d,max(bx2(vec2(x-1.30,y+1.2),vec2(.12,.16)),bz));
    float pz=abs(bay-2.2)-1.98; d=min(d,length(vec2(x-.98,pz))-.018); d=min(d,length(vec2(x-.70,y-.70))-.014);
    float sz=mod(p.z,.44)-.22,sw=.035*sin(time*2.6+floor(p.z/.44)*.35)*(.70-y); vec3 s=vec3(x-.70-sw*sign(p.x),y,sz); d=min(d,bx(s-vec3(0.,.58,0.),vec3(.006,.12,.016))); vec2 h=vec2(length(vec2(s.z,s.y-.40))-.058,s.x); d=min(d,length(h)-.010); 
    if(p.z>17.9) d=min(d,max(18.1-p.z,-bx2(vec2(p.x,y+.25),vec2(.40,1.02)))); return d; }`+RM+`
  vec3 outC(){ return mode<.5?vec3(1.,.50,.15):vec3(.42,.66,1.); }
  // 窗外：两层远近不同的灯往后退
  vec3 outside(vec3 p,vec3 rd){ vec3 c=outC()*.010*(1.2-rd.y); for(int i=0;i<3;i++){ float X=3.+5.*float(i*i)+1.,t=(X-1.5)/max(abs(rd.x),.05); vec3 q=p+rd*t; float cs=2.3+2.*float(i),z=(q.z-k3*1.)/cs,id=floor(z); float r=h21(vec2(id,float(i)+sign(rd.x)*3.)); vec2 v=vec2((fract(z)-.5)*cs/(1.+.55*float(2-i)),q.y-(.2+1.5*(r-.4)*float(i+1)*.6)); float R=.05+.05*float(i); c+=mix(outC(),vec3(1.,.9,.75),r*.6)*step(.25,r)*(smoothstep(R,R*.4,length(v))*3.+.05/(dot(v,v)*6.+.12))*exp(-t*.02); } return c; }
  vec3 shade(vec3 p,vec3 n,vec3 rd,bool full){ float x=abs(p.x); vec3 LC=mode<.5?vec3(1.,.70,.36):vec3(.74,.88,1.);
    if(x>1.455&&p.z<18.){ vec2 g=vec2(p.z*1.,p.y); vec3 c=outside(p,rd); if(k2>.01){ float u=g.x*1.-g.y*.55,s=vn(vec2(u*95.,g.y*3.+time*2.3))*vn(vec2(u*31.+4.,g.y*1.3+time*1.1)),dr=vn(g*95.+3.)*vn(g*41.); c=c*(1.+.5*k2*(vn(g*30.)-.5))+outC()*k2*(smoothstep(.42,.70,s)*.075+smoothstep(.52,.72,dr)*.10); } return c+LC*k1*.012; }
    vec3 alb=vec3(.42,.43,.42); float ref=.0; float bay=mod(p.z,6.6); bool dr=bay>4.4;
    if(p.y<-1.33){ alb=vec3(.17,.18,.18)*(.75+.5*h21(floor(p.xz*90.))); ref=.35; if(dr&&x>.98) alb=mix(alb,vec3(.6,.46,.06),step(1.1,x)); }
    else if(p.y<-.35&&x>.92&&!dr&&n.y+n.x*-sign(p.x)>.2&&p.y>-1.06){ float w=fract(p.z*7.),w2=vn(vec3(p*70.).xz+p.y*50.); alb=(mode<.5?vec3(.26,.07,.05):vec3(.05,.10,.30))*(.55+.8*w2); }
    else if(length(vec2(x-.98,abs(bay-2.2)-1.98))<.03||length(vec2(x-.70,p.y-.70))<.03){ alb=vec3(.55); ref=.5; }
    else if(abs(x-.70)<.1&&p.y>.30&&p.y<.7) alb=vec3(.72,.70,.62); else if(x>1.35) alb=dr?vec3(.34,.36,.38):vec3(.46,.46,.44);
    if(p.y>.96){ float lz=abs(fract(p.z/2.2)-.5); if(abs(x-.42)<.065&&lz<.44){ float id=floor(p.z/2.2); float fl=h21(vec2(id,3.))<.2?.25+.5*step(.4,h21(vec2(floor(time*11.),id))):1.; return LC*2.6*k1*fl; } }
    vec3 c=vec3(0.); for(int i=0;i<2;i++){ vec2 l=vec2(i==0?.42:-.42,.93)-p.xy; float d=length(l)+.04; c+=LC*k1*max(dot(n.xy,l/d),0.)/d*.42; } c+=LC*k1*.035;
    // 外面的灯一道道扫进来：穿过车窗才照得到
    for(int i=0;i<4;i++){ float sd=i<2?1.:-1.,zl=mod(k3+float(i)*4.9+(i<2?0.:2.2),19.6)-1.5; vec3 L=vec3(sd*3.0,1.05,zl),v=L-p; float tt=(sd*1.42-p.x)/v.x; vec3 q=p+v*tt; float b2=mod(q.z,6.6),zr=mod(q.z,2.2)-1.1; float hole=b2>4.4?bx2(vec2(abs(zr)-.36,q.y-.12),vec2(.25,.44)):bx2(vec2(zr,q.y-.14),vec2(.88,.40)); float m=smoothstep(.05,-.05,hole)*step(0.,tt)*step(tt,1.); if(m<=0.) continue; float d2=dot(v,v); c+=outC()*m*max(dot(n,normalize(v)),0.)*15./(d2+1.)*(full?.35+.65*shad(p+n*.01,normalize(v),1.6,14.):1.); }
    return alb*c+ref*.02*LC*k1; }
  void main(){ vec3 rd=ray(.80),ro=vec3(0.); float t=mar(ro,rd,.25,24.,96,.92); vec3 p=rd*t,n=nrm(p,.0012*t+.0004); float a=occ(p,n); vec3 c=shade(p,n,rd,true)*(abs(p.x)>1.455?1.:mix(.25,1.,a));
    if(p.y<-1.33||(abs(p.x)>1.455)){ vec3 n2=n; if(p.y<-1.33) n2=normalize(n+vec3(vn(p.xz*24.)-.5,0.,vn(p.xz*24.+7.)-.5)*.05); vec3 r=reflect(rd,n2); float t2=mar(p+n*.02,r,.02,14.,40,1.); vec3 q=p+n*.02+r*t2; float f=pow(1.-max(dot(-rd,n),0.),4.); c+=shade(q,nrm(q,.004),r,false)*(p.y<-1.33?.10+.45*f:.05+.40*f); }
    c=mix(c,outC()*.02+vec3(.004),1.-exp(-t*.035)); fin(c*1.7); }`;
  // 隧道里一圈圈灯管：最近的一圈是现在的声音，越远越早
  const EQ = SH + `uniform vec4 hist[120]; const float R=3.05,CY=.15,FL=-2.15;
  float hs(int r,int b){ int i=r*20+b; return hist[i/4][i%4]; }
  float ringOn(float zz){ float s=0.; int r=int(clamp(zz,0.,23.)); for(int b=2;b<20;b+=4) s+=hs(r,b); return s/5.; }
  vec3 colr(float v,float b){ return mix(mix(vec3(.08,.26,1.),vec3(.45,.85,1.),smoothstep(.1,.55,v)),vec3(1.,.55,.20),smoothstep(.62,.95,v)); }
  vec3 wall(vec3 p,float z,float ang){ float ph=(z-1.2)/1.5,k=floor(ph+.5),dz=(ph-k)*1.5; float up=1.-abs(ang-1.5708)/3.14159; up=ang<-1.5708?1.-(ang+4.7124)/3.14159:up; up=clamp(up,0.,1.); float fb=(1.-up)*22.,b=floor(fb),aa=z/res.y*1.3;
    float g=fbm(vec2(z*.7,ang*3.)),dp=fbm(vec2(z*2.6,ang*.8+3.)); float seam=smoothstep(.96-min(aa,.3),1.,abs(fract((z+.45)/1.5)-.5)*2.); vec3 alb=vec3(.20,.22,.24)*(.4+.6*g+.5*dp*dp)*(1.-.6*seam); vec3 c=vec3(0.);
    for(int i=-1;i<=1;i++){ float kk=k+float(i); if(kk<0.||kk>23.) continue; float d=z-(1.2+kk*1.5); int r=int(kk); float cb=clamp(fb,0.,19.); float v=mix(hs(r,int(cb)),hs(r,min(int(cb)+1,19)),fract(cb)); c+=alb*colr(v,cb)*pow(v,1.6)*(.16/(d*d+.07)); }
    if(k>=0.&&k<24.&&b<20.){ float v=hs(int(k),int(b)); float on=smoothstep(.05,.7,v); float seg=smoothstep(.5,.5-.10,abs(fract(fb)-.5)); float tube=smoothstep(.055+aa,.035,abs(dz))*seg; c=mix(c,vec3(.02,.025,.03),smoothstep(.11+aa,.09,abs(dz))*.8); c+=colr(v,b)*tube*(.03+4.6*pow(on,1.9)); } return c*exp(-z*.022); }
  vec3 tun(vec3 ro,vec3 rd,out float z,out vec3 pp){ vec2 o=ro.xy-vec2(0.,CY); float a=dot(rd.xy,rd.xy),b=dot(o,rd.xy),c=dot(o,o)-R*R; float t=(-b+sqrt(max(b*b-a*c,0.)))/max(a,1e-5); t=min(t,90.); pp=ro+rd*t; z=pp.z; return wall(pp,z,atan(pp.y-CY,pp.x)); }
  void main(){ vec2 q=(uv-vec2(.5,.53))*vec2(res.x/res.y,1.); vec3 rd=normalize(vec3(q,.86)); float z; vec3 p; vec3 c=tun(vec3(0.),rd,z,p); float tf=rd.y<0.?FL/rd.y:1e3;
    if(p.y<FL){ vec3 f=rd*tf; float g=fbm(f.xz*vec2(2.2)),rp=(fbm(vec2(f.x*2.,f.z*3.+time*.4))-.5)*.07; vec3 r=normalize(vec3(rd.x+rp,-rd.y+abs(rp)*.4,rd.z)); float z2; vec3 p2; vec3 rc=tun(f,r,z2,p2); float wet=smoothstep(.34,.60,fbm(f.xz*vec2(.8,.5))); c=rc*mix(.12,.62,wet)+vec3(.010,.013,.020)*g; float sl=smoothstep(.30,.27,abs(fract(f.z/.7)-.5))*smoothstep(1.32,1.28,abs(f.x)); float rr0=(f.z-1.2)/1.5; float am=ringOn(rr0); c+=vec3(.12,.20,.38)*(.25+g)*(.35+.65*sl)*pow(am,1.4)*1.1*exp(-f.z*.03);
      float aa=f.z/res.y*1.3,rl=min(abs(f.x-.74),abs(f.x+.74)); c=mix(c,vec3(.35,.55,.95)*(.10+1.1*pow(ringOn(rr0),1.8)),smoothstep(.036+aa,.02,rl)*.9); z=f.z; }
    float gw=0.; vec3 fc=vec3(0.); for(int i=0;i<24;i++){ float zz=1.2+1.5*float(i); if(zz>z) break; fc+=colr(ringOn(float(i)),0.)*pow(ringOn(float(i)),2.)*.0035; } fin((c+fc)*1.25); }`;
  // 往下看不到底的旋转楼梯
  const STAIR = BX + `uniform float k1,k2,k3; const float HH=3.0,RI=1.02,RO=2.75;
  float map(vec3 p){ float r=length(p.xy),a=atan(p.y,p.x)/6.28318; float st=22.,aq=(floor(a*st)+.5)/st; float u=p.z/HH-a,uq=p.z/HH-aq; float dz=(u-floor(u+.5))*HH,dq=(uq-floor(uq+.5))*HH; float rb=max(RI-r,r-RO);
    float d=max(abs(dq-.0)-.045,rb); d=max(d,-1.); float sf=max(abs(dz-.13)-.07,rb); d=min(d,sf); d=min(d,RO-r); d=min(d,length(vec2(r-RI-.02,dz+.92))-.032); d=min(d,length(vec2(r-RI-.02,dz+.10))-.018);
    float ac=(fract(a*st*2.)-.5)/(st*2.)*6.28318*r; d=min(d,max(length(vec2(r-RI-.02,ac))-.010,abs(dz+.50)-.42)); d=min(d,max(RO-.035-r,abs(dz+.92)-.03)); return d*.62; }`+RM+`
  void main(){ vec3 rd=ray(.80); float t=mar(vec3(0.),rd,.35,46.,130,1.); vec3 c=vec3(0.); vec3 A=vec3(1.,.55,.20),B=vec3(.30,.55,1.);
    if(t<46.){ vec3 p=rd*t,n=nrm(p,.0015*t+.0005); float a=occ(p,n),r=length(p.xy); vec3 alb=r>RO-.03?mix(vec3(.34,.36,.35),vec3(.16,.22,.24),step(0.,sin(0.)))*(.6+.6*fbm(vec2(atan(p.y,p.x)*4.,p.z*1.2))):vec3(.42,.40,.37)*(.7+.5*fbm(p.xy*6.)); if(r<RI+.07) alb=vec3(.30,.17,.09);
      vec3 li=B*.020; float k=floor(p.z/HH); for(int i=-1;i<=2;i++){ float id=k+float(i); if(id<0.) continue; float on=smoothstep(0.,1.,k1-id); if(on<=0.) continue; float th=id*2.1+.6; vec3 L=vec3(cos(th)*(RO-.25),sin(th)*(RO-.25),id*HH+th/6.28318*HH-1.55); vec3 v=L-p; float d2=dot(v,v)+.12; vec3 l=v/sqrt(d2); li+=A*on*max(dot(n,l)*.85+.15,0.)*2.9/d2*(i>=0&&i<=1?.25+.75*shad(p+n*.012,l,sqrt(d2)-.1,9.):.6); }
      if(k2>0.) for(int j=0;j<3;j++){ float ph=k3-float(j)*1.0; if(ph<0.) continue; float th=ph*6.28318; vec3 L=vec3(cos(th)*1.75,sin(th)*1.75,ph*HH-.95); vec3 v=L-p; float d2=dot(v,v)+.10; li+=vec3(.75,.90,1.)*k2*max(dot(n,v/sqrt(d2))*.8+.2,0.)*1.25/d2; }
      c=alb*li*mix(.2,1.,a); c=mix(c,vec3(.003,.006,.014),1.-exp(-t*.040)); }
    for(int i=0;i<12;i++){ float id=float(i),on=smoothstep(0.,1.,k1-id); if(on<=0.) break; float th=id*2.1+.6; vec3 L=vec3(cos(th)*(RO-.12),sin(th)*(RO-.12),id*HH+th/6.28318*HH-1.55); float b=dot(L,rd); if(b<0.||b>t+.3) continue; float d=length(L-rd*b); c+=A*on*(smoothstep(.085,.06,d)*4.+.010/(d*d+.02)*.5); }
    if(k2>0.) for(int j=0;j<3;j++){ float ph=k3-float(j)*1.0; if(ph<0.) continue; float th=ph*6.28318; vec3 L=vec3(cos(th)*1.75,sin(th)*1.75,ph*HH-.95); float b=dot(L,rd); if(b<.1||b>t+.2) continue; float d=length(L-rd*b); c+=vec3(.8,.92,1.)*k2*(smoothstep(.10,.05,d)*5.+.010/(d*d+.03)); }
    fin(c*1.6); }`;
  // 一个房间：门慢慢合上，光收成一条缝
  const ROOM = BX + `uniform float k1,k2; const float ZW=6.2;
  float map(vec3 p){ float d=min(min(2.5-abs(p.x),p.y+1.35),1.55-p.y); vec2 dq=vec2(p.x-.15,p.y+.25); float hole=bx2(dq,vec2(.50,1.10)); float w=max(max(ZW-p.z,p.z-ZW-.14),-hole); d=min(d,w); d=min(d,max(bx2(dq,vec2(.58,1.18)),max(abs(p.z-ZW+.02)-.04,-hole)));
    float an=k1*1.35; vec3 h=p-vec3(-.35,-.25,ZW+.04); float ca=cos(an),sa=sin(an); h.xz=vec2(h.x*ca+h.z*sa,-h.x*sa+h.z*ca); d=min(d,bx(h-vec3(.495,0.,0.),vec3(.488,1.09,.024))); d=min(d,length(h-vec3(.90,-.02,-.06))-.035);
    vec3 c=p-vec3(-.55,-1.35,3.9); float q=.45; c.xz=mat2(cos(q),-sin(q),sin(q),cos(q))*c.xz; d=min(d,bx(c-vec3(0.,.46,0.),vec3(.22,.018,.21))); vec3 l=vec3(abs(c.x)-.20,c.y-.22,abs(c.z)-.19); d=min(d,bx(l,vec3(.016,.23,.016))); d=min(d,bx(vec3(abs(c.x)-.20,c.y-.70,c.z+.19),vec3(.016,.25,.016))); d=min(d,bx(c-vec3(0.,.86,-.19),vec3(.20,.055,.012))); d=min(d,bx(c-vec3(0.,.68,-.19),vec3(.20,.03,.012)));
    vec3 b=p-vec3(1.75,-1.35,4.6); d=min(d,bx(b-vec3(0.,.36,0.),vec3(.62,.03,1.2))); d=min(d,bx(b-vec3(0.,.18,1.1),vec3(.6,.18,.04))); d=min(d,bx(b-vec3(0.,.18,-1.1),vec3(.6,.18,.04))); d=min(d,bx(b-vec3(0.,.48,0.),vec3(.58,.09,1.14))-.04); d=min(d,bx(p-vec3(-1.75,.30,ZW-.03),vec3(.36,.26,.02))); return d; }`+RM+`
  void main(){ vec3 rd=ray(.92); vec3 A=vec3(1.,.55,.20),L=vec3(.35,.55,ZW+3.4); float t=mar(vec3(0.),rd,.3,16.,100,1.); vec3 p=rd*t,c; 
    if(p.z>ZW+.2){ c=A*mix(1.2,2.6,smoothstep(1.4,-.4,p.y))*(.6+.4*exp(-abs(p.x-.35))); } else { vec3 n=nrm(p,.0012*t+.0005); float a=occ(p,n); vec3 alb=vec3(.36,.38,.40); if(p.y<-1.33){ float pl=floor(p.x/.16),e=smoothstep(.47,.5,abs(fract(p.x/.16)-.5)); alb=vec3(.34,.20,.11)*(.6+.5*h21(vec2(pl,floor(p.z/1.6+pl*.37)))+.4*fbm(vec2(p.x*14.,p.z*1.3)))*(1.-.6*e); } else if(p.x>1.05&&p.y<-.65&&p.z>3.3) alb=vec3(.42,.42,.46); else if(length(p.xz-vec2(-.55,3.9))<.45&&p.y<-.4) alb=vec3(.20,.12,.07); else if(abs(p.x+1.75)<.36&&abs(p.y-.30)<.26&&p.z>ZW-.1) alb=abs(p.x+1.75)<.31&&abs(p.y-.30)<.21?vec3(.30,.26,.20)*(.5+fbm(p.xy*5.)):vec3(.05);
      vec3 v=L-p; float d2=dot(v,v); vec3 l=v/sqrt(d2); float s=shad(p+n*.012,l,sqrt(d2)-.2,26.); vec3 li=A*max(dot(n,l),0.)*s*62./(d2+4.); float bnc=.05+k1; li+=A*bnc*.16*(max(-n.z,0.)*.0+.4+.6*max(dot(n,normalize(vec3(.15,-1.2,4.2)-p)),0.))/(1.+.12*dot(p-vec3(.15,-1.2,4.4),p-vec3(.15,-1.2,4.4)))*2.; li+=vec3(.10,.17,.32)*.16*(.6+.4*n.y); c=alb*li*mix(.2,1.,a); }
    float g=0.; for(int i=0;i<16;i++){ float tt=(float(i)+h21(uv*res+fract(time)*7.))/16.*min(t,ZW+.1); vec3 q=rd*tt,v=L-q; g+=shad(q,normalize(v),length(v)-.2,30.)/(1.+.10*dot(v,v)); } c+=A*g/16.*.30*(.7+.6*fbm(p.xy*2.+time*.1));
    vec2 gp=vec2(p.x-.64,p.y+.25); if(k1<.02) c+=A*k2*1.6*smoothstep(.030,.004,abs(gp.x))*step(abs(gp.y),1.09)*step(ZW-.1,p.z); fin(c*1.5); }`;
  // 高速冲过钢架桥
  const BRIDGE = BX + `uniform float P; 
  float seg2(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,s=b-a; return length(q-s*clamp(dot(q,s)/dot(s,s),0.,1.)); }
  float map(vec3 p){ float x=abs(p.x),z=mod(p.z-P,5.)-2.5; float side=abs(x-2.7); float d=max(abs(z)-.10,side-.12); d=max(d,p.y-2.75); d=min(d,bx2(vec2(side,p.y-2.75),vec2(.15,.13))); d=min(d,bx2(vec2(side,p.y+1.25),vec2(.13,.16)));
    float dg=min(seg2(vec2(z,p.y),vec2(-2.5,-1.2),vec2(0.,2.7)),seg2(vec2(z,p.y),vec2(2.5,-1.2),vec2(0.,2.7))); d=min(d,max(dg-.085,side-.07)); d=min(d,max(bx2(vec2(z,p.y-2.75),vec2(.09,.13)),x-2.7)); d=min(d,max(max(seg2(vec2(z,x),vec2(0.,2.7),vec2(2.5,0.))-.05,abs(p.y-2.75)-.05),x-2.7)); d=min(d,max(max(seg2(vec2(z,x),vec2(0.,2.7),vec2(-2.5,0.))-.05,abs(p.y-2.75)-.05),x-2.7));
    float sz=mod(p.z-P,.625)-.3125; d=min(d,bx(vec3(p.x,p.y+2.02,sz),vec3(1.30,.09,.13))); d=min(d,max(bx2(vec2(z,p.y+2.3),vec2(.12,.18)),x-2.8)); d=min(d,bx2(vec2(x-.74,p.y+1.86),vec2(.035,.07))); d=min(d,bx2(vec2(x-1.75,p.y+2.15),vec2(.09,.14))); return d; }`+RM+`
  vec3 sk(vec3 r){ float y=max(r.y,0.); vec3 c=mix(vec3(.80,.20,.05)*.50,vec3(.045,.060,.150),smoothstep(0.,.12,y)); c=mix(c,vec3(.004,.009,.036),smoothstep(.07,.42,y)); float n=fbm(vec2(r.x*2.2/(y+.25),y*9.+2.)); c+=vec3(1.,.36,.16)*smoothstep(.45,.75,n)*.13*exp(-y*7.); c+=vec3(1.,.55,.22)*(.010/(length(r.xy-vec2(.0,.02))+.02)); return c; }
  void main(){ vec3 rd=ray(.70); float t=mar(vec3(0.),rd,.2,70.,120,1.); vec3 c; if(t<70.){ vec3 p=rd*t,n=nrm(p,.001*t+.0005); float a=occ(p,n); vec3 alb=vec3(.060,.052,.056)*(.6+.7*fbm(vec2(p.z-P,p.y*2.+p.x)*2.)); bool rl=abs(abs(p.x)-.74)<.05&&p.y>-1.80; vec3 l=normalize(vec3(0.,.10,1.)); float rim=pow(1.-max(dot(n,-rd),0.),2.); c=alb*(vec3(.16,.24,.45)*(.55+.45*n.y)+vec3(1.,.38,.12)*max(dot(n,l),0.)*2.)*mix(.3,1.,a)+vec3(1.,.40,.14)*rim*.085*a; if(rl) c+=sk(reflect(rd,vec3(0,1,0)))*.8;
      float zl=mod(P,20.); for(int i=0;i<5;i++){ vec3 L=vec3(2.45,2.2,float(i)*20.+zl-10.),v=L-p; float d2=dot(v,v)+.2; c+=alb*vec3(.55,.75,1.)*max(dot(n,v/sqrt(d2)),0.)*26./d2; } c=mix(c,mix(vec3(.18,.055,.030),vec3(.012,.020,.055),smoothstep(-.1,.3,rd.y)),1.-exp(-t*.017)); }
    else { if(rd.y>0.) c=sk(rd); else { float d=9./max(-rd.y,.004); vec2 w=vec2(rd.x*d,d*rd.z-P); float rp=(fbm(w*vec2(.25,.10)+time*.2)-.47); vec3 r=normalize(vec3(rd.x+rp*.12,-rd.y+abs(rp)*.10+.01,rd.z)); c=sk(r)*vec3(.55,.62,.75)*(.55+.6*rp); } }
    float zl=mod(P,20.); for(int i=0;i<5;i++){ vec3 L=vec3(2.45,2.2,float(i)*20.+zl-10.); if(L.z<.5) continue; float b=dot(L,rd); if(b>t+.4) continue; float d=length(L-rd*b); c+=vec3(.6,.8,1.)*(smoothstep(.12,.06,d)*4.+.02/(d*d+.03)*.6); } fin(c*1.5); }`;
  const DOWN = HD + `uniform sampler2D src; uniform float th; void main(){ vec2 e=1./vec2(textureSize(src,0)); vec3 c=vec3(0.); for(int i=0;i<4;i++) for(int j=0;j<4;j++) c+=min(texture(src,uv+e*(vec2(i,j)-1.5)).rgb,vec3(12.)); c/=16.; float l=max(c.r,max(c.g,c.b)); o=vec4(c*smoothstep(th,th+.5,l),1.); }`;
  const BLUR = HD + `uniform sampler2D src; uniform vec2 dir; void main(){ vec3 c=vec3(0.); float s=0.; for(int i=-12;i<=12;i++){ float w=exp(-float(i*i)/50.); c+=texture(src,uv+dir*float(i)/vec2(textureSize(src,0))).rgb*w; s+=w; } o=vec4(c/s,1.); }`;
  const POST = HD + `uniform sampler2D src,b1,b2; uniform float fade,fr,zoomB,sat; void main(){
    vec2 q=uv-.5; float ca=.0011*dot(q,q)*4.; ca+=zoomB*.012; vec3 c=vec3(texture(src,uv+q*ca).r,texture(src,uv).g,texture(src,uv-q*ca).b); if(zoomB>.02){ vec3 s=vec3(0.); for(int i=1;i<=8;i++) s+=texture(src,uv-q*float(i)*.012*zoomB).rgb; c=mix(c,s/8.,.55); }
    c+=texture(b1,uv).rgb*.32+texture(b2,uv).rgb*.42; c*=1.18; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.05));
    c*=1.-dot(q,q)*.75; float g=h21(uv*res+fr*vec2(13.7,7.1))-.5; c+=g*.050*(1.-.5*c.g); o=vec4(c*fade,1.); }`;
  const mkp = fs => { const p = gl.createProgram(); for (const [ty, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(ty); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); return { p, u: {} }; };
  const progs = { scene: mkp(SCENE), down: mkp(DOWN), blur: mkp(BLUR), post: mkp(POST), corr: mkp(CORR), car: mkp(CAR), eq: mkp(EQ), stair: mkp(STAIR), room: mkp(ROOM), bridge: mkp(BRIDGE) };
  const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const tex = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  const tgt = (w, h) => { const t = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; };
  const A = tgt(PW, PH), B1 = tgt(480, 270), B1b = tgt(480, 270), B2 = tgt(120, 68), B2b = tgt(120, 68), LTX = tex(), DTX = tex(); let dKey = null;
  function run(name, dst, un) {
    const g = progs[name]; gl.useProgram(g.p); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.viewport(0, 0, dst ? dst.w : PW, dst ? dst.h : PH);
    let unit = 0; un = { res: [PW, PH], ...un };
    for (const k in un) { const l = g.u[k] ??= gl.getUniformLocation(g.p, k), v = un[k]; if (!l) continue; if (v instanceof WebGLTexture) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(l, unit++); } else if (Array.isArray(v)) v.length === 480 ? gl.uniform4fv(l, v) : v.length === 9 ? gl.uniformMatrix3fv(l, false, v) : v.length === 3 ? gl.uniform3f(l, ...v) : gl.uniform2f(l, ...v); else gl.uniform1f(l, v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return {
    // 漆在世界里的字：只有内容变了才重新上传
    decal(cv2, key) { if (key === dKey) return; dKey = key; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, DTX); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv2); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT); },
    scene(layer, t, e, w, first, shot, un) {
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, LTX); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, layer);
      if (first) { gl.bindFramebuffer(gl.FRAMEBUFFER, A.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      if (shot) run(shot, A, { layer: LTX, time: t, gain: w, ...un });
      else run('scene', A, { layer: LTX, decal: DTX, time: t, cam: e.M.flat(), cp: [e.x, e.y], F: e.f, R: e.R, rowN: e.row, P: e.p, mouth: e.mouth, bend: e.bend, lampK: e.lampK, dead: e.dead, lfar: e.lfar, ring: e.ring, ringOn: e.ringOn, ringR: e.ringR, blue: e.blue, dawn: e.dawn, hit: e.hit, outK: e.out, gain: w,
        lampC: e.lampC, season: e.season, flood: e.flood, fire: e.fire, fireZ: e.fireZ, sig: e.sig, dim: e.dim, pierce: e.pierce, dream: e.dream || 0 });
      gl.disable(gl.BLEND);
    },
    post(t, fade, zoomB = 0) {
      run('down', B1, { src: A.t, th: .55 }); run('blur', B1b, { src: B1.t, dir: [1, 0] }); run('blur', B1, { src: B1b.t, dir: [0, 1] });
      run('down', B2, { src: B1.t, th: 0 }); run('blur', B2b, { src: B2.t, dir: [1, 0] }); run('blur', B2, { src: B2b.t, dir: [0, 1] });
      run('post', null, { src: A.t, b1: B1.t, b2: B2.t, fade, zoomB, fr: Math.floor(t * 30) % 997 }); return cv;
    },
  };
})();
