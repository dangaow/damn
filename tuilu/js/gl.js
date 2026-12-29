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
    if(!rib&&abs(n.x)>.5){ vec2 g=vec2(wz,p.y)/vec2(.20,.10); g.x+=.5*mod(floor(g.y),2.); vec2 f=abs(fract(g)-.5); float gr=max(smoothstep(.5-.018-aa*3.,.5,f.x),smoothstep(.5-.036-aa*6.,.5,f.y))*exp(-z*.12); alb=mix(vec3(.50,.57,.52),vec3(.13,.16,.14),gr)*(.88+.18*h21(floor(g)))*(.42+.85*fbm(vec2(wz*.9,p.y*.7)))*(1.-.45*smoothstep(.55,.85,fbm(vec2(wz*5.,p.y*.45+2.)))); vec2 tl=vec2(h21(floor(g)+3.),h21(floor(g)+8.))-.5; n=normalize(n+vec3(0.,tl.y,tl.x)*.030); alb=mix(alb,vec3(.10,.28,.20),smoothstep(-.52,-.54,p.y)*.8); }
    else if(fl){ alb=vec3(.16,.19,.17)*(.6+.7*fbm(p.xz*vec2(2.,0.)+vec2(0.,wz*2.))); float ty=abs(p.x); if(ty<.22){ vec2 f=fract(vec2(p.x,wz)/.11)-.5; alb=mix(vec3(.50,.40,.08),vec3(.75,.62,.16),smoothstep(.36,.24,length(f))*exp(-z*.2)); } }
    else if(!rib) alb=vec3(.22,.26,.24);
    vec3 li=lit(p+n*.01,n)+vec3(.012,.020,.016); vec3 col=alb*li; if(!rib&&abs(n.x)>.5){ vec3 r=reflect(rd,n); for(int i=0;i<12;i++){ float id=k0-float(i)+1.,lz=P-id*4.-2.; if(lz<.2) continue; vec3 L=vec3(clamp(p.x+r.x*2.,-.6,.6),TOP-.08,lz)-p; float b=max(dot(L,r),0.),d=length(L-r*b); col+=vec3(.62,1.,.80)*tubeOn(id)*(1.-.97*grn)*exp(-d*d*(p.y>-.53?26.:60.))*.42*step(.01,b)*exp(-lz*.03); } vec3 G=vec3(clamp(p.x,-.9,.9),.75,zs)-p; float b=max(dot(G,r),0.),d=length(G-r*b); col+=vec3(.08,1.,.48)*grn*exp(-d*d*9.)*.35; } if(!rib&&n.y<-.5){ float pi=min(abs(abs(p.x)-1.35),abs(abs(p.x)-1.12)); col*=mix(.35,1.,smoothstep(.03,.075,pi)); col+=vec3(.30,.42,.36)*li*smoothstep(.040,.010,pi)*.45; }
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
  const CAR = BX + `uniform float k1,k2,k3; int gid; float stp;
  void u(inout float d,float v,int id){ if(v<d){ d=v; gid=id; } }
  float map(vec3 p){ float x=abs(p.x),y=p.y,cb=abs(mod(p.z+1.1,6.6)-3.3),zd=mod(p.z-2.2,6.6)-3.3,zw=cb-1.05,bz=cb-1.95; gid=0; float d=50.;
    float win=bx2(vec2(zw,y-.17),vec2(.80,.33))-.09,dr=bx2(vec2(zd,y+.33),vec2(.70,1.02))-.03; float lean=max(0.,y-.15)*.10;
    u(d,max(max(1.42-lean-x,-win),-dr),1); u(d,max(abs(win-.012)-.020,1.405-lean-x),2);
    if(abs(zd)<.80){ float lf=bx2(vec2(abs(zd)-.36,y-.14),vec2(.17,.33))-.06; u(d,max(max(1.485-x,-lf),.007-abs(zd)),3); u(d,max(abs(lf-.008)-.012,1.478-x),2); u(d,1.515-x,4); } else u(d,1.465-lean-x,4);
    u(d,y+1.35,5); float tr=bx2(vec2(x-.46,y-1.0),vec2(.090,.05)); u(d,max(.985-y,-tr),6); u(d,1.028-y,7); u(d,(1.985-x-y)*.707,8);
    float sc=cos(p.z*12.888),h=.016*sc; u(d,max(bx2(vec2(x-1.20,y+.925-h*smoothstep(.98,1.12,x)),vec2(.205,.012))-.022,bz)*.9,9); u(d,max(bx2(vec2(x-1.375+(y+.62)*.10-h*.55,y+.655),vec2(.010,.280))-.020,bz)*.9,9); u(d,max(max(1.27-x,y+.99),bz-.02),10);
    float pz=cb-2.03; u(d,bx(vec3(x-1.20,y+.52,pz),vec3(.20,.40,.006))-.006,11); u(d,length(vec2(x-.965,pz))-.0165,12); u(d,length(vec2(x-.74,y-.70))-.0135,12); float bk=mod(p.z,1.1)-.55; u(d,max(length(vec2(x-.74,bk))-.010,.70-y),12); 
    { float id=clamp(floor(p.z/.3667),3.,49.),sz=p.z-(id+.5)*.3667; float sw=(.030*sin(time*2.7+id*.55)+.012*sin(time*4.3+id*2.1))*(.70-y)*2.; vec3 q=vec3(x-.74-sw*sign(p.x),y,sz); u(d,bx(q-vec3(0.,.595,0.),vec3(.0022,.095,.0125))-.001,13); vec2 v=vec2(abs(q.z),q.y-.425); float tri=max(v.x*.88+v.y*.48-.036,-v.y-.040); u(d,length(vec2(tri-.006,q.x))-.0068,14); u(d,bx(q-vec3(0.,.690,0.),vec3(.016,.020,.016))-.004,14); }
    float gz=abs(p.z-19.3)-.34; if(gz<1.5) u(d,max(gz,-(bx2(vec2(p.x,y+.36),vec2(.60,.97))-.05)),1); u(d,39.-p.z,1); return d; }`+RM+`
  vec3 outC(){ return mode<.5?vec3(1.,.50,.15):vec3(.55,.74,1.); } vec3 LCc(){ return mode<.5?vec3(1.,.74,.44):vec3(.86,.95,1.); }
  float strip(vec3 p,vec3 r,float ro){ if(r.y<.02) return 0.; float t=(1.02-p.y)/r.y,xh=abs(p.x+r.x*t),z=(p.z+r.z*t)/1.65,lz=abs(fract(z)-.5),w=.008+ro*t; float id=floor(z); float fl=h21(vec2(id,3.))<.14?.35+.65*step(.35,h21(vec2(floor(time*12.),id))):1.; return smoothstep(.085+w,.085-w,abs(xh-.46))*smoothstep(.485+w*.3,.485-w*.3,lz)*fl/(1.+ro*t*9.); }
  vec3 outside(vec3 p,vec3 rd){ vec3 c=outC()*.006*(1.3-rd.y); for(int i=0;i<3;i++){ float X=2.6+4.*float(i*i),t=X/max(abs(rd.x),.05); vec3 q=p+rd*t; float cs=2.9+2.3*float(i),z=(q.z-k3)/cs,id=floor(z),r=h21(vec2(id,float(i)+sign(rd.x)*3.)); vec2 v=vec2((fract(z)-.5)*cs/(3.2-.7*float(i)),q.y-(.1+1.4*(r-.4)*float(i+1)*.6)); float R=.018+.026*float(i); c+=mix(outC(),vec3(1.,.86,.66),r*.6)*step(.32,r)*(smoothstep(R*1.6,R*.3,length(v))*2.6+.010/(dot(v,v)*7.+.05))*exp(-t*.025); } return c; }
  // 海报：旧照片一样的明暗，加几行小字的痕迹
  vec3 post(vec2 u,float id){ float k=h21(vec2(id,5.)); vec3 a=mix(vec3(.62,.60,.54),vec3(.20,.27,.34),step(.5,k)); float im=fbm(u*vec2(3.2,2.)+id*3.7),hz=.30+.3*h21(vec2(id,9.)); vec3 ph=mix(vec3(.10,.12,.14),vec3(.62,.58,.50),smoothstep(hz-.12,hz+.35,u.y+.35*(im-.5)))*(.6+.8*im); vec3 c=k>.32&&u.x<.60?ph:a; float ln=step(.62,fract(u.y*9.))*step(.67,u.x)*step(u.x,.72+.20*h21(vec2(floor(u.y*9.),id)))*step(.22,u.y)*step(u.y,.72); return mix(c,k>.5?vec3(.62):vec3(.14),ln*.7); }
  vec3 shade(vec3 p,vec3 n,vec3 rd,int id,bool full){ float x=abs(p.x); vec3 LC=LCc()*k1; float cb=abs(mod(p.z+1.1,6.6)-3.3),zd=mod(p.z-2.2,6.6)-3.3; vec3 r=reflect(rd,n);
    if(id==4){ vec3 c=outside(p,rd); if(k2>.01){ vec2 g=p.zy; float uu=g.x-g.y*.6,sk=vn(vec2(uu*120.,g.y*2.4+time*2.6))*vn(vec2(uu*37.+4.,g.y*1.2+time*1.2)),b=vn(g*120.+3.)*vn(g*52.); c=c*(1.+.9*k2*(vn(g*46.)-.45))+outC()*k2*(smoothstep(.44,.72,sk)*.05+smoothstep(.56,.74,b)*.055); } float ed=vn(p.zy*3.); return c+LC*.006*ed; }
    if(id==7){ float z=p.z/1.65,lz=abs(fract(z)-.5),i0=floor(z),fl=h21(vec2(i0,3.))<.14?.35+.65*step(.35,h21(vec2(floor(time*12.),i0))):1.; return mix(vec3(.03),LC*3.1*fl*(.82+.18*smoothstep(.09,.0,abs(x-.46))),smoothstep(.487,.480,lz)); }
    vec3 alb=vec3(.4); float gl=.0,ro=.3; float dirt=fbm(p.zy*vec2(1.7,2.3)+x*3.); vec3 em=vec3(0.);
    if(id==5){ float sp=h21(floor(p.xz*170.)); alb=vec3(.150,.155,.160)*(.78+.30*step(.72,sp)+.12*sp)*(.72+.45*fbm(p.xz*vec2(2.6,.8)))*(1.-.35*smoothstep(.75,1.25,x)); gl=.55; ro=.05+.10*fbm(p.xz*7.); if(abs(zd)<.74&&x>1.16){ alb=x>1.24?vec3(.30,.31,.32)*(.8+.3*step(.5,fract(x*42.))):vec3(.50,.36,.05); } float wr=exp(-x*x*5.); alb*=1.-.16*wr; }
    else if(id==1){ alb=vec3(.50,.50,.475); gl=.16; ro=.12; float sm=min(abs(cb-2.28),cb); alb*=1.-.55*smoothstep(.007,.002,sm); alb*=1.-.5*smoothstep(.006,.002,abs(p.y+.32)); if(p.y<-.32) alb*=.80; if(p.z>18.8&&p.z<19.8) alb=vec3(.10,.105,.11);
      if(x>1.0&&abs(zd)<.62&&p.y>.775&&p.y<.875){ alb=vec3(.02); float q=(zd+.62)/1.24*13.,f=fract(q)-.5; float ds=length(vec2(f*.095,(p.y-.815))); float on=step(floor(q),4.); em=mix(vec3(.10,.85,.40),vec3(1.,.22,.10),step(3.5,floor(q))*on)*(smoothstep(.010,.006,ds)*(on>.5?1.:.18)+smoothstep(.0035,.001,abs(p.y-.815))*.25)*.9; } }
    else if(id==2){ alb=vec3(.018); gl=.12; ro=.2; }
    else if(id==3){ float br=vn(vec2(p.z*260.,p.y*3.)); alb=vec3(.36,.37,.385)*(.86+.22*br); gl=.42; ro=.16; alb=mix(alb,vec3(.02),smoothstep(.016,.011,abs(zd))); }
    else if(id==6){ alb=vec3(.52,.52,.50); gl=.10; ro=.2; if(x<.24){ float sl=abs(fract(p.x/.030)-.5); alb*=mix(.16,.75,smoothstep(.20,.34,sl)); alb*=1.-.7*smoothstep(.488,.496,abs(fract(p.z/1.1)-.5)); } alb*=1.-.5*smoothstep(.494,.498,abs(fract(p.z/3.3)-.5)); }
    else if(id==8){ alb=vec3(.48,.48,.46); gl=.14; ro=.14; float cz=p.z/.94,i0=floor(cz)+100.*step(0.,p.x); vec2 q=vec2(fract(cz),(p.y-.605)/.32); if(p.x<0.) q.x=1.-q.x; vec2 f=vec2((q.x-.06)/.88,q.y); if(abs(zd)>.9&&f.x>0.&&f.x<1.&&f.y>0.&&f.y<1.){ bool in1=f.x>.02&&f.x<.98&&f.y>.05&&f.y<.95; alb=in1?post(f,i0)*.42:vec3(.30,.31,.32); gl=.22; ro=.05; } }
    else if(id==9){ float sc=cos(p.z*12.888); alb=(mode<.5?vec3(.165,.028,.020):vec3(.024,.050,.120))*(.85+.25*dirt); alb*=1.-.55*smoothstep(-.986,-.999,-sc*1.); gl=.42; ro=.075+.06*vn(p.zy*30.); alb=mix(alb,alb*1.5+.02,.35*smoothstep(.5,.8,fbm(p.zx*vec2(5.,9.)))); }
    else if(id==10){ float br=vn(vec2(p.y*240.,p.z*3.)); alb=vec3(.22,.225,.235)*(.85+.25*br); gl=.35; ro=.2; if(p.y<-1.08&&p.y>-1.24) alb*=mix(.22,1.,smoothstep(.2,.3,abs(fract(p.z/.034)-.5))); }
    else if(id==11){ alb=mix(vec3(.30,.33,.34),vec3(.20,.23,.24),smoothstep(-.4,.1,p.y)); gl=.45; ro=.035; }
    else if(id==12){ alb=vec3(.42,.43,.44); gl=.95; ro=.10; }
    else if(id==13){ alb=vec3(.10,.10,.105); gl=.05; } else if(id==14){ alb=mode<.5?vec3(.62,.58,.48):vec3(.66,.67,.66); gl=.35; ro=.08; }
    if(id!=5) alb*=.72+.42*dirt; alb*=1.-.35*smoothstep(-.95,-1.35,p.y)*step(1.3,x);
    vec3 c=vec3(0.); for(int i=0;i<2;i++){ vec3 L=vec3(i==0?.46:-.46,.97,p.z)-p; float d=length(L)+.05; vec3 l=L/d; float nl=max(dot(n,l),0.); if(nl>0.) c+=LC*nl/d*.50*(full?mix(.12,1.,shad(p+n*.010,l,d-.09,7.)):.8); } c+=LC*(.050+.030*n.y);
    for(int i=0;i<4;i++){ float sd=i<2?1.:-1.,zl=mod(k3+float(i)*4.9+(i<2?0.:2.2),19.6)-1.5; vec3 L=vec3(sd*3.0,1.05,zl),v=L-p; float tt=(sd*1.42-p.x)/v.x; vec3 q=p+v*tt; float b2=abs(mod(q.z+1.1,6.6)-3.3); float hole=min(bx2(vec2(b2-1.05,q.y-.17),vec2(.80,.33))-.06,bx2(vec2(abs(3.3-b2)-.36,q.y-.14),vec2(.17,.33))-.05); float m=smoothstep(.03,-.03,hole)*step(0.,tt)*step(tt,1.); if(m<=0.) continue; float d2=dot(v,v); c+=outC()*m*max(dot(n,normalize(v)),0.)*(mode<.5?17.:12.)/(d2+1.)*(full?.10+.90*shad(p+n*.01,normalize(v),1.6,22.):1.); }
    float fr=gl*(.05+.95*pow(1.-max(dot(-rd,n),0.),5.))+gl*.10; vec3 sp=LCc()*k1*3.0*strip(p,r,ro)*fr*(id==12||id==3||id==10?3.2:1.5); if(id==12){ sp+=LCc()*k1*.16*(.5+.5*r.y)+outC()*.020; } return alb*c+sp+em; }
  void main(){ vec3 rd=ray(.84),ro=vec3(.13,.02,0.); float t=mar(ro,rd,.3,40.,220,.82); vec3 p=ro+rd*t; map(p); int id=gid; vec3 n=nrm(p,.0008*t+.0004); float a=occ(p,n); vec3 c=shade(p,n,rd,id,true)*(id==4||id==7?1.:mix(.16,1.,a));
    if(id==4||id==5||id==11){ vec3 n2=n; float jt=h21(uv*res+fract(time*3.7)*91.)-.5; if(id==5){ float w=.010+.016*fbm(p.xz*4.); n2=normalize(n+vec3((vn(p.xz*13.)-.5)*.009+jt*w,0.,(vn(p.xz*13.+7.)-.5)*.009+jt*w*2.)); } vec3 r=reflect(rd,n2),o1=p+n*.012; float t2=mar(o1,r,.02,22.,54,1.); vec3 q=o1+r*t2; map(q); int i2=gid; float f=pow(1.-max(dot(-rd,n),0.),5.); vec3 rc=shade(q,nrm(q,.003),r,i2,false); c+=rc*(id==5?(.050+.50*f)*(.55+.6*fbm(p.xz*vec2(3.,1.))):id==4?(.095+.75*f):(.05+.5*f)); }
    c=mix(c,LCc()*k1*.05+outC()*.004,1.-exp(-t*.016)); fin(c*1.75); }`;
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
  float wr(float x){ return abs(mod(x+1.5,3.)-1.5); }
  float map(vec3 p){ float r=length(p.xy),a=atan(p.y,p.x)/6.28318; float st=22.,aq=(floor(a*st)+.5)/st; float u=p.z/HH-a,uq=p.z/HH-aq; float dz=(u-floor(u+.5))*HH,dq=(uq-floor(uq+.5))*HH; float rb=max(RI-r,r-RO),uz=u*HH;
    float d=max(wr(uq*HH)-.045,rb); d=max(d,-1.); float sf=max(wr(uz-.13)-.07,rb); d=min(d,sf); d=min(d,RO-r); d=min(d,length(vec2(r-RI-.02,wr(uz+.92)))-.032); d=min(d,length(vec2(r-RI-.02,wr(uz+.10)))-.018);
    float ac=(fract(a*st*2.)-.5)/(st*2.)*6.28318*r; d=min(d,max(length(vec2(r-RI-.02,ac))-.010,wr(uz+.50)-.42)); d=min(d,max(RO-.035-r,wr(uz+.92)-.03)); return d*.62; }`+RM+`
  void main(){ vec3 rd=ray(.80); float t=mar(vec3(0.),rd,.35,46.,130,1.); vec3 c=vec3(0.); vec3 A=vec3(1.,.55,.20),B=vec3(.30,.55,1.);
    if(t<46.){ vec3 p=rd*t,n=nrm(p,.0015*t+.0005); float a=occ(p,n),r=length(p.xy); vec3 alb=r>RO-.03?mix(vec3(.34,.36,.35),vec3(.16,.22,.24),step(0.,sin(0.)))*(.6+.6*fbm(vec2(atan(p.y,p.x)*4.,p.z*1.2))):vec3(.42,.40,.37)*(.7+.5*fbm(p.xy*6.)); if(r<RI+.07) alb=vec3(.30,.17,.09);
      vec3 li=B*.020; float k=floor(p.z/HH); for(int i=-2;i<=3;i++){ float id=k+float(i); if(id<0.) continue; float on=smoothstep(0.,1.,k1-id); if(on<=0.) continue; float th=id*2.1+.6; vec3 L=vec3(cos(th)*(RO-.25),sin(th)*(RO-.25),id*HH+th/6.28318*HH-1.55); vec3 v=L-p; float wz=smoothstep(4.0,2.4,abs(v.z)); if(wz<=0.) continue; float d2=dot(v,v)+.12; vec3 l=v/sqrt(d2); li+=A*on*wz*max(dot(n,l)*.85+.15,0.)*2.9/d2*(.25+.75*shad(p+n*.012,l,sqrt(d2)-.1,9.)); }
      if(k2>0.) for(int j=0;j<3;j++){ float ph=k3-float(j)*1.0; if(ph<0.) continue; float th=ph*6.28318; vec3 L=vec3(cos(th)*1.75,sin(th)*1.75,ph*HH-.95); vec3 v=L-p; float d2=dot(v,v)+.10; li+=vec3(.75,.90,1.)*k2*max(dot(n,v/sqrt(d2))*.8+.2,0.)*1.25/d2; }
      c=alb*li*mix(.2,1.,a); c=mix(c,vec3(.003,.006,.014),1.-exp(-t*.040)); }
    for(int i=0;i<12;i++){ float id=float(i),on=smoothstep(0.,1.,k1-id); if(on<=0.) break; float th=id*2.1+.6; vec3 L=vec3(cos(th)*(RO-.12),sin(th)*(RO-.12),id*HH+th/6.28318*HH-1.55); float b=dot(L,rd); if(b<0.||b>t+.3) continue; float d=length(L-rd*b); c+=A*on*(smoothstep(.085,.06,d)*4.+.010/(d*d+.02)*.5); }
    if(k2>0.) for(int j=0;j<18;j++){ float ph=k3-float(j/6)-(float(j%6)/6.-.42)*.014*(1.+k3*.5); if(ph<0.) continue; float th=ph*6.28318; vec3 L=vec3(cos(th)*1.75,sin(th)*1.75,ph*HH-.95); float b=dot(L,rd); if(b<.1||b>t+.2) continue; float d=length(L-rd*b); c+=vec3(.8,.92,1.)*k2*(smoothstep(.10,.05,d)*5.+.010/(d*d+.03))/6.; }
    fin(c*1.6); }`;
  // 一个房间：门慢慢合上，光收成一条缝
  const ROOM = BX + `uniform float k1,k2; const float ZW=6.2;
  float map(vec3 p){ float d=min(min(2.5-abs(p.x),p.y+1.35),1.55-p.y); vec2 dq=vec2(p.x-.15,p.y+.25); float hole=bx2(dq,vec2(.50,1.10)); float w=max(max(ZW-p.z,p.z-ZW-.14),-hole); d=min(d,w); d=min(d,max(bx2(dq,vec2(.58,1.18)),max(abs(p.z-ZW+.02)-.04,-hole)));
    float an=k1*1.35; vec3 h=p-vec3(-.35,-.25,ZW+.04); float ca=cos(an),sa=sin(an); h.xz=vec2(h.x*ca+h.z*sa,-h.x*sa+h.z*ca); d=min(d,bx(h-vec3(.495,0.,0.),vec3(.488,1.09,.024))); d=min(d,length(h-vec3(.90,-.02,-.06))-.035);
    vec3 c=p-vec3(-.55,-1.35,3.9); float q=.45; c.xz=mat2(cos(q),-sin(q),sin(q),cos(q))*c.xz; d=min(d,bx(c-vec3(0.,.46,0.),vec3(.22,.018,.21))); vec3 l=vec3(abs(c.x)-.20,c.y-.22,abs(c.z)-.19); d=min(d,bx(l,vec3(.016,.23,.016))); d=min(d,bx(vec3(abs(c.x)-.20,c.y-.70,c.z+.19),vec3(.016,.25,.016))); d=min(d,bx(c-vec3(0.,.86,-.19),vec3(.20,.055,.012))); d=min(d,bx(c-vec3(0.,.68,-.19),vec3(.20,.03,.012)));
    vec3 b=p-vec3(1.75,-1.35,4.6); d=min(d,bx(b-vec3(0.,.36,0.),vec3(.62,.03,1.2))); d=min(d,bx(b-vec3(0.,.18,1.1),vec3(.6,.18,.04))); d=min(d,bx(b-vec3(0.,.18,-1.1),vec3(.6,.18,.04))); d=min(d,bx(b-vec3(0.,.48,0.),vec3(.58,.09,1.14))-.04); d=min(d,bx(p-vec3(-1.75,.30,ZW-.03),vec3(.36,.26,.02))); return d; }`+RM+`
  void main(){ vec3 rd=ray(.92); vec3 A=vec3(1.,.55,.20),L=vec3(.35,.55,ZW+3.4); float t=mar(vec3(0.),rd,.3,16.,100,1.); vec3 p=rd*t,c; 
    if(p.z>ZW+.2){ c=A*mix(1.2,2.6,smoothstep(1.4,-.4,p.y))*(.6+.4*exp(-abs(p.x-.35))); } else { vec3 n=nrm(p,.0012*t+.0005); float a=occ(p,n); vec3 alb=vec3(.36,.38,.40); if(p.y<-1.33){ float pl=floor(p.x/.16),e=smoothstep(.47,.5,abs(fract(p.x/.16)-.5)); alb=vec3(.34,.20,.11)*(.6+.5*h21(vec2(pl,floor(p.z/1.6+pl*.37)))+.4*fbm(vec2(p.x*14.,p.z*1.3)))*(1.-.6*e); } else if(p.x>1.05&&p.y<-.65&&p.z>3.3) alb=vec3(.42,.42,.46); else if(length(p.xz-vec2(-.55,3.9))<.45&&p.y<-.4) alb=vec3(.20,.12,.07); else if(abs(p.x+1.75)<.36&&abs(p.y-.30)<.26&&p.z>ZW-.1) alb=abs(p.x+1.75)<.31&&abs(p.y-.30)<.21?vec3(.30,.26,.20)*(.5+fbm(p.xy*5.)):vec3(.05);
      vec3 v=L-p; float d2=dot(v,v); vec3 l=v/sqrt(d2); float s=shad(p+n*.012,l,sqrt(d2)-.2,26.); vec2 dh=(p+v*((ZW-p.z)/v.z)).xy-vec2(.15,-.25); s*=smoothstep(-.012,-.034,bx2(dh,vec2(.50,1.10))); vec3 li=A*max(dot(n,l),0.)*s*62./(d2+4.); float bnc=.05+k1; li+=A*bnc*.16*(max(-n.z,0.)*.0+.4+.6*max(dot(n,normalize(vec3(.15,-1.2,4.2)-p)),0.))/(1.+.12*dot(p-vec3(.15,-1.2,4.4),p-vec3(.15,-1.2,4.4)))*2.; li+=vec3(.10,.17,.32)*.16*(.6+.4*n.y); c=alb*li*mix(.2,1.,a); }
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
