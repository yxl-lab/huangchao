'use strict';
const el=q=>document.querySelector(q);
const src=name=>'media/'+name+'.webp';
const slides=[
  ['hall','放映厅','从放映厅后排望向显像管电视与瀑布壁画'],
  ['reverse','厅门','从前排回望片柜与贴着海报的木门'],
  ['counter','售票处','玻璃柜里的汽水瓶和架上的录像带'],
  ['stairs','楼梯间','扶手旁的老式电影海报'],
  ['loft','楼上住处','窗前饭桌、收音机和花被']
];
let index=0,request=0;
function change(step){
  index=(index+step+slides.length)%slides.length;
  const [file,title,alt]=slides[index], img=new Image(), i=index, current=++request;
  img.onload=()=>{
    if(current!==request)return;
    el('#hero').src=img.src;el('#hero').alt=alt;
    el('#now').textContent=String(i+1).padStart(2,'0');
    el('.slide i').style.width=(i+1)*100/slides.length+'%';
    el('#heroLabel').textContent=title;
  };
  img.src=src(file);
}
document.querySelectorAll('[data-change]').forEach(b=>b.onclick=()=>change(+b.dataset.change));
let touch;
el('#top').addEventListener('touchstart',e=>{touch=e.touches[0]},{passive:true});
el('#top').addEventListener('touchend',e=>{
  if(!touch)return;const dx=e.changedTouches[0].clientX-touch.clientX,dy=e.changedTouches[0].clientY-touch.clientY;
  if(Math.abs(dx)>60&&Math.abs(dx)>2*Math.abs(dy))change(dx<0?1:-1);touch=null
});
const rooms=[
 ['门面','entrance','“好片连映，免费茶水。” 宣传单和报纸遮住了半扇玻璃门。'],
 ['柜台','tickets','晚场六点，票价贰元。那支圆珠笔还压在租借簿上。'],
 ['放映厅','benches','八张木条长凳，六把红折椅，中间留了一条通向电视的过道。'],
 ['电视前','glass','杯底留着一圈水印。按 E 停止放映，再按一次就能听到进带声。'],
 ['带柜','tapes','有的片盒倒着叠，有的斜靠在一起。找找门边的灯光开关。'],
 ['楼梯','stairs','沿十九级台阶上楼。放映声渐远，可以听见脚步落在水泥上的回声。'],
 ['住处','loft','前厅上方留了一间住处。饭菜已上桌，碗筷是两人份。'],
 ['窗前','radio','一盘磁带、一封信、一只红闹钟。靠近窗台，可以打开收音机。']
];
const compare=[
 ['放映厅','cycles-hall','hall','留意电视下方地砖的反光，以及橙色帘子透出的光线。'],
 ['回望厅门','cycles-reverse','reverse','对照门槛漏进来的光，以及白色灯管在墙上的亮度过渡。'],
 ['楼上住处','cycles-loft','loft','两种渲染下，窗边的日光和桌下的暗部各有不同。'],
 ['带柜修正','before','after','从斜侧面发现隔墙穿过了搁板。把墙收短后，带盒露了出来。'],
 ['楼梯布置','stair-early','stairs','补上墙面的旧海报，调整台阶与扶手的受光。'],
 ['柜面细节','glass-early','glass','打开的带盒、遥控器、橡皮筋和杯痕，都是靠近电视才看清的东西。']
];
function tabs(root,items,onSelect){
 const buttons=items.map((r,i)=>{
   const b=document.createElement('button');b.textContent=r[0];
   b.onclick=()=>{buttons.forEach(t=>t.setAttribute('aria-pressed',String(t===b)));onSelect(r,i)};
   root.append(b);return b;
 });buttons[0].click();
}
tabs(el('#roomnav'),rooms,([title,file,story])=>{
 el('#room').src=src(file);el('#room').alt=title+' · '+story;el('#fulltitle').textContent=title;el('#story').textContent=story;
});
const slider=el('#slider');
slider.oninput=()=>{
 el('#wipe').style.setProperty('--pos',slider.value+'%');
 el('.tagl').hidden=+slider.value<22;el('.tagr').hidden=+slider.value>78;
};
tabs(el('#pairnav'),compare,([name,a,b,caption],i)=>{
 const labels=i<3?['Blender · Cycles','Godot · 实机']:['修订前','修订后'];
 el('#left').src=src(a);el('#right').src=src(b);
 el('#left').alt=name+labels[0];el('#right').alt=name+labels[1];
 el('.tagl').textContent=labels[0];el('.tagr').textContent=labels[1];el('#contrast').textContent=caption;
 slider.value=50;slider.oninput();
});
const screen=el('#theater'),movie=el('video');
el('[data-play]').onclick=()=>{screen.showModal();movie.play().catch(()=>{})};
screen.onclose=()=>movie.pause();
el('#enlarge').onclick=()=>{
 el('#fullimg').alt=el('#room').alt;el('#fullimg').src=el('#room').src;el('#full').showModal()
};
document.querySelectorAll('dialog').forEach(d=>{
 d.querySelector('.exit').onclick=()=>d.close();
 d.addEventListener('click',e=>{if(e.target===d)d.close()});
});
const chapters=[[0,'厅中'],[6.545,'电视'],[18.212,'片架'],[26.014,'柜台'],[37.146,'楼梯'],[46.169,'饭桌'],[50.911,'窗前'],[65.111,'下楼'],[74.443,'回厅']];
const links=chapters.map(([time,label])=>{
 const b=document.createElement('button'),t=document.createElement('small');
 t.textContent='0'+Math.floor(time/60)+':'+String(Math.floor(time%60)).padStart(2,'0');
 b.append(t,label);b.onclick=()=>{movie.currentTime=time;movie.play().catch(()=>{})};
 el('#chapterlinks').append(b);return b;
});
movie.ontimeupdate=()=>links.forEach((b,i)=>b.classList.toggle('active',movie.currentTime>=chapters[i][0]&&movie.currentTime<(chapters[i+1]?.[0]??Infinity)));
function openFilmLink(){
 if(location.hash==='#film'&&!screen.open){
   screen.showModal();
   movie.play().catch(()=>{ /* Browser may wait for a click on the play control. */ });
 }
}
screen.addEventListener('close',()=>{
 if(location.hash==='#film') history.replaceState(null,'',location.pathname+location.search);
});
window.addEventListener('hashchange',openFilmLink);
openFilmLink();
