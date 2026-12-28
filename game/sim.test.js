const test=require('node:test'),A=require('node:assert/strict'),S=require('./sim.js');
const run=(G,n,f=()=>[{}, {}],each)=>{for(let i=0;i<n;i++){S.step(G,f(i,G));each&&each(G,i)}return G};
const fresh=(a,b)=>S.create(a,b,0);
for(const who of['ronin','brute'])test(`${who} can reach both side platforms with a double jump`,()=>{const G=fresh(who,'ronin');G.fs[0].x=700;let top=999;run(G,90,i=>[{jump:i<18||i>=20&&i<60},{}],G=>top=Math.min(top,G.fs[0].y));A.ok(top<405,`peak ${top}`)});
const near=(a='ronin',b='brute',gap=110)=>{const G=fresh(a,b);G.fs[0].x=700;G.fs[1].x=700+gap;return G};
const hits=G=>G.ev.filter(e=>e.k==='hit');
test('a jab hits once and staggers without launching',()=>{const G=near();let n=0;run(G,16,i=>[{punch:i<2},{}],G=>n+=hits(G).length);A.equal(n,1);A.equal(G.fs[1].dmg,4);A.equal(G.fs[1].st,'stag');A.ok(G.fs[1].gr)});
const string=(keys,who='ronin',foe='brute')=>{const G=near(who,foe),got=[];run(G,150,i=>{const k=keys[Math.floor(i/14)];return[k&&i%14<3?{[k]:true}:{},{}]},G=>hits(G).forEach(e=>got.push(e.mv+e.n)));return got.join(' ')};
test('punch and kick strings combo',()=>{A.equal(string(['punch','punch','punch']),'jab1 cross2 hook3');A.equal(string(['punch','punch','kick']),'jab1 cross2 round3');A.equal(string(['kick','kick']),'kick1 round2')});
test('strings also combo for the brute',()=>A.match(string(['punch','punch','kick'],'brute','ronin'),/jab1 cross2 round3/));
test('launcher leads to a juggle',()=>{for(const[a,b]of[['ronin','brute'],['brute','ronin']]){const G=near(a,b);let best=0;run(G,150,(i,G)=>{const f=G.fs[1],m=G.fs[0];if(i<2)return[{d:true,punch:true},{}];return[{r:f.x-m.x>110,punch:!f.gr&&f.st==='hurt'&&f.vy>1&&f.y>520&&i%3===0},{}]},G=>hits(G).forEach(e=>best=Math.max(best,e.n)));A.ok(best>=3,`${a} juggle reached ${best}`)}});
const guard=(atk,q,foe='brute')=>{const G=near('ronin',foe);run(G,34,i=>[i>3&&i<6?atk:{},q]);return G.fs[1].dmg};
test('standing block stops highs and mids but not lows; crouch block the reverse',()=>{const st={block:true},cr={block:true,d:true};A.equal(guard({punch:true},st),0);A.equal(guard({kick:true},st),0);A.ok(guard({d:true,kick:true},st)>0);A.equal(guard({d:true,kick:true},cr),0);A.ok(guard({kick:true},cr)>0)});
test('crouching goes under a jab',()=>A.equal(guard({punch:true},{d:true}),0));
test('sweep knocks down, and downed fighters cannot be hit',()=>{const G=near();let down=false;run(G,60,i=>[i<2?{d:true,kick:true}:{},{}],G=>{if(G.fs[1].st==='down'){down=true;G.fs[0].x=G.fs[1].x-90}});A.ok(down);A.equal(G.fs[1].dmg,7)});
const heavy=(who,foe,dmg,x=800)=>{const G=fresh(who,foe);G.fs[0].x=x-120;G.fs[1].x=x;G.fs[1].dmg=dmg;run(G,300,i=>[{weapon:i<2},{}]);return G.fs[1].lives};
test('fresh fighters survive a weapon hit, badly hurt ones do not',()=>{for(const[a,b]of[['ronin','brute'],['brute','ronin']]){A.equal(heavy(a,b,0),3,`${a} at 0`);A.equal(heavy(a,b,190),2,`${a} at 190`)}});
test('full charge hits harder and breaks a block',()=>{const go=(n,q={})=>{const G=near();run(G,90,i=>[{weapon:i<n},q]);return G.fs[1].dmg};A.ok(go(60)>go(2));A.equal(go(2,{block:true}),2);A.ok(go(75,{block:true})>10)});
test('dodge passes through an attack',()=>{const G=near();run(G,30,i=>[{punch:i<2},{block:i>=2&&i<4,l:i>=2&&i<4}]);A.equal(G.fs[1].dmg,0)});
test('falling off costs a life, resets damage, then respawns protected',()=>{const G=fresh();Object.assign(G.fs[0],{x:60,y:900,gr:null,dmg:80,jumps:0});let spawned=false;run(G,170,undefined,G=>{if(G.ev.some(e=>e.k==='spawn')){spawned=true;A.ok(G.fs[0].inv>100)}});A.ok(spawned);A.equal(G.fs[0].lives,2);A.equal(G.fs[0].dmg,0)});
test('losing the last life ends the match',()=>{const G=fresh();Object.assign(G.fs[1],{lives:1,x:60,y:1200,gr:null,vy:10});run(G,20);A.ok(G.over);A.equal(G.win,0)});
test('main stage is solid from the side and below',()=>{const G=fresh();Object.assign(G.fs[0],{x:240,y:780,gr:null,vy:0});run(G,12,()=>[{r:true},{}]);A.ok(G.fs[0].x<=300);const H=fresh();Object.assign(H.fs[0],{x:800,y:1100,gr:null,vy:-25});run(H,15);A.ok(H.fs[0].y>=S.MAIN.y+130)});
test('bot gets back when knocked off either side',()=>{for(const who of['ronin','brute'])for(const x of[130,1470]){const G=fresh(who,'ronin'),m={};Object.assign(G.fs[0],{x,y:640,gr:null,vx:0,vy:3});G.fs[1].inv=9999;run(G,170,(i,G)=>[S.bot(G,0,m,'hard'),{}]);A.equal(G.fs[0].lives,3,`${who} from ${x}`)}});
test('same inputs give the same fight',()=>{const go=()=>{const G=fresh(),a={},b={};run(G,900,(i,G)=>[S.bot(G,0,a),S.bot(G,1,b)]);return JSON.stringify(G)};A.equal(go(),go())});
test('computer matches finish, and harder levels win more',()=>{let hard=0,len=[],w=[0,0],done=0;for(let k=0;k<30;k++){const flip=k%2,G=fresh(),a={s:k*91+5},b={s:k*37+9};let n=0;while(!G.over&&n++<60*360)S.step(G,[S.bot(G,0,a,flip?'hard':'easy'),S.bot(G,1,b,flip?'easy':'hard')]);if(G.over){done++;if(G.win===(flip?0:1))hard++}len.push(n/60)}
 for(let k=0;k<40;k++){const G=fresh(),a={s:k*91+5},b={s:k*37+9};let n=0;while(!G.over&&n++<60*360)S.step(G,[S.bot(G,0,a),S.bot(G,1,b)]);if(G.over)w[G.win]++;len.push(n/60)}
 len.sort((a,b)=>a-b);console.log(`hard beats easy ${hard}/30 | mirror level: ronin ${w[0]} brute ${w[1]} | match seconds median ${len[len.length>>1]|0}, longest ${len.at(-1)|0}`);A.equal(done,30);A.ok(hard>=22);A.ok(Math.min(...w)>=10,'one fighter dominates')});
