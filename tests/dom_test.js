// Runs the app's JavaScript against a minimal fake DOM. Usage: node tests/dom_test.js [path/to/index.html]
const fs=require('fs');
const html=fs.readFileSync(process.argv[2]||require('path').join(__dirname,'..','index.html'),'utf8');
const reg={};
class El{constructor(tag){this.tag=tag;this.children=[];this.attrs={};this._id='';this.value='';this.checked=false;this.hidden=false;this.type='';this.style={};this.listeners={};this.className='';this._text='';this.step='';this.onclick=null;this.parent=null;}
 set id(v){this._id=v;reg[v]=this}get id(){return this._id}
 appendChild(c){c.parent=this;this.children.push(c);if(this.tag=='select'&&this.children.length==1)this.value=c._text;return c}
 get firstChild(){return this.children[0]}
 addEventListener(t,f){(this.listeners[t]=this.listeners[t]||[]).push(f)}
 setAttribute(k,v){this.attrs[k]=v}getAttribute(k){return this.attrs[k]}
 set textContent(v){this._text=v;if(this.tag!='script')this.children=[]}get textContent(){return this._text}
 set innerHTML(h){this.children=[];if(h.includes('<span>'))this.appendChild(new El('span'));const re=/<input([^>]*)>/g;let m;while((m=re.exec(h))){const e=new El('input');const a=m[1];e.type=(/type="(\w+)"/.exec(a)||[])[1]||'';const id=/ id="(\w+)"/.exec(a);if(id)e.id=id[1];const df=/data-f="(\w+)"/.exec(a);if(df)e.attrs['data-f']=df[1];e.checked=/ checked/.test(a);this.appendChild(e)}}
 get innerHTML(){return ''}
 select(){}remove(){}
 walk(f){f(this);this.children.forEach(c=>c.walk(f))}}
const allids=[...html.matchAll(/ id="(\w+)"/g)].map(m=>m[1]);
allids.forEach(i=>{const e=new El(i=='hlp'||i=='run'||i=='tt'?'script':'div');e.id=i});
for(const b of ['hlp','run','tt']){reg[b]._text=new RegExp('<script type="text/plain" id="'+b+'">\\n?([\\s\\S]*?)</script>').exec(html)[1]}
global.document={getElementById:i=>reg[i],createElement:t=>new El(t),createTextNode:s=>{const e=new El('#text');e._text=s;return e},querySelectorAll:sel=>{const out=[];reg['fcat'].walk(e=>{if(e.tag=='input'&&e.checked)out.push(e)});return out},body:new El('body'),execCommand(){}};
const store={};global.localStorage={getItem:k=>store[k]||null,setItem:(k,v)=>{store[k]=v}};
global.navigator={clipboard:{writeText:()=>Promise.resolve()}};
const js=/<script>\n([\s\S]*?)<\/script>/.exec(html.slice(html.lastIndexOf('<script>\n')))[1];
(0,eval)(js+`
global.T={buildFcat,ticked,prompt,v,fvis,P:()=>P,ITEMS,PRE,FSTYLES};`);
const T=global.T;
let fails=0;const ck=(l,c)=>{if(!c){fails++;console.log('FAIL',l)}};
function setPreset(p){$('preset').value=p;$('preset').listeners.input.forEach(f=>f())}
// 1 every preset: every listed id exists in ITEMS, and ticked() matches defaults
for(const p of Object.keys(T.PRE)){setPreset(p);const want=T.PRE[p].filter(x=>x[1]).map(x=>x[0]).sort().join();ck('defaults '+p,T.ticked().sort().join()==want);T.PRE[p].forEach(x=>ck('ITEMS has '+x[0],T.ITEMS[x[0]]))}
// 2 preset list in the dropdown includes the new rooms
const opts=[];$('preset').children.forEach(o=>opts.push(o.textContent));
['Bedroom','Cafe','Retail shop'].forEach(r=>ck('option '+r,opts.includes(r)));ck('all presets have a list',opts.every(o=>T.PRE[o]));
// 3 Bedroom prompt
setPreset('Bedroom');let pr=T.prompt();
ck('bedroom space',pr.includes('- Space: Bedroom'));ck('lists bed',/Furniture pieces to build[^\n]*Bed; Nightstand\(s\) x2; Dresser/.test(pr));ck('no desk in bedroom',!/Furniture pieces to build[^\n]*Desk/.test(pr));ck('rule 29',pr.includes('29. FURNITURE LIST'));
ck('header has bed()',pr.includes('def bed(')&&pr.includes('def display_unit('));
// 4 style dropdown
$('fst').value='Mid-century';ck('style midcentury',T.prompt().includes("'midcentury' for every furniture call"));
$('fst').value='Match the photo';ck('style auto',T.prompt().includes('choose the style that suits'));
// 5 show all keeps ticks, adds the rest
const before=T.ticked().sort().join();$('fall').checked=true;$('fall').listeners.input.forEach(f=>f());
let n=0;$('fcat').walk(e=>{if(e.attrs['data-f'])n++});ck('show all lists every item',n==Object.keys(T.ITEMS).length);ck('show all keeps ticks',T.ticked().sort().join()==before);
$('fall').checked=false;$('fall').listeners.input.forEach(f=>f());
// 6 clear floor hides the picker and the prompt lines
$('furn').value='None, clear floor';$('furn').listeners.input.forEach(f=>f());ck('fbox hidden',$('fbox').hidden===true);pr=T.prompt();ck('no pieces line',!pr.includes('Furniture pieces to build'));ck('no rule 29',!pr.includes('29. FURNITURE LIST'));
$('furn').value='Match to the photo';$('furn').listeners.input.forEach(f=>f());ck('fbox shown',$('fbox').hidden===false);
// 7 save / load round trip with a non-default tick
setPreset('Cafe');const box=[];$('fcat').walk(e=>{if(e.tag=='input')box.push(e)});box.find(e=>e.attrs['data-f']=='display_unit').checked=true;const want=T.ticked().sort().join();
$('name').value='T1';$('save').onclick();ck('saved fcat',store.backdrop_projects.includes('display_unit'));
setPreset('Living room');ck('switched',T.ticked().includes('sofa'));
// click Load (first saved row)
const sl=$('sl');let load;sl.children.forEach(r=>r.children.forEach(b=>{if(b.textContent=='Load')load=b}));load.onclick();
ck('restored preset',T.v('preset')=='Cafe');ck('restored ticks',T.ticked().sort().join()==want);

