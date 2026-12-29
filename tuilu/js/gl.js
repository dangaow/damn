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
  uniform sampler2D layer; uniform float rowN,P,mouth,bend,lampK,dead,ring,ringOn,blue,dawn,night,hit,outK,gain; uniform vec2 jit;
  const float GAP=7., R=3.05, CY=.15, FL=-2.15, F=.86;
  const vec3 SOD=vec3(1.,.56,.17), GRN=vec3(.10,1.,.52), ICE=vec3(.55,.72,1.);
  // 灯：0 = 钠灯（右上），每第 8 盏对面有一块绿色出口牌
  float alive(float n){ float a=1.; if(dead>.5) a*=step(.25,h21(vec2(n,3.)))*lampK; return a; }
  vec3 lampPos(float z){ return vec3(2.35+bend*z*z,1.55,z); }
  vec3 signPos(float z){ return vec3(-2.62+bend*z*z,.62,z); }
  float scatter(vec3 rd,vec3 l,float tm){ float b=dot(l,rd),h=sqrt(max(dot(l,l)-b*b,.0012)); return (atan((tm-b)/h)+atan(b/h))/h; }
  vec3 lampCol(){ return mix(SOD,ICE,blue); }
  vec3 lights(vec3 pos,vec3 n,vec3 rd,float gloss){            // 附近几盏灯照到表面 + 湿面反光
    vec3 c=vec3(0.); float k=floor((P-pos.z)/GAP+.5);
    for(int i=-2;i<=2;i++){ float id=k+float(i),z=P-id*GAP; if(z<.05&&z>-9.) {} if(mouth>=0.&&blue<.5&&z<mouth) continue;
      vec3 l=lampPos(z)-pos; float d2=dot(l,l)+.12; vec3 L=l/sqrt(d2);
      float df=max(dot(n,L),0.)/d2; vec3 r=reflect(rd,n); float sp=pow(max(dot(r,L),0.),38.)*gloss/(1.+d2*.05);
      float win=exp(-d2/70.); c+=lampCol()*alive(id)*win*(df*3.2+sp*1.4);
      if(mod(id,8.)<.5){ l=signPos(z)-pos; d2=dot(l,l)+.12; L=l/sqrt(d2); c+=GRN*exp(-d2/45.)*(max(dot(n,L),0.)/d2*1.7+pow(max(dot(r,L),0.),30.)*gloss*.6)*(1.-blue); } }
    return c; }
  vec3 sky(vec3 rd){
    float y=max(rd.y,0.);
    vec3 a=mix(vec3(.004,.010,.014),vec3(.020,.060,.055),exp(-y*7.));                       // 出洞：墨绿的夜
    vec3 b=mix(vec3(.004,.010,.10),vec3(.03,.10,.62),exp(-y*4.5));                          // 第二段：电蓝
    vec3 c=mix(a,b,blue);
    c+=dawn*(vec3(1.,.42,.10)*exp(-y*24.)*.50*exp(-rd.x*rd.x*14.)+vec3(.85,.30,.20)*exp(-y*11.)*.10*exp(-rd.x*rd.x*3.)+vec3(.02,.15,.13)*exp(-y*3.)*.55);
    float n=fbm(rd.xy*vec2(3.,11.)/(.25+y)+vec2(time*.006,0.)); c*=.72+.55*n;
    vec2 g=rd.xy/rd.z*190.; float s=h21(floor(g)); c+=vec3(.8,.9,1.)*step(.9975,s)*smoothstep(.5,.1,length(fract(g)-.5))*.35*(1.-dawn)*smoothstep(.03,.25,y);
    return c; }
  float far2(vec2 q){ return smoothstep(1.,.0,q.x)*q.y; }
  vec3 ringLight(vec3 pos,float z){                            // 引线：地上以车为圆心的一圈火，ring = 烧到哪
    vec2 q=pos.xz-vec2(0.,13.); float r=length(q*vec2(1.,1.)),RR=11.5; float a=atan(q.x,-q.y)/6.2832; a=a<0.?a+1.:a;
    float w=.035+z*.0022, d=abs(r-RR+.12*sin(a*90.)); float done=smoothstep(ring+.002,ring-.002,a);
    float line=exp(-d*d/(w*w)); float head=exp(-pow(min(abs(a-ring),1.-abs(a-ring))*72.,2.)-d*d*1.6)*step(ring,.998);
    float fl=.65+.7*fbm(vec2(a*160.,time*3.));
    vec3 c=vec3(.10,.09,.08)*line*(1.-done);                    // 没烧到的引线
    c+=vec3(1.,.30,.05)*(line*5.5*fl+exp(-d*1.15)*.20*fl)*done+vec3(1.,.82,.55)*head*7.;
    return c*ringOn; }
  void main(){
    vec2 q=(uv-vec2(.5,.53))*vec2(res.x/res.y,1.)+jit; vec3 rd=normalize(vec3(q,F));
    float z=1e3; vec3 n=vec3(0,1,0); int hitS=0;                // 0 天，1 地，2 隧道壁
    float zf=q.y<-.0005?FL/q.y*F:1e3;
    bool open=mouth>=0.;
    // 隧道壁：弯曲的圆筒，定点迭代
    float zt=140.,za=.5; for(int i=0;i<30;i++){ float zb=za*1.21; vec2 v=q/F*zb-vec2(bend*zb*zb,CY); if(dot(v,v)>R*R){ float lo=za,hi=zb; for(int j=0;j<7;j++){ float m=(lo+hi)*.5; v=q/F*m-vec2(bend*m*m,CY); if(dot(v,v)>R*R) hi=m; else lo=m; } zt=(lo+hi)*.5; break; } za=zb; if(za>140.) break; }
    bool inHole=true; vec3 col=vec3(0.);
    if(open){ if(blue>.5||mouth>400.) inHole=false; else { vec2 pm=q/F*mouth-vec2(bend*mouth*mouth,CY); inHole=length(pm)<R&&zt>mouth-.01&&mouth>.02||mouth<.05; if(q.y<0.&&zf<mouth) inHole=false; } }
    if(inHole){ if(zf<zt){ z=zf; hitS=1; } else { z=zt; hitS=2; } } else if(zf<900.){ z=zf; hitS=1; }
    if(open&&!inHole&&blue<.5&&mouth<400.){                       // 山体剪影 + 洞口石拱
      vec2 pm=q/F*mouth-vec2(bend*mouth*mouth,CY); float rr=length(pm); float hill=9.*exp(-pm.x*pm.x/520.)+1.5*vn(vec2(pm.x*.12,2.))+.5*vn(vec2(pm.x*.6,7.));
      if(pm.y<hill&&(q.y>0.||zf>mouth)){ hitS=3; z=mouth; float arch=smoothstep(.62,.5,abs(rr-R-.35)-.0); float st=.6+.4*step(.08,fract(atan(pm.y,pm.x)*5.5));
        col=vec3(.004,.010,.010)*(1.+vn(pm*1.5))+SOD*arch*st*.09*exp(-mouth*.012)+SOD*.05*exp(-max(rr-R,0.)*.55); } }
    vec3 pos=vec3(q/F*z,z); pos.z=z;
    float wz=P-z, bx=pos.x-bend*z*z;                              // 世界里的位置
    float aa=z/res.y/F*1.2;
    if(hitS==2){ vec2 rel=vec2(bx,pos.y-CY); n=vec3(-rel/R,0.); float ang=atan(rel.y,rel.x);
      float seg=abs(fract(wz/1.75)-.5)*2., seam=smoothstep(.93-min(aa*2.,.4),.99,seg);
      float g=fbm(vec2(wz*.55,ang*3.)),drip=fbm(vec2(wz*2.6,ang*.7+3.));
      vec3 alb=mix(vec3(.30,.33,.30),vec3(.16,.20,.18),g)*(.55+.7*drip)*(1.-.6*seam);
      float cab=0.; for(int i=0;i<4;i++){ float y0=-.45-float(i)*.19+.06*sin(wz*1.795+float(i)); cab=max(cab,smoothstep(.05+aa,.03,abs(pos.y-y0))*step(bx,0.)); }
      alb*=1.-.82*cab; float walk=smoothstep(.04+aa,.0,abs(pos.y+1.25)); alb=mix(alb,vec3(.5),walk*.5);
      col=alb*lights(pos,n,rd,.25+.5*drip)*1.35; }
    if(hitS==1){ n=normalize(vec3((vn(vec2(bx*7.,wz*7.))-.5)*.10,1.,(vn(vec2(bx*7.+9.,wz*7.))-.5)*.10));
      float g=fbm(vec2(bx*2.2,wz*2.2)); vec3 alb=vec3(.13,.14,.13)*(.5+g); float wet=smoothstep(.42,.62,fbm(vec2(bx*.8,wz*.5)));
      float slab=smoothstep(.30,.27,abs(fract(wz/.7)-.5))*smoothstep(1.32,1.28,abs(bx)); slab=mix(slab,.55*smoothstep(1.4,1.2,abs(bx)),clamp(aa*4.,0.,1.));
      bool out_=open&&!inHole;
      if(out_){ // 静水：映着天，铁轨浮在上面
        float rip=(fbm(vec2(pos.x*1.6,wz*3.+time*.5))-.5)*.05/(1.+z*.02); vec3 r=normalize(vec3(rd.x+rip,-rd.y+abs(rip)*.4,rd.z));
        col=sky(r)*(.72+.2*blue)*mix(1.,.35,exp(-z*.06)); col+=alb*slab*mix(vec3(.05,.08,.08),vec3(.10,.2,.7),blue)*.8;
        if(blue<.5&&mouth<400.&&dawn<.01) col+=SOD*.55*exp(-abs(pos.x)*(.9+z*.0))*exp(-max(mouth-z,0.)*.05)/(1.+mouth*.05);
        if(blue>.5) col+=alb*lights(pos,n,rd,1.6)*.9;
        for(int i=0;i<11;i++){ float a=clamp(rowN-float(i),0.,1.); if(a<=0.) break; vec3 lp=vec3(2.35,1.55,4.5+7.*float(i)); float sc=scatter(r,lp-pos*vec3(1,1,1),60.); vec3 l=lp-pos; col+=SOD*a*(sc*.016+.5*alb*1.2/(dot(l,l)+.3)*2.15/sqrt(dot(l,l)+.3)); }
        col+=ringLight(vec3(pos.x,0.,z),z); }
      else { alb=mix(alb,vec3(.26,.25,.22)*(.6+.6*g),slab); col=alb*(lights(pos,n,rd,wet*1.2)*1.5); }
      // 铁轨：细、亮，灯过的时候反光往远处跑
      float rl=min(abs(bx-.74),abs(bx+.74)), rw=.036; float rail=smoothstep(rw+aa,rw-min(aa,.02),rl)*min(1.,.05/aa+.12)*(outK>0.?smoothstep(0.,6.,mix(90.,-6.,outK)-z+6.):1.);
      float zl=mod(P-z,GAP)/GAP; vec3 rc=lampCol()*(.10+1.5*pow(1.-abs(zl-.5)*2.,3.)*exp(-z*.02))+.02;
      if(out_&&blue<.5) rc=mix(vec3(.25,.42,.38)*.35,SOD*.8,exp(-max(mouth-z,0.)*.06)*step(dawn,.01)); rc+=dawn*vec3(1.,.55,.2)*.8*exp(-20./z);
      if(ringOn>0.) rc+=vec3(1.,.3,.06)*.5*ringOn*ring;
      col=mix(col,rc,rail); }
    if(hitS==0) { z=600.; col=sky(rd); }
    if(open&&!inHole&&ringOn>0.&&hitS!=1) col+=vec3(1.,.25,.04)*.05*ring*exp(-abs(q.y)*9.)*ringOn;
    // 雾里的光
    float len=z/rd.z, fogK=open&&!inHole?.012:.026; vec3 fogC=mix(vec3(.010,.034,.030),vec3(.01,.03,.16),blue);
    if(!(open&&!inHole&&blue<.5)) col=mix(fogC*(.6+.5*lampK),col,exp(-z*(blue>.5?.004:.017)));
    if(!open||inHole||blue>.5){ float k=floor(P/GAP); 
      for(int i=0;i<15;i++){ float id=k-float(i)+1.,lz=P-id*GAP; if(open&&blue<.5&&lz<mouth) continue; vec3 lp=lampPos(lz); float al=alive(id)*exp(-max(lz,0.)*.012);
        if(lz<-6.) continue; col+=lampCol()*scatter(rd,lp,len)*fogK*al;
        if(lz>.2&&lz<z+.6){ vec2 dl=q/F*lz-lp.xy; float w=lz*1.2/res.y; float tube=smoothstep(.075+w,.05,abs(dl.y))*smoothstep(.34+w,.31,abs(dl.x)); col+=mix(lampCol(),vec3(1.),.45)*tube*5.*al; }
        if(blue<.5&&mod(id,8.)<.5){ vec3 sp=signPos(lz); col+=GRN*scatter(rd,sp,len)*fogK*.55; } } }
    if(open&&rowN>0.) for(int i=0;i<11;i++){ float a=clamp(rowN-float(i),0.,1.); if(a<=0.) break; float lz=4.5+7.*float(i); vec3 lp=vec3(2.35,1.55,lz); col+=SOD*a*scatter(rd,lp,len)*.013;
      vec2 dl=q/F*lz-lp.xy; float w=lz*1.2/res.y; col+=mix(SOD,vec3(1.),.45)*a*5.*smoothstep(.075+w,.05,abs(dl.y))*smoothstep(.34+w,.31,abs(dl.x)); }
    col*=1.+hit*.22;
    vec4 L=texture(layer,uv); o=vec4((col*(1.-L.a*.92)+L.rgb*L.rgb*1.9)*gain,1.); }`;
  const DOWN = HD + `uniform sampler2D src; uniform float th; void main(){ vec2 e=1./vec2(textureSize(src,0)); vec3 c=vec3(0.); for(int i=0;i<4;i++) for(int j=0;j<4;j++) c+=min(texture(src,uv+e*(vec2(i,j)-1.5)).rgb,vec3(12.)); c/=16.; float l=max(c.r,max(c.g,c.b)); o=vec4(c*smoothstep(th,th+.5,l),1.); }`;
  const BLUR = HD + `uniform sampler2D src; uniform vec2 dir; void main(){ vec3 c=vec3(0.); float s=0.; for(int i=-12;i<=12;i++){ float w=exp(-float(i*i)/50.); c+=texture(src,uv+dir*float(i)/vec2(textureSize(src,0))).rgb*w; s+=w; } o=vec4(c/s,1.); }`;
  const POST = HD + `uniform sampler2D src,b1,b2; uniform float fade,fr,streak; void main(){
    vec2 q=uv-.5; float ca=.0011*dot(q,q)*4.; vec3 c=vec3(texture(src,uv+q*ca).r,texture(src,uv).g,texture(src,uv-q*ca).b);
    c+=texture(b1,uv).rgb*.32+texture(b2,uv).rgb*.42; c*=1.18; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.05));
    c*=1.-dot(q,q)*.75; float g=h21(uv*res+fr*vec2(13.7,7.1))-.5; c+=g*.050*(1.-.5*c.g); o=vec4(c*fade,1.); }`;
  const mkp = fs => { const p = gl.createProgram(); for (const [ty, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(ty); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); return { p, u: {} }; };
  const progs = { scene: mkp(SCENE), down: mkp(DOWN), blur: mkp(BLUR), post: mkp(POST) };
  const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const tex = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  const tgt = (w, h) => { const t = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; };
  const A = tgt(PW, PH), B1 = tgt(480, 270), B1b = tgt(480, 270), B2 = tgt(120, 68), B2b = tgt(120, 68), LT = tex();
  function run(name, dst, un) {
    const g = progs[name]; gl.useProgram(g.p); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.viewport(0, 0, dst ? dst.w : PW, dst ? dst.h : PH);
    let unit = 0; un = { res: [PW, PH], ...un };
    for (const k in un) { const l = g.u[k] ??= gl.getUniformLocation(g.p, k), v = un[k]; if (!l) continue; if (v instanceof WebGLTexture) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(l, unit++); } else if (Array.isArray(v)) gl.uniform2f(l, ...v); else gl.uniform1f(l, v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return {
    scene(layer, t, e, w, first, jit) {
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, LT); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, layer);
      if (first) { gl.bindFramebuffer(gl.FRAMEBUFFER, A.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      run('scene', A, { layer: LT, time: t, rowN: e.row || 0, P: e.p, mouth: e.mouth, bend: e.bend, lampK: e.lamp, dead: e.dead, ring: e.ring, ringOn: e.ringOn, blue: e.blue, dawn: e.dawn, night: e.night, hit: e.hit, outK: e.out || 0, gain: w, jit });
      gl.disable(gl.BLEND);
    },
    post(t, fade) {
      run('down', B1, { src: A.t, th: .55 }); run('blur', B1b, { src: B1.t, dir: [1, 0] }); run('blur', B1, { src: B1b.t, dir: [0, 1] });
      run('down', B2, { src: B1.t, th: 0 }); run('blur', B2b, { src: B2.t, dir: [1, 0] }); run('blur', B2, { src: B2b.t, dir: [0, 1] });
      run('post', null, { src: A.t, b1: B1.t, b2: B2.t, fade, fr: Math.floor(t * 30) % 997 }); return cv;
    },
  };
})();
