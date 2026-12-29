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
  uniform float F,R,rowN,P,mouth,bend,lampK,dead,ring,ringOn,ringR,blue,dawn,hit,outK,gain,flood,fire,fireZ,sig,dim,pierce,dream;
  const float GAP=7.,CY=.15,FL=-2.15,LEN=42.; const vec3 SOD=vec3(1.,.56,.17),GRN=vec3(.10,1.,.52);
  float alive(float n){ return mix(1.,step(.25,h21(vec2(n,3.)))*lampK,dead); }
  // 下面的坐标都以镜头为原点（世界坐标减去 cp）
  vec3 lampPos(float z){ return vec3(2.35*R/3.05+bend*z*z-cp.x,1.55*R/3.05-cp.y,z); }
  vec3 signPos(float z){ return vec3(-2.62*R/3.05+bend*z*z-cp.x,.62-cp.y,z); }
  float scatter(vec3 rd,vec3 l,float tm){ float b=dot(l,rd),h=sqrt(max(dot(l,l)-b*b,.0012)); return (atan((tm-b)/h)+atan(b/h))/h; }
  vec3 lights(vec3 pos,vec3 n,vec3 rd,float gloss){
    vec3 c=vec3(0.); float k=floor((P-pos.z)/GAP+.5);
    for(int i=-2;i<=2;i++){ float id=k+float(i),z=P-id*GAP; if(mouth>=0.&&blue<.5&&z<mouth) continue;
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
      for(int i=0;i<15;i++){ float id=k-float(i)+1.,lz=P-id*GAP; if(open&&blue<.5&&lz<mouth) continue; if(lz<-6.) continue; vec3 lp=lampPos(lz); float al=alive(id)*exp(-max(lz,0.)*.012)*(1.-sig);
        col+=lampC*scatter(rd,lp,len)*fogK*al;
        if(lz>.2&&lz<z+.6){ vec2 dl=d*lz-lp.xy; float w=lz*1.2/res.y,tube=smoothstep(.075+w,.05,abs(dl.y))*smoothstep(.34+w,.31,abs(dl.x)); col+=mix(lampC,vec3(1.),.45)*tube*5.*al; }
        if(blue<.5&&mod(id,8.)<.5) col+=GRN*scatter(rd,signPos(lz),len)*fogK*.55; } }
    if(open&&rowN>0.) for(int i=0;i<11;i++){ float a=clamp(rowN-float(i),0.,1.); if(a<=0.) break; float lz=4.5+7.*float(i); vec3 lp=vec3(2.35-cp.x,1.55-cp.y,lz); col+=SOD*a*scatter(rd,lp,len)*.013; vec2 dl=d*lz-lp.xy; float w=lz*1.2/res.y; col+=mix(SOD,vec3(1.),.45)*a*5.*smoothstep(.075+w,.05,abs(dl.y))*smoothstep(.34+w,.31,abs(dl.x)); }
    col*=(1.+hit*.25)*dim; if(pierce>0.) col+=vec3(1.,.93,.85)*(.006+pierce*pierce*.11)/(length(q-vec2(bend*900.*F,0.))+.02)*pierce;
    vec4 L=texture(layer,uv); o=vec4((col*(1.-L.a*.92)+L.rgb*L.rgb*1.9)*gain,1.); }`;
  const DOWN = HD + `uniform sampler2D src; uniform float th; void main(){ vec2 e=1./vec2(textureSize(src,0)); vec3 c=vec3(0.); for(int i=0;i<4;i++) for(int j=0;j<4;j++) c+=min(texture(src,uv+e*(vec2(i,j)-1.5)).rgb,vec3(12.)); c/=16.; float l=max(c.r,max(c.g,c.b)); o=vec4(c*smoothstep(th,th+.5,l),1.); }`;
  const BLUR = HD + `uniform sampler2D src; uniform vec2 dir; void main(){ vec3 c=vec3(0.); float s=0.; for(int i=-12;i<=12;i++){ float w=exp(-float(i*i)/50.); c+=texture(src,uv+dir*float(i)/vec2(textureSize(src,0))).rgb*w; s+=w; } o=vec4(c/s,1.); }`;
  const POST = HD + `uniform sampler2D src,b1,b2; uniform float fade,fr,zoomB,sat; void main(){
    vec2 q=uv-.5; float ca=.0011*dot(q,q)*4.; ca+=zoomB*.012; vec3 c=vec3(texture(src,uv+q*ca).r,texture(src,uv).g,texture(src,uv-q*ca).b); if(zoomB>.02){ vec3 s=vec3(0.); for(int i=1;i<=8;i++) s+=texture(src,uv-q*float(i)*.012*zoomB).rgb; c=mix(c,s/8.,.55); }
    c+=texture(b1,uv).rgb*.32+texture(b2,uv).rgb*.42; c*=1.18; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.05));
    c*=1.-dot(q,q)*.75; float g=h21(uv*res+fr*vec2(13.7,7.1))-.5; c+=g*.050*(1.-.5*c.g); o=vec4(c*fade,1.); }`;
  const mkp = fs => { const p = gl.createProgram(); for (const [ty, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(ty); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); return { p, u: {} }; };
  const progs = { scene: mkp(SCENE), down: mkp(DOWN), blur: mkp(BLUR), post: mkp(POST) };
  const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const tex = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  const tgt = (w, h) => { const t = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; };
  const A = tgt(PW, PH), B1 = tgt(480, 270), B1b = tgt(480, 270), B2 = tgt(120, 68), B2b = tgt(120, 68), LTX = tex(), DTX = tex(); let dKey = null;
  function run(name, dst, un) {
    const g = progs[name]; gl.useProgram(g.p); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.viewport(0, 0, dst ? dst.w : PW, dst ? dst.h : PH);
    let unit = 0; un = { res: [PW, PH], ...un };
    for (const k in un) { const l = g.u[k] ??= gl.getUniformLocation(g.p, k), v = un[k]; if (!l) continue; if (v instanceof WebGLTexture) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(l, unit++); } else if (Array.isArray(v)) v.length === 9 ? gl.uniformMatrix3fv(l, false, v) : v.length === 3 ? gl.uniform3f(l, ...v) : gl.uniform2f(l, ...v); else gl.uniform1f(l, v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return {
    // 漆在世界里的字：只有内容变了才重新上传
    decal(cv2, key) { if (key === dKey) return; dKey = key; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, DTX); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv2); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT); },
    scene(layer, t, e, w, first) {
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, LTX); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, layer);
      if (first) { gl.bindFramebuffer(gl.FRAMEBUFFER, A.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      run('scene', A, { layer: LTX, decal: DTX, time: t, cam: e.M.flat(), cp: [e.x, e.y], F: e.f, R: e.R, rowN: e.row, P: e.p, mouth: e.mouth, bend: e.bend, lampK: e.lampK, dead: e.dead, ring: e.ring, ringOn: e.ringOn, ringR: e.ringR, blue: e.blue, dawn: e.dawn, hit: e.hit, outK: e.out, gain: w,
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