$('fst').value='Match the preset';
function PP(p){if(p)setPreset(p);return T.prompt()}
function opt(id){const o=[];$(id).children.forEach(x=>o.push(x.textContent));return o}
ck('wall finish options',opt('wallf')[0]=='Match the preset'&&opt('wallf').includes('Exposed brick')&&opt('wallf').includes('Striped wallpaper'));
ck('palette options',opt('pal').includes('Deep green')&&opt('floorf').includes('Checker tile'));
ck('style options',opt('fst')[0]=='Match the preset'&&opt('fst').includes('Match the photo'));
const seen=new Set();
for(const p of Object.keys(T.PRE)){const q=PP(p);const m=/MATS\['wall'\] = wall_mat\('(\w+)', (\([^)]*\)), (\([^)]*\))\)/.exec(q),f=/MATS\['floor'\] = floor_mat\('(\w+)', (\([^)]*\))/.exec(q);
  ck('wall_mat in '+p,!!m&&!!f);if(m&&f)seen.add(m[1]+m[2]+f[1]+f[2])}
ck('looks vary across presets (>=9 distinct)',seen.size>=9);
let q=PP('Loft studio');ck('loft brick',q.includes("wall_mat('brick', (0.55, 0.30, 0.22)"));ck('loft concrete floor',q.includes("floor_mat('concrete'"));ck('loft industrial style',q.includes("'industrial' for every furniture call"));
q=PP('Library');ck('library trellis green',q.includes("wall_mat('trellis', (0.12, 0.24, 0.18)"));ck('library midcentury',q.includes("'midcentury' for every furniture call"));
q=PP('Kitchen');ck('kitchen checker has accent',/floor_mat\('checker', \(0.72, 0.70, 0.65\), \(0.12, 0.12, 0.12\)\)/.test(q));
setPreset('Library');$('wallf').value='Exposed brick';$('pal').value='Navy';$('floorf').value='Carpet';q=T.prompt();
ck('override wall',q.includes("wall_mat('brick', (0.10, 0.14, 0.26)"));ck('override floor',q.includes("floor_mat('carpet'"));
$('wallf').value='Match the preset';$('pal').value='Match the preset';$('floorf').value='Match the preset';
q=PP('Library');ck('no panel seams text for wallpaper',!q.includes('between panel seams')&&q.includes('with no panel seams')&&q.includes('one continuous slab'));
$('wallf').value='Panelled plaster (original look)';q=T.prompt();ck('panelled keeps seams',q.includes('3 to 5 mm dark reveals between panel seams')&&q.includes('keep panel seams 3 to 5 mm'));$('wallf').value='Match the preset';
q=PP('Boardroom');ck('rule 30',q.includes('30. WALL AND FLOOR FINISH'));ck('rule 31',q.includes('31. DOORS AND VENTS'));ck('rule 32',q.includes('32. PICTURES'));
$('tabs').children[4].onclick();q=T.prompt();ck('stage 4 doc has new helpers',q.includes('chairs_around(name, loc=(x,y,0), w, d, n=6')&&q.includes('vent(name, loc=(x,y,z)')&&q.includes('bookcase_run(name, loc=(x,y,0)')&&q.includes("kind='auto'|'abstract'"));
$('tabs').children[1].onclick();q=T.prompt();ck('stage 1 asks for wall_mat and floor_mat',q.includes('wall via wall_mat() and floor via floor_mat()'));
$('tabs').children[0].onclick();
q=PP('Boardroom');ck('boardroom chairs x8 meeting around table',/Chair\(s\) x8 \(kind='meeting'; seat them around the table with chairs_around\(name, loc, w, d, n=8/.test(q));
ck('boardroom table is a meeting table',/h=0\.75, w=2\.6, d=1\.0, one table only/.test(q));ck('boardroom art x3',q.includes('Wall art x3'));
$('chairmode').value='In a row facing the room';q=T.prompt();ck('row mode',q.includes('in one straight row about 0.7 m apart')&&!q.includes('seat them around the table with chairs_around'));
$('chairmode').value='Scattered accent chairs';q=T.prompt();ck('scatter mode',q.includes('as separate accent chairs'));$('chairmode').value='Around the table';
$('chairkind').value='Task chair (swivel)';q=T.prompt();ck('task kind',q.includes("(kind='task';"));$('chairkind').value='Match the style';q=T.prompt();ck('style kind',q.includes('kind left out'));$('chairkind').value='Match the preset';
q=PP('Modern office');ck('office task chair',q.includes("Chair(s) (kind='task'"));
q=PP('Kitchen');ck('kitchen dining chairs x4',q.includes("Chair(s) x4 (kind='dining'"));
q=PP('Library');ck('library bookcase run x5',q.includes('Bookcase x5 (build ONE continuous run along a single wall with bookcase_run(name, loc, n=5)'));ck('library armchairs x2',q.includes('Armchair x2'));
q=PP('Retail shop');ck('retail display x3',q.includes('Display unit x3'));q=PP('Cafe');ck('cafe stools x4 tables x3',q.includes('Stool(s) x4')&&q.includes('Table (coffee, dining or meeting) x3'));
setPreset('Library');const qin=[];$('fcat').walk(e=>{if(e.attrs['data-q']=='bookcase')qin.push(e)});qin[0].value='3';qin[0].listeners.input.forEach(f=>f());ck('qty edit',T.prompt().includes('Bookcase x3')&&T.prompt().includes('n=3)'));
setPreset('Library');ck('chair controls hidden without chairs',$('fchair').style.display=='none');setPreset('Boardroom');ck('chair controls shown with chairs',$('fchair').style.display=='');
ck('no photo rule when none',!T.prompt().includes('uploaded photos'));ck('photoCode empty without photos',photoCode()==='');
ck('add photo',addPhoto('a.jpg','QUJD','data:image/jpeg;base64,QUJD')&&addPhoto('b.jpg','REVG','data:image/jpeg;base64,REVG'));
ck('names numbered and hashed',/^photo1_[0-9a-f]+$/.test(PHOTOS[0].name)&&/^photo2_[0-9a-f]+$/.test(PHOTOS[1].name)&&PHOTOS[0].name.split('_')[1]!=PHOTOS[1].name.split('_')[1]);
q=T.prompt();ck('photo rule lists names in order',q.includes("art(..., image='NAME'): '"+PHOTOS[0].name+"', '"+PHOTOS[1].name+"'")&&q.includes('never load or create images yourself'));
ck('photo script decodes and packs',photoCode().includes("'"+PHOTOS[0].name+"': 'QUJD'")&&photoCode().includes('base64.b64decode')&&photoCode().includes('_im.pack()')&&photoCode().includes('use_fake_user = True'));
let pyok=true;try{new Function('return 1')}catch(e){pyok=false}
ck('thumbnails drawn',$('plist').children.length==2&&$('phst').textContent=='2 photos');
removePhoto(0);ck('remove renumbers',PHOTOS.length==1&&PHOTOS[0].name.startsWith('photo1_')&&PHOTOS[0].label=='b.jpg');
for(let k=0;k<8;k++)addPhoto('x'+k+'.jpg','Z'+k,'u');ck('max 6 photos',PHOTOS.length==6&&addPhoto('y','Y','u')===false);
ck('assembler inserts the photo script',$('asm').onclick.toString().includes('photoCode()'));
while(PHOTOS.length)removePhoto(0);ck('cleared',!T.prompt().includes('uploaded photos')&&$('plist').children.length==0);
setPreset('Cafe');$('wallf').value='Marble';const qs=[];$('fcat').walk(e=>{if(e.attrs['data-q']=='chair')qs.push(e)});qs[0].value='9';qs[0].listeners.input.forEach(f=>f());
$('name').value='T2';$('save').onclick();setPreset('Library');$('wallf').value='Match the preset';let load2;$('sl').children.forEach(r=>{if(r.children[0]&&r.children[0].textContent=='T2')r.children.forEach(b=>{if(b.textContent=='Load')load2=b})});load2.onclick();
ck('restored preset+finish',T.v('preset')=='Cafe'&&T.v('wallf')=='Marble');ck('restored quantity',T.prompt().includes('Chair(s) x9'));
$('wallf').value='Match the preset';
console.log(fails?('DOM FAILS: '+fails):'DOM TESTS PASSED');process.exit(fails?1:0);
