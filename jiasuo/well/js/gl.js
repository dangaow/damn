'use strict';
// 水、井壁、链子、灯。后期（光晕、颗粒、暗角）和《退路》同一套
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
  uniform sampler2D layer,decal; uniform vec2 cp; uniform vec3 cA,cB,cC,lampC,ages; uniform float nH,nL,nA,nW; uniform float F,S,top,lampK,light,shade,hit,cau,shake,gain;
  const float X=3.1,Y=2.7,GAP=6.,LEN=48.,TL=.30; const vec2 CH=vec2(-1.02,-1.02);
  float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
  // 水底的光网
  float caustic(vec2 p,float t){ p=mod(p*6.28318,6.28318)-250.; vec2 i=p; float c=1.; for(int n=0;n<4;n++){ float a=t*(1.-3.5/float(n+1)); i=p+vec2(cos(a-i.x)+sin(a+i.y),sin(a-i.y)+cos(a+i.x)); c+=1./length(vec2(p.x/(sin(i.x+a)/.005),p.y/(cos(i.y+a)/.005))); } c/=4.; c=1.17-pow(c,1.4); return pow(abs(c),8.); }
  float lit(float z){ float a=exp(-(top-z)*.0125); return a*light*mix(.40,1.,1.-smoothstep(shade-3.,shade+12.,z)); }
  // 朝某个方向看过去的水：中间亮，四周深，有一道道光柱
  vec3 water(vec2 q){ float r=length(q),a=atan(q.y,q.x); float l=lit(min(top,60.)); float ray=vn(vec2(a*5.+sin(time*.11)*1.5,time*.22))*.55+vn(vec2(a*13.-time*.13,time*.31+7.))*.45; ray=smoothstep(.34,.80,ray);
    vec3 c=mix(cA,cB,exp(-r*2.1)*(.35+.65*l)); c+=cB*ray*exp(-r*1.5)*1.2*l; c+=cC*(exp(-r*6.5)*.40+exp(-r*22.)*.55)*l; return c; }
  float beams(vec2 q){ float r=length(q),a=atan(q.y,q.x); float b=vn(vec2(a*7.+1.7,time*.35))*vn(vec2(a*19.-time*.25,time*.5+3.)); b=smoothstep(.22,.62,b); return b*smoothstep(.02,.16,r)*exp(-r*1.25); }
  float wave(float z,float u){ if(u<0.||u>1.6) return 0.; float f=u*34.; float x=z-f*.55; return exp(-u*3.2)*exp(-x*x*.10)*sin(x*2.2)*.16; }
  vec2 axis(float z){ vec2 o=vec2(wave(z,ages.x)+wave(z,ages.y)*.8,wave(z,ages.x)*.7-wave(z,ages.z)); o+=shake*vec2(sin(z*3.1+time*44.),cos(z*2.7+time*39.))*.035*exp(-z*.06); o+=vec2(sin(z*.23+time*.4),cos(z*.19+time*.33))*.05*smoothstep(1.,9.,z); return CH-cp+o; }
  const float R1=.150,R2=.074,LE=.135,PT=.422;
  float mapC(vec3 p,out float id){ vec2 c=p.xy-axis(p.z); float z=p.z+hit*.05; float k=floor(z/PT); float d=9.; id=k; for(int i=-1;i<=1;i++){ float n=k+float(i); vec3 q=vec3(c,z-(n+.5)*PT); float a=mod(n,2.)<.5?.62:.62+1.5708; q.xy=mat2(cos(a),-sin(a),sin(a),cos(a))*q.xy; vec3 w=vec3(q.x,q.y,max(abs(q.z)-LE,0.)); float e=length(vec2(length(w.xz)-R1,w.y))-R2; if(e<d){ d=e; id=n; } } return d; }
  float mapq(vec3 p){ float i; return mapC(p,i); }
  vec3 lampPos(float z){ return vec3(X-.10-cp.x,1.62-cp.y,z); }
  float scatter(vec3 rd,vec3 l,float tm){ float b=dot(l,rd),h=sqrt(max(dot(l,l)-b*b,.0016)); return (atan((tm-b)/h)+atan(b/h))/h; }
  vec3 lamps(vec3 pos,vec3 n,vec3 rd,float gl){ vec3 c=vec3(0.); float k=floor((pos.z-S)/GAP+.5); for(int i=-1;i<=1;i++){ float z=(k+float(i))*GAP+S; vec3 l=lampPos(z)-pos; float d2=dot(l,l)+.10; vec3 L=l/sqrt(d2),r=reflect(rd,n); c+=lampC*lampK*exp(-d2*.035)*(max(dot(n,L)*.8+.2,0.)/d2*2.0+pow(max(dot(r,L),0.),26.)*gl/(1.+d2*.1)); } return c; }
  vec3 ext(float z){ return exp(-z*vec3(.115,.036,.030)); }
  void main(){
    vec2 q=(uv-vec2(.5,.53))*vec2(res.x/res.y,1.); vec3 rd=normalize(vec3(q,F)); vec2 d=rd.xy/rd.z; vec3 wat=water(q/F);
    // 井壁
    float zx=(sign(d.x)*X-cp.x)/d.x, zy=(sign(d.y)*Y-cp.y)/d.y; float z=min(abs(zx),abs(zy)); bool side=abs(zx)<abs(zy); vec3 col; vec3 pos=vec3(d*z,z);
    if(z<top){ vec3 n=side?vec3(-sign(d.x),0.,0.):vec3(0.,-sign(d.y),0.); float h=z-S,v=side?pos.y+cp.y:pos.x+cp.x; vec2 g=vec2(v,h)/TL,c=floor(g),f=fract(g)-.5; float aa=z/res.y/F*1.6/TL,az=aa*z/ (side?X:Y); vec2 e=smoothstep(vec2(.5-.045)-vec2(aa,az),vec2(.5-.045)+vec2(aa,az),abs(f)); float gr=max(e.x,e.y); gr=mix(gr,.16,clamp(az*1.6,0.,1.)); float idt=h31(vec3(c,side?1.:2.)); float mold=fbm(vec2(v*.9,h*.35)+idt*.02),drip=fbm(vec2(v*3.5,h*.22+4.));
      float band=mod(c.y+4.,20.); float dk=step(band,1.5); vec3 alb=mix(vec3(.80,.90,.88),vec3(.62,.80,.80),step(.80,idt))*(.88+.16*idt); alb=mix(alb,vec3(.055,.16,.26),dk); alb*=.62+.50*smoothstep(.25,.70,mold); alb*=1.-.28*smoothstep(.52,.78,drip); alb*=1.-.55*gr;
      vec3 nn=n; vec2 bv=sign(f)*smoothstep(.36,.47,abs(f))*(1.-clamp(az*2.,0.,1.)); if(side) nn=normalize(n+vec3(0.,bv.x,bv.y)*.35); else nn=normalize(n+vec3(bv.x,0.,bv.y)*.35);
      float L=lit(z); float ca=caustic(vec2(v*.17+time*.012,h*.055),time*.55+3.)+.6*caustic(vec2(v*.31,h*.10+.3),time*.75); vec3 li=(cB*.55+cC*.20)*(.45+.55*max(nn.z,0.)*2.)*L*1.30+cC*ca*.85*cau*L*exp(-z*.012); li+=cB*.10; vec3 lm=lamps(pos,nn,rd,.5*(1.-gr));
      col=alb*(li+lm);
      if(side&&d.x<0.){ float u=v-.35,w=.040+aa*TL*.6,hz=abs(fract(h/.34)-.5)*.34,ra=min(abs(u-.34),abs(u+.34)); float rung=smoothstep(w*.9,w*.45,abs(hz-.0))*step(abs(u),.34),rail=smoothstep(w*1.2,w*.7,ra); float sh=max(smoothstep(.14,.0,abs(ra-.08))*.55,smoothstep(.10,.0,hz)*step(abs(u),.36)*.35); col*=1.-sh*exp(-z*.05); float m=max(rail,rung); float hl=max(rail*smoothstep(.030,.0,abs(ra-.012)),rung*.6); vec3 mc=vec3(.30,.36,.38)*(li*.55+lm)+(cC*.40*L+lampC*lampK*.05)*hl; col=mix(col,mc,m); }
      // 漆在井壁上的字：右壁、下壁
      if(z<LEN-2.&&(side&&d.x>0.||!side&&d.y<0.)){ float u=side?.5+.5*(v+Y)/(2.*Y):.5*(v+X)/(2.*X); vec4 t=textureLod(decal,vec2(u,1.-fract(-h/LEN)),clamp(log2(z*.22),0.,4.))*smoothstep(LEN-2.,LEN-16.,z); { float p=(nH+nL*.5-h)/nL; if(p>-.02&&p<1.02&&(nW>.5)==side) t*=smoothstep(p-.02,p+.22,nA*1.24); } float worn=.80+.20*smoothstep(.2,.6,mold)-.22*gr; vec3 tc=t.rgb/max(t.a,.01); col=mix(col,tc*(li*1.35+lm*1.2+cC*.46+.20)*worn,t.a*.96); }
      // 灯
      if(side&&d.x>0.){ float k=floor(h/GAP+.5),dh=h-k*GAP,r=length(vec2(dh,v-1.62)); col=mix(col,vec3(.02,.05,.07),smoothstep(.34+aa*TL,.30,r)); col+=lampC*(lampK*4.5+1.6)*smoothstep(.27+aa*TL,.20,r); }
      col=col*ext(z)+wat*(1.-ext(z*1.25)); }
    else { vec2 sp=d*top; vec2 wv=vec2(fbm(sp*.9+time*.35),fbm(sp*.9+9.-time*.3))-.47; float w=caustic(sp*.16+wv*.10,time*.9),rp=fbm(sp*1.4+wv*2.+time*.2); float edge=min(X-abs(sp.x+cp.x+wv.x*.9),Y-abs(sp.y+cp.y+wv.y*.9)); z=top; col=(mix(cB*1.2,cC*(.16+.95*rp*rp*2.)+vec3(.9,1.,1.)*w*1.9,smoothstep(-.10,.45,edge))*lit(top)*1.25)*ext(top*.35)+wat*(1.-ext(top)); }
    // 灯在水里的光晕
    { float k0=floor((0.-S)/GAP)+1.; for(int i=0;i<9;i++){ float zz=(k0+float(i))*GAP+S; if(zz>z+2.) break; vec3 l=lampPos(zz); col+=lampC*mix(cC,vec3(1.),.35)*lampK*scatter(rd,l,z*length(vec3(d,1.)))*.030*ext(zz*.8); } }
    // 链子
    { vec2 a0=CH-cp; float A=dot(d,d),B=dot(d,a0),C=dot(a0,a0)-.46*.46,dsc=B*B-A*C; if(dsc>0.){ float s=sqrt(dsc),z0=max((B-s)/A,.62),z1=min((B+s)/A,min(z,46.)); if(z1>z0){ float zz=z0,id=0.,dm=0.; bool ht=false; for(int i=0;i<84;i++){ vec3 p=vec3(d*zz,zz); dm=mapC(p,id); if(dm<.0012*zz){ ht=true; break; } zz+=max(dm*.72,.004); if(zz>z1) break; }
        if(ht){ vec3 p=vec3(d*zz,zz); vec2 e=vec2(.0012*zz+.0008,0.); vec3 n=normalize(vec3(mapq(p+e.xyy)-mapq(p-e.xyy),mapq(p+e.yxy)-mapq(p-e.yxy),mapq(p+e.yyx)-mapq(p-e.yyx))); vec3 o=vec3(p.xy-axis(p.z),p.z+id*3.7); float g=fbm(o.xy*9.+o.z*7.),g2=fbm(vec2(o.x*31.+o.z*23.,o.y*29.+id)); n=normalize(n+(vec3(vn(o.xy*17.+o.z*13.),vn(o.yz*17.+3.),vn(o.zx*17.+9.))-.5)*.20);
          float ru=smoothstep(.56,.74,g); vec3 alb=mix(vec3(.050,.056,.062),vec3(.17,.075,.036),ru*.8)*(.75+.45*g2); float L=lit(zz); vec3 K=normalize(vec3(.10,.45,1.)); float df=max(dot(n,K)*.75+.25,0.); vec3 r=reflect(rd,n); vec3 li=cC*df*1.35*L+cB*(.55+.45*n.z)*.75*(.35+.65*L); vec3 c=alb*li*1.4+alb*lamps(p,n,rd,0.)*2.4; float met=1.-ru*.85; float sp=pow(max(dot(r,K),0.),9.)*.42+pow(max(dot(r,K),0.),48.)*.9; c+=cC*sp*L*met; vec3 en=r.z>0.?water(r.xy/max(r.z,.12)*.8):cA*1.2; c+=en*(.10+.75*pow(1.-max(dot(n,-rd),0.),4.))*met*(.6+.6*g2); c+=lamps(p,n,rd,1.)*.16*(.4+g2); float fr=pow(1.-max(dot(n,-rd),0.),3.); c+=mix(cB,cC,.45)*fr*.12*(.3+.7*L); col=c*ext(zz*.9)+wat*(1.-ext(zz*1.1)); } } } }
    col+=mix(cB,cC,.55)*beams(q/F)*lit(min(top,40.))*(1.-exp(-z*.09))*.20;
    vec4 ly=texture(layer,uv); col=col*(1.-ly.a)+ly.rgb*ly.rgb*1.0+ly.rgb*.25; o=vec4(max(col,0.)*gain,1.); }`;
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
    for (const k in un) { const l = g.u[k] ??= gl.getUniformLocation(g.p, k), v = un[k]; if (!l) continue; if (v instanceof WebGLTexture) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(l, unit++); } else if (Array.isArray(v)) v.length === 480 ? gl.uniform4fv(l, v) : v.length === 9 ? gl.uniformMatrix3fv(l, false, v) : v.length === 3 ? gl.uniform3f(l, ...v) : gl.uniform2f(l, ...v); else gl.uniform1f(l, v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return {
    // 漆在世界里的字：只有内容变了才重新上传
    decal(cv2, key) { if (key === dKey) return; dKey = key; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, DTX); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv2); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT); },
    scene(layer, t, e, w, first) {
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, LTX); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, layer);
      if (first) { gl.bindFramebuffer(gl.FRAMEBUFFER, A.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
      const i = lastAt(D.kicks, t), age = k => i - k >= 0 ? t - D.kicks[i - k] : 9; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      run('scene', A, { layer: LTX, decal: DTX, time: t, cp: [e.x, e.y], cA: e.col[0], cB: e.col[1], cC: e.col[2], lampC: e.lampC, ages: [age(0), age(1), age(2)], F: e.f, S: e.S, top: e.top, lampK: e.lampK, light: e.light, shade: e.shade, nH: decals.now[0], nL: decals.now[1], nA: decals.now[2], nW: decals.now[3], hit: e.hit, cau: e.cau, shake: e.shake, gain: w }); gl.disable(gl.BLEND);
    },
    post(t, fade, zoomB = 0) {
      run('down', B1, { src: A.t, th: .55 }); run('blur', B1b, { src: B1.t, dir: [1, 0] }); run('blur', B1, { src: B1b.t, dir: [0, 1] });
      run('down', B2, { src: B1.t, th: 0 }); run('blur', B2b, { src: B2.t, dir: [1, 0] }); run('blur', B2, { src: B2b.t, dir: [0, 1] });
      run('post', null, { src: A.t, b1: B1.t, b2: B2.t, fade, zoomB, fr: Math.floor(t * 30) % 997 }); return cv;
    },
  };
})();
