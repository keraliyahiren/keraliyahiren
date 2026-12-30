import { readFile, writeFile, mkdir } from 'node:fs/promises';
import sharp from 'sharp';
import * as simpleIcons from 'simple-icons';
import subsetFont from 'subset-font';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const root = new URL('./', import.meta.url);
const config = JSON.parse(await readFile(new URL('config.json', root), 'utf8'));
let live = null;
try { live = JSON.parse(await readFile(new URL('data/github.json', root), 'utf8')); } catch {}
const sample = !live;
const stats = live?.stats ?? {commits:128,pullRequests:6,issues:4,stars:18,repositories:12,followers:42};
const contributions = live?.contributions ?? {total:246,currentStreak:3,longestStreak:14,longestStreakStart:'2026-09-01',longestStreakEnd:'2026-09-14',days:[]};
const langs = live?.languages?.length ? live.languages.slice(0,5) : [{name:'Python',percent:58},{name:'PHP',percent:18},{name:'Jupyter Notebook',percent:12},{name:'JavaScript',percent:7},{name:'CSS',percent:5}];
const out = new URL('cards/', root);
await mkdir(out, {recursive:true});

const allText = [config.name,config.role,config.location,...config.about.map(x=>x.message),...config.stack,...config.projects.flatMap(p=>[p.name,p.description,...p.tags]),'COMMITS PRS ISSUES STARS REPOS LANGUAGES STREAK CONTRIBUTIONS CURRENT LONGEST TODAY THIS WEEK SHIPPED STARTED git push origin main Everything up-to-date'].join(' ');
const fontPath = new URL('../assets/JetBrainsMono-Regular.otf', root);
let fontData = null;
try { fontData = await subsetFont(await readFile(fontPath), [...new Set(allText)].join(''), {targetFormat:'woff2'}); } catch { console.warn('JetBrains Mono font asset not found; using a monospace fallback. Add JetBrainsMono-Regular.otf at assets/ to embed a subset.'); }
const fontFormat = fontData && Buffer.from(fontData).subarray(0,4).toString() === 'wOF2' ? ['font/woff2','woff2'] : ['font/otf','opentype'];
const fontCss = fontData ? `@font-face{font-family:JB;src:url(data:${fontFormat[0]};base64,${Buffer.from(fontData).toString('base64')}) format('${fontFormat[1]}');font-weight:400}` : '';

