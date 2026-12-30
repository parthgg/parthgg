(()=>{const g=__g,PI=Math.PI,cl=(x,a,b)=>Math.max(a,Math.min(b,x)),L=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const film=window.film={log:[]};const real=g.R.render.bind(g.R);let live=true;g.R.render=(a,b)=>live?real(a,b):a.updateMatrixWorld();let S,sh,ctx,cv,fr,ts,tm;
// place the camera relative to a point + heading: f forward, r right, u up
const rel=(o,psi,f,r,u)=>[o.x+Math.sin(psi)*f+Math.cos(psi)*r,o.y+u,o.z-Math.cos(psi)*f+Math.sin(psi)*r];
const look=(cam,a,b,fov,roll=0)=>{cam.position.set(...a);cam.up.set(0,1,0);cam.fov=fov;cam.updateProjectionMatrix();cam.lookAt(...b);if(roll)cam.rotateZ(roll);cam.updateMatrixWorld()};
const by=id=>g.karts.find(k=>k.id===id);
const load=(tk,pick,cls=2)=>{g.loadTrack(tk);g.save.trk=tk;g.save.pick=pick;g.save.cls=cls;g.setup()};
const race=()=>{g.start(.01);for(let i=0;i<6;i++)g.step1(1/120)};
const put=(id,s,d,v=40)=>{const k=by(id);g.spawn(k,s,d);k.vx=Math.sin(k.psi)*v;k.vz=-Math.cos(k.psi)*v;k.v=v;k.inv=0;k.off=d;return k};
const run=(sec,fn)=>{for(let i=0;i<sec*120;i++){fn&&fn(i/120);g.step1(1/120);if(i%4===3)g.draw(1/30)}};
const clear=(box=1)=>{g.props.length=0;if(box)g.boxes.forEach(b=>b.t=99)};
const kart=(k)=>k.o||k.p;
const grid=()=>{g.start(9);const o=['pip','dicey','nova','joy','hart','bitsy'];o.forEach((id,i)=>g.spawn(by(id),-7-(i>>1)*9,[-4.5,4.5][i%2]*.9+(i>>1)*.0));for(let i=0;i<60;i++){g.G.cd=9;g.step1(1/120)}};
const close=id=>({n:15,set(){load(0,'pip');grid()},step(){g.G.cd=9},cam(c,t){const k=by(id),o=kart(k),e=1-Math.pow(1-t/.5,3),sd=id==='dicey'?-1:1;
  look(c,rel(o,o.psi,L(5.6,4.7,e),sd*L(2.7,2.0,e),L(.8,1.0,e)),rel(o,o.psi,0,sd*-.75,1.42),35,sd*.05)}});
const SH={
 c1:close('pip'),c2:close('dicey'),c3:close('nova'),
 go:{n:45,set(){load(0,'pip');grid();g.G.cd=.12;},step(t){g.karts.forEach((k,i)=>{if(t<.25&&g.G.st==='race'&&!k.lit){k.lit=1;k.boost=.5}})},
   cam(c,t){const f=[0,-1],o=g.F.p[0];this.b??=kart(by('pip'));this.p??={x:0,y:by('pip').p.y,z:by('pip').p.z};const base=this.p;look(c,rel(base,0,L(21,23,t/1.5),0,.7),rel(base,0,0,L(0,0,t),1.5),48,-.04)}},
 drift:{n:60,set(){load(5,'bitsy');clear();race();clear();let b=0,m=0;for(let q=60;q<g.LEN-120;q+=2){let a=0;for(let j=0;j<80;j+=4)a+=g.kap(q+j);if(Math.abs(a)>Math.abs(m)){m=a;b=q}}this.sg=Math.sign(m);film.log.push('corner',(b/g.LEN).toFixed(3),(m/20).toFixed(4),'dir',this.sg);
    put('bitsy',b-22,this.sg*-3,38);put('hart',b-34,3,38);put('dicey',b-41,-2,38);put('pip',b-48,2,38);put('joy',b-56,0,38);put('nova',b-62,-3,38);
    for(let i=0;i<70;i++){this.step(0,1);g.step1(1/120);if(i%4===3)g.draw(1/30)}},
   step(t){const P=g.P,k=g.kap(P.dist+14);g.inp.drift=true;g.inp.drag=cl(g.pursue(P,this.sg*3,16),-1,1);if(Math.abs(g.inp.drag)<.25&&!P.drift)g.inp.drag=this.sg*.3*(g.kap(P.dist)>0?1:1);if(P.drift&&!this.dd){this.dd=1;film.log.push('drift',P.drift)}if(this.last!==P.lvl)film.log.push('lvl',P.lvl,t.toFixed(2));this.last=P.lvl;if(P.wreck&&!this.w){this.w=1;film.log.push('WRECK',t.toFixed(2))}},
   cam(c,t){const o=kart(g.P),v=Math.atan2(g.P.vx,-g.P.vz),s=this.sg;look(c,rel(o,v,L(-4.6,-3.2,t/2),-s*L(3.6,5,t/2),1.25),rel(o,v,1.2,s*.5,.8),52,-s*.05)}},
 wreck:{n:60,set(){load(1,'pip');race();const b=g.LEN*.27;put('pip',b,0,46);put('dicey',b+9,1.4,38);put('hart',b+26,-4);put('nova',b+34,4);put('joy',b-20,0);put('bitsy',b-26,3);g.P.pw=1},
   step(t){const P=g.P;g.inp.drag=g.pursue(P,by('dicey').d,14);if(P.pw>=1&&t>.1)g.usePower(P);if(by('dicey').wreck&&!this.hit){this.hit=t||.001;film.log.push('hit@'+t.toFixed(2))}},ts(t){return this.hit?L(.22,.5,ss(this.hit+.7,this.hit+1.3,t)):1},
   cam(c,t){const o=kart(g.P),q=kart(by('dicey'));look(c,rel(o,o.psi,11,L(5.5,4.5,t/2),1.3),rel(o,o.psi,3.5,0,1.5),50,.04)}},
 giant:{n:60,set(){load(2,'joy');clear();race();clear();const b=g.LEN*.27;put('joy',b,0,42);put('pip',b+11,2.2,33);put('bitsy',b+20,-2.6,33);put('nova',b+46,0,38);put('hart',b+52,4,38);put('dicey',b-12,-3);g.P.pw=1},
   step(t){const P=g.P;g.inp.drag=g.pursue(P,by('pip').d,14);g.karts.forEach(k=>{if(k.wreck&&!k.lg){k.lg=1;film.log.push(k.id+'!'+t.toFixed(2))}});if(P.pw>=1&&t>.2){const v=P.pv;g.usePower(P);P.pv=v;P.boost=0}},
   cam(c,t){const o=kart(g.P);look(c,rel(o,o.psi,L(8.6,7.4,t/2),-4.6,1.5),rel(o,o.psi,1.6,.4,1.35),48,-.04)}},
};
[.27,.27,.27,.1,.1,.02,.27,.1].forEach((f,i)=>SH['m'+i]={n:8,set(){load(i,['pip','hart','nova','joy','bitsy','dicey','pip','nova'][i]);race();const b=f*g.LEN,P=g.P;let j=0;put(P.id,b,0);g.karts.forEach(k=>{if(k!==P)put(k.id,b+9+j*6,(j++%2*7-3))});run(.3,()=>{g.inp.drag=g.pursue(P,0,20)})},step(){g.inp.drag=g.pursue(g.P,0,20)},
   cam(c,t){const o=kart(g.P);look(c,rel(o,o.psi,-8.5+t*3,0,4.6),rel(o,o.psi,14,0,1.4),58)}});
SH.hero={n:90,ts(){return .55},set(){load(5,'pip');clear();race();clear();const b=g.LEN-46;const o=[['pip',0,0],['joy',-4,-4],['dicey',-4.5,4],['nova',-9,-1.8],['bitsy',-9.5,2.6],['hart',-14,0]];o.forEach(([id,s,d])=>{put(id,b+s,d,40);by(id).lane=d})},
   step(){g.inp.drag=g.pursue(g.P,0,20);g.karts.forEach(k=>k.off=k.lane)},cam(c,t){const o=kart(g.P);look(c,rel(o,o.psi,L(8.5,10.5,t/3),L(3.4,1.2,t/3),L(1.5,2.2,t/3)),rel(o,o.psi,-4,0,L(1.6,2.6,t/3)),50)}};
['pip','joy','nova'].forEach((id,q)=>SH['p'+q]={n:60,hud:1,set(){g.save.ctl='touch';document.body.dataset.ctl='touch';load(3,id);race();const b=g.LEN*.27,o=[id,...['pip','joy','nova','dicey','hart','bitsy'].filter(x=>x!==id)];o.forEach((k,i)=>put(k,b+[0,8,14,-7,21,-12][i]+q*14,[0,-3.4,3,3,-1,-3][i],42));g.G.clock=31.4+q*.37;run(.5,()=>this.step());document.getElementById('big').style.display='none'},step(){const P=g.P;let w=0;for(const b of g.bumps||[]){const a=((b.s-P.s)%g.LEN+g.LEN)%g.LEN;if(a<60||a>g.LEN-4)w=b.d+(P.d>b.d?1:-1)*4.6}g.inp.drag=g.pursue(P,Math.max(-8,Math.min(8,w)),16)}});
film.SH=SH;
film.begin=(n,s)=>{live=false;S=s;sh=SH[n];g.audioInit=()=>{};cv=document.createElement('canvas');cv.width=innerWidth;cv.height=innerHeight;ctx=cv.getContext('2d');__cam=null;g.R.setPixelRatio(sh?.hud?1.5:1);__seed(4242);sh.set();fr=0;tm=0;film.log=[];
 window.__cam=sh.cam&&(c=>sh.cam(c,tm));for(let i=0;i<3;i++)g.draw(1/120);return sh.n};
film.frame=want=>{live=want;for(let i=0;i<4;i++){const q=(sh.ts?sh.ts(tm):1);sh.step&&sh.step(tm);g.step1(q/120);g.G.shake=0;tm+=1/120;if((i+1)%(4/S)===0){g.draw(q/30/S);if(want){const j=(i+1)/(4/S);ctx.globalAlpha=1/j;ctx.drawImage(g.R.domElement,0,0,cv.width,cv.height)}}}
 fr++;if(sh.hud){g.hud();return''}return want?cv.toDataURL('image/jpeg',.94):null};
})();