const esc = s => String(s ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&apos;');
const hash = s => createHash('sha1').update(s).digest('hex').slice(0,7);
const wrapWords = (value, limit=96) => { const words=String(value).split(/\s+/); const lines=[]; let line=''; for(const word of words){ if(line && (line+' '+word).length>limit){lines.push(line);line=word;} else line+=(line?' ':'')+word;} if(line)lines.push(line); return lines.slice(0,2); };
const rect = (x,y,w,h,fill,rx=4, extra='') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" ${extra}/>`;
const txt = (x,y,value,size=16,color='var(--text)',weight=400,extra='') => `<text x="${x}" y="${y}" font-family="JB,JetBrains Mono,monospace" font-size="${size}" font-weight="${weight}" fill="${color}" ${extra}>${esc(value)}</text>`;
const baseStyle = (c, duration=12) => `<style>${fontCss}:root{--bg:${c.card};--border:${c.border};--text:${c.text};--muted:${c.muted};--empty:${c.empty};--a:${c.accent};--l1:${c.levels[0]};--l2:${c.levels[1]};--l3:${c.levels[2]};--l4:${c.levels[3]}}.card{fill:var(--bg);stroke:var(--border);stroke-width:2}.label{fill:var(--muted);font:600 13px JB,monospace;letter-spacing:2px}.sq{shape-rendering:crispEdges}.pop{opacity:1;transform-box:fill-box;transform-origin:center;animation:pop ${duration}s infinite}.reveal{opacity:1;animation:reveal ${duration}s infinite}.sweep{opacity:0;animation:sweep ${duration}s infinite}.bar{animation:fill ${duration}s infinite;transform-box:fill-box;transform-origin:left}.flip{animation:flip ${duration}s infinite;transform-box:fill-box;transform-origin:center}.sample{fill:var(--muted);font:600 10px JB,monospace;letter-spacing:1px}@keyframes pop{0%,5%{opacity:0;transform:scale(.3)}16%,82%{opacity:1;transform:scale(1)}92%,100%{opacity:0;transform:scale(.3)}}@keyframes reveal{0%,7%{opacity:0}18%,82%{opacity:1}93%,100%{opacity:0}}@keyframes sweep{0%,22%{opacity:0;transform:translateX(-180px)}35%{opacity:.22}52%,100%{opacity:0;transform:translateX(650px)}}@keyframes fill{0%,10%{transform:scaleX(0)}35%,82%{transform:scaleX(1)}94%,100%{transform:scaleX(0)}}@keyframes flip{0%,7%{opacity:0;transform:rotateY(90deg) scale(.7)}18%,84%{opacity:1;transform:rotateY(0) scale(1)}94%,100%{opacity:0;transform:rotateY(90deg) scale(.7)}}@media(prefers-reduced-motion:reduce){.pop,.reveal,.sweep,.bar,.flip{animation:none!important;opacity:1!important;transform:none!important}}</style>`;
const svgStart = (w,h,c,d=12) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img">${baseStyle(c,d)}${rect(1,1,w-2,h-2,'var(--bg)',20,'class="card"')}`;
const endSvg = `</svg>`;
const themes = ['light','dark'];
const iconBySlug = new Map(Object.values(simpleIcons).filter(v=>v && typeof v==='object' && v.slug && v.path).map(v=>[v.slug,v]));
const iconSlug = item => ({'python':'python','pandas':'pandas','numpy':'numpy','scikit-learn':'scikitlearn','plotly':'plotly','seaborn':'seaborn','matplotlib':'matplotlib','machine learning':'tensorflow','html':'html5','css':'css3','javascript':'javascript','bootstrap':'bootstrap','php':'php','sql':'mysql','mysql':'mysql'}[item.toLowerCase()] ?? 'codepen');
const iconMarkup=(slug,x,y,size=24)=>{const ico=iconBySlug.get(slug);if(!ico)return `<path d="M${x+2} ${y+5}l-5 7 5 7M${x+size-2} ${y+5}l5 7-5 7M${x+size*.42} ${y+size-2}l${size*.16}-${size+2}" stroke="var(--a)" stroke-width="2" fill="none" stroke-linecap="round"/>`;return `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 24 24"><path d="${ico.path}" fill="var(--a)"/></svg>`;};
const readPhoto = async () => {
  if (!config.photo) {
    console.warn('No profile photo configured.');
    return null;
  }

  try {
    const photoPath = fileURLToPath(
      new URL('../' + config.photo, root)
    );

    const { data, info } = await sharp(photoPath)
      .rotate()
      .resize(40, 40, {
        fit: 'cover',
        position: 'attention'
      })
      .removeAlpha()
      .raw()
      .toBuffer({ resolveWithObject: true });

    console.log('Profile photo loaded:', photoPath);

    return { data, info };
  } catch (error) {
    console.error('Profile photo could not be loaded:', error.message);
    throw error;
  }
};
const photoPixels=await readPhoto();
function pixelName(name,x,y,cell=10,gap=3) {
  const glyphs = {H:['10001','10001','10001','11111','10001','10001','10001'],I:['11111','00100','00100','00100','00100','00100','11111'],R:['11110','10001','10001','11110','10100','10010','10001'],E:['11111','10000','10000','11110','10000','10000','11111'],N:['10001','11001','10101','10011','10001','10001','10001']};
  let out='', cursor=x;
  for (const ch of name) { const g=glyphs[ch] ?? glyphs.I; for(let row=0;row<7;row++) for(let col=0;col<5;col++){const on=g[row][col]==='1',xx=cursor+col*(cell+gap),yy=y+row*(cell+gap);out+=rect(xx,yy,cell,cell,on?'var(--a)':'var(--empty)',2,on?`class="pop" style="animation-delay:${(row*5+col)*0.035}s"`:'');}cursor+=5*(cell+gap)+cell*1.2;}return out;
}
function grid(x,y,cols,rows,size,gap,levels,seed=1,active=[]) {let s='';for(let i=0;i<cols*rows;i++){const xx=x+(i%cols)*(size+gap),yy=y+Math.floor(i/cols)*(size+gap);const v=active.length?active[i]:((i*17+seed*13)%31===0?4:((i*7+seed)%19===0?3:((i*11+seed)%11===0?2:((i*5+seed)%7===0?1:0))));s+=rect(xx,yy,size,size,v?levels[v-1]:'var(--empty)',2,`class="${v?'pop':''}" style="animation-delay:${(i%65)*0.008}s"`);}return s;}
function write(name,content){return writeFile(new URL(name,out),content);}

for(const theme of themes){
 const c=config.colors[theme];
 const faceShades = theme === 'light'
  ? [
      '#E0F2FE',
      '#BAE6FD',
      '#7DD3FC',
      '#38BDF8',
      '#0284C7',
      '#0369A1',
      '#075985'
    ]
  : [
      '#082F49',
      '#0C4A6E',
      '#075985',
      '#0369A1',
      '#0284C7',
      '#38BDF8',
      '#7DD3FC'
    ];
 let face='';
 for(let r=0;r<40;r++)for(let col=0;col<40;col++){const dx=(col-19.5)/18,dy=(r-19)/19,head=dx*dx+dy*dy<.88;let idx=0;if(head&&photoPixels){const k=(r*40+col)*photoPixels.info.channels,rr=photoPixels.data[k],gg=photoPixels.data[k+1],bb=photoPixels.data[k+2],lum=.2126*rr+.7152*gg+.0722*bb;idx=Math.min(6,Math.floor(lum/256*7));}else if(head){const eyes=r>=17&&r<=18&&(col===13||col===14||col===25||col===26),mouth=r>=27&&r<=28&&col>=16&&col<=23,hair=r<11&&Math.abs(col-19.5)<17;idx=1+((r*3+col*5)%6);if(hair)idx=6;if(eyes||mouth)idx=0;}face+=rect(90+col*7,100+r*7,6,6,head?faceShades[idx]:c.card,1,`class="pop" style="animation-delay:${(r*40+col)*.0008}s"`);}
 let header=svgStart(1280,420,c,13)+txt(54,58,'/ PROFILE / 01',13,'var(--muted)',600)+face+txt(390,90,'HELLO, I AM',14,'var(--muted)',600)+pixelName(config.name,390,125,11,4)+`<defs><linearGradient id="shine"><stop stop-color="white" stop-opacity="0"/><stop offset=".5" stop-color="white" stop-opacity=".8"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient></defs><rect x="360" y="105" width="740" height="150" fill="url(#shine)" class="sweep"/>`+txt(390,285,config.role,23,'var(--text)',700)+txt(390,320,`⌖ ${config.location}`,16,'var(--muted)',400)+txt(90,390,photoPixels?'PHOTO / PIXELATED':'PHOTO PLACEHOLDER',9,'var(--muted)',500)+txt(90,410,`@${config.username}`,13,'var(--muted)',500)+txt(1060,410,'SQUARES / DATA / CODE',12,'var(--muted)',500)+endSvg;await write(`header-${theme}.svg`,header);
 let about=svgStart(1280,340,c)+txt(36,42,'/ ABOUT ME',14,'var(--muted)',700)+txt(1110,42,'git log --graph',12,'var(--muted)',500)+`<path d="M70 76 V286" fill="none" stroke="var(--a)" stroke-width="3" stroke-dasharray="220" class="reveal"/>`;
 config.about.forEach((a,i)=>{const y=94+i*59,lines=wrapWords(`${a.label}: ${a.message}`,96);about+=`<circle cx="70" cy="${y-5}" r="6" fill="var(--a)" class="pop" style="animation-delay:${i*.16}s"/>`+txt(96,y-9,hash(a.date+a.message),12,'var(--a)',700)+txt(190,y-9,lines[0],13,'var(--text)',500)+(lines[1]?txt(190,y+9,lines[1],13,'var(--text)',500):'')+txt(1200,y-9,a.date,12,'var(--muted)',500,'text-anchor="end"');if(i===0)about+=txt(126,y-27,'(HEAD -> main)',10,'var(--a)',600);});about+=txt(96,316,'4 commits · a timeline of building, learning and shipping',11,'var(--muted)',400)+endSvg;await write(`about-${theme}.svg`,about);
 let stack=svgStart(1280,280,c)+txt(36,42,'/ STACK',14,'var(--muted)',700);config.stack.forEach((item,i)=>{const col=i%8,row=Math.floor(i/8),x=36+col*151,y=68+row*92,slug=iconSlug(item),parts=wrapWords(item,10);stack+=rect(x,y,72,72,'var(--bg)',9,'stroke="var(--border)"')+iconMarkup(slug,x+25,y+8,22)+txt(x+36,y+51,parts[0].length>10?parts[0].slice(0,9)+'…':parts[0],9,'var(--text)',600,`text-anchor="middle" class="flip" style="animation-delay:${i*.06}s"`)+(parts[1]?txt(x+36,y+63,parts[1],8,'var(--text)',600,'text-anchor="middle"'):'');});stack+=endSvg;await write(`stack-${theme}.svg`,stack);
 const statItems=[['COMMITS',stats.commits],['PRS',stats.pullRequests],['ISSUES',stats.issues],['STARS',stats.stars],['REPOS',stats.repositories]];let stat=svgStart(630,300,c)+txt(28,40,'/ GITHUB STATS',14,'var(--muted)',700)+(sample?txt(510,40,'SAMPLE DATA',9,'var(--a)',700):'');statItems.forEach(([label,val],i)=>{const x=30+i*120,base=245,height=val?Math.max(18,Math.log10(val+1)/Math.log10(Math.max(2,...statItems.map(v=>v[1])+1))*115):8;stat+=txt(x,76,String(val),20,'var(--text)',700)+txt(x,98,label,9,'var(--muted)',600)+rect(x,base-height,74,height,'var(--a)',3,`class="pop" style="animation-delay:${i*.13}s"`);for(let j=1;j<Math.ceil(height/13);j++)stat+=rect(x,base-j*13,74,2,c.border,0);});stat+=txt(30,278,sample?'Replace sample values by running the data workflow.':'Live public GitHub totals',10,'var(--muted)',400)+endSvg;await write(`stats-${theme}.svg`,stat);
 const languageGroups=langs.slice(0,4).map(l=>({name:l.name,percent:l.percent}));const used=languageGroups.reduce((a,l)=>a+l.percent,0);languageGroups.push({name:'Other',percent:Math.max(0,100-used)});const counts=languageGroups.map(l=>Math.floor(l.percent));let remainder=100-counts.reduce((a,b)=>a+b,0);for(let i=0;remainder>0;i=(i+1)%counts.length){counts[i]++;remainder--;}const languageCells=[];counts.forEach((n,i)=>{for(let j=0;j<n;j++)languageCells.push(4-i);});let language=svgStart(630,300,c)+txt(28,40,'/ LANGUAGES',14,'var(--muted)',700)+(sample?txt(510,40,'SAMPLE DATA',9,'var(--a)',700):'')+grid(30,65,10,10,15,5,c.levels,8,languageCells);languageGroups.forEach((l,i)=>{const shade=i===4?'var(--empty)':c.levels[3-i];language+=rect(255,76+i*36,10,10,shade,2)+txt(276,86+i*36,l.name.length>20?l.name.slice(0,19)+'…':l.name,11,'var(--text)',500)+txt(585,86+i*36,`${l.percent.toFixed(1)}%`,11,'var(--muted)',500,'text-anchor="end"');});language+=txt(30,270,'100 squares · approximately 1% each; remaining languages grouped as Other.',9,'var(--muted)',400)+endSvg;await write(`languages-${theme}.svg`,language);
 const year=new Date().getUTCFullYear();const dayMap=new Map((contributions.days??[]).map(d=>[d.date,d.contributionCount]));const longestDays=new Set();if(contributions.longestStreakStart&&contributions.longestStreakEnd){for(let d=new Date(contributions.longestStreakStart+'T00:00:00Z');d<=new Date(contributions.longestStreakEnd+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+1))longestDays.add(d.toISOString().slice(0,10));}let streak=svgStart(1280,260,c)+txt(36,40,'/ CONTRIBUTION STREAK',14,'var(--muted)',700)+(sample?txt(1115,40,'SAMPLE DATA',9,'var(--a)',700):'');const values=[];for(let i=0;i<365;i++){const day=new Date(Date.UTC(year,0,1+i)).toISOString().slice(0,10);values.push(dayMap.get(day)??(sample&&i%11<4?((i*3)%6)+1:0));}const max=Math.max(1,...values);for(let i=0;i<365;i++){const day=new Date(Date.UTC(year,0,1+i)).toISOString().slice(0,10),date=new Date(day+'T00:00:00Z'),col=Math.floor((Math.floor((Date.UTC(year,0,1).valueOf()/86400000)+i+4)%7+i)/7),row=date.getUTCDay(),x=35+Math.floor((i+new Date(Date.UTC(year,0,1)).getUTCDay())/7)*17,y=68+row*19,level=values[i]===0?0:Math.min(4,Math.ceil(values[i]/max*4)),highlight=longestDays.has(day);streak+=rect(x,y,12,12,highlight?'var(--a)':level?c.levels[level-1]:'var(--empty)',2,`class="pop" style="animation-delay:${(i%200)*.006}s"`);}const metrics=[['TOTAL',contributions.total],['CURRENT',contributions.currentStreak],['LONGEST',contributions.longestStreak]];metrics.forEach(([label,val],i)=>{const x=1000,y=98+i*53;streak+=txt(x,y,String(val),24,'var(--text)',700)+txt(x+105,y,label,10,'var(--muted)',700);});streak+=txt(1000,244,contributions.longestStreakStart&&contributions.longestStreakEnd?`${contributions.longestStreakStart} — ${contributions.longestStreakEnd}`:'Longest streak dates unavailable',9,'var(--muted)',400)+endSvg;await write(`streak-${theme}.svg`,streak);
 await write(`projects-heading-${theme}.svg`,svgStart(1280,90,c)+txt(36,54,'/ SELECTED PROJECTS',16,'var(--muted)',700)+txt(1110,54,'BUILD LOG',11,'var(--a)',700)+endSvg);
 for(let i=0;i<config.projects.length;i++){const p=config.projects[i];let card=svgStart(630,205,c)+txt(28,39,`0${i+1} / PROJECT`,10,'var(--muted)',600)+txt(28,77,p.name.length>27?p.name.slice(0,26)+'…':p.name,18,'var(--text)',700)+txt(28,110,p.description.length>56?p.description.slice(0,55)+'…':p.description,11,'var(--muted)',400)+rect(28,139,9,9,'var(--a)',5)+txt(45,148,p.language,10,'var(--text)',600);let tx=28;for(const tag of p.tags.slice(0,4)){const width=Math.max(48,tag.length*7+18);card+=rect(tx,164,width,23,'var(--empty)',6)+txt(tx+9,179,tag,9,'var(--muted)',600);tx+=width+7;}card+=txt(590,39,'↗',16,'var(--a)',700,'text-anchor="end"')+endSvg;await write(`project-${i+1}-${theme}.svg`,card);}
 const linkLabels=[['GitHub','github'],['LinkedIn','linkedin'],['Contact','linkedin'],['Repositories','github']];for(let i=0;i<linkLabels.length;i++){const [label,slug]=linkLabels[i];let iconPath=slug==='email'?`<path d="M22 28h24v16H22z M22 29l12 9 12-9" fill="none" stroke="var(--a)" stroke-width="2"/>`:slug==='portfolio'?`<circle cx="34" cy="34" r="12" fill="none" stroke="var(--a)" stroke-width="2"/><path d="M22 34h24M34 22c-7 8-7 16 0 24M34 22c7 8 7 16 0 24" stroke="var(--a)" fill="none" stroke-width="1.5"/>`:iconMarkup(slug,22,22,24);await write(`link-${i+1}-${theme}.svg`,svgStart(290,82,c)+iconPath+txt(68,48,label.toUpperCase(),13,'var(--text)',700)+txt(260,48,'↗',15,'var(--a)',700,'text-anchor="end"')+endSvg);}
 let footer=svgStart(1280,120,c)+txt(36,43,'$ git push origin main',15,'var(--text)',600);for(let i=0;i<44;i++)footer+=rect(36+i*27,61,20,15,c.levels[i%4],2,`class="pop" style="animation-delay:${i*.035}s"`);footer+=txt(36,101,'Everything up-to-date',12,'var(--muted)',500)+endSvg;await write(`footer-${theme}.svg`,footer);
}
const pic=(name,alt,width,half=false,small=false)=>`<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="profile/cards/${name}-dark.svg">\n  <img src="profile/cards/${name}-light.svg" alt="${esc(alt)}" width="${width}" ${small?'style="width:23%;max-width:290px"':half?'style="width:49%;max-width:630px"':'style="width:100%;max-width:1280px"'}>\n</picture>`;
const projectPics=config.projects.map((p,i)=>`<a href="${esc(p.url)}">\n${pic(`project-${i+1}`,`${p.name} project card`,630,true)}\n</a>`).join('\n');
const linksMarkdown=[['GitHub',config.links.github],['LinkedIn',config.links.linkedin],['Email',config.links.email],['Repositories',config.links.repositories]].map(([label,url],i)=>`<a href="${esc(url)}">\n${pic(`link-${i+1}`,`${label} link`,290,false,true)}\n</a>`).join('\n');
const readme=`<!-- Generated by profile/render.mjs. Edit profile/config.json, then run npm run render. -->
${pic('header','Hiren — Data Science profile header with square pixel portrait',1280)}

${pic('about','About Hiren shown as a git commit log',1280)}

${pic('stack','Technology stack shown as animated square tiles',1280)}

<p align="center">
<a href="https://github.com/${config.username}">${pic('stats','GitHub statistics: commits, pull requests, issues, stars and repositories',630,true)}</a>
<a href="https://github.com/${config.username}">${pic('languages','Programming language distribution shown as a 100-square grid',630,true)}</a>
</p>

${pic('streak','Annual GitHub contribution calendar and streak metrics',1280)}

${pic('projects-heading','Selected projects section heading',1280)}

<p align="center">
${projectPics}
</p>

<p align="center">
${linksMarkdown}
</p>

${pic('footer','Animated terminal footer showing git push origin main',1280)}
`;
await writeFile(new URL('../README.md',root),readme);
console.log(`Rendered ${themes.length} themes for header, about, stack, stats, languages, streak, projects, links and footer.`);
