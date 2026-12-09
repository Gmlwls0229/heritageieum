(function(){
  var hdr=document.getElementById('hdr'),mg=document.getElementById('mgive'),hero=document.querySelector('.hero');
  function onScroll(){var y=window.scrollY;hdr.classList.toggle('scrolled',y>10);mg.classList.toggle('show',y>hero.offsetHeight);}
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();

  var data={amounts:[]};
  try{data=JSON.parse(document.getElementById('give-data').textContent);}catch(e){}
  var mode='month',cur=data.default||0;
  var btns=document.querySelectorAll('.amounts button'),impact=document.getElementById('impact'),note=document.getElementById('giveNote');
  function esc(s){return String(s||'').replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function bold(s){var t=esc(s),i=t.indexOf('이면');return i>0?'<b>'+t.slice(0,i)+'</b>'+t.slice(i):t;}
  function render(){
    var a=data.amounts[cur]||{};
    impact.innerHTML=bold(mode==='once'?a.once:a.monthly);
    note.textContent=mode==='once'?(data.once_note||''):(data.monthly_note||'');
  }
  btns.forEach(function(b){b.addEventListener('click',function(){cur=+b.dataset.i;btns.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});render();});});
  document.querySelectorAll('.tabs button').forEach(function(t){t.addEventListener('click',function(){mode=t.id==='tab-once'?'once':'month';document.querySelectorAll('.tabs button').forEach(function(x){x.setAttribute('aria-selected',x===t?'true':'false');});render();});});
  render();

  var toast=document.getElementById('toast'),tt;
  function say(m){toast.textContent=m;toast.classList.add('show');clearTimeout(tt);tt=setTimeout(function(){toast.classList.remove('show');},1900);}
  function sel(el){var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r);}
  document.getElementById('copyAcc').addEventListener('click',function(){
    var el=document.getElementById('accNo');
    try{navigator.clipboard.writeText(el.textContent.trim()).then(function(){say('계좌번호를 복사했습니다');},function(){sel(el);say('계좌번호를 길게 눌러 복사해 주세요');});}
    catch(e){sel(el);say('계좌번호를 길게 눌러 복사해 주세요');}
  });
})();

/* 배너 영상: 소리 켜기 / 끄기 (영상마다) */
(function(){
  document.querySelectorAll('.video-banner').forEach(function(box){
    var btn=box.querySelector('.sound'),fr=box.querySelector('iframe');
    if(!btn||!fr)return;
    function cmd(func,args){try{fr.contentWindow.postMessage(JSON.stringify({event:'command',func:func,args:args||[]}),'*');}catch(e){}}
    var pp=box.querySelector('.pp');
    if(pp){pp.addEventListener('click',function(){
      var paused=pp.getAttribute('aria-pressed')!=='true';
      cmd(paused?'pauseVideo':'playVideo');
      pp.setAttribute('aria-pressed',paused?'true':'false');
      pp.textContent=paused?'다시 재생':'일시정지';
    });}
    btn.addEventListener('click',function(){
      var on=btn.getAttribute('aria-pressed')!=='true';
      if(on){
        document.querySelectorAll('.video-banner').forEach(function(o){
          if(o===box)return;var b=o.querySelector('.sound'),f=o.querySelector('iframe');
          if(b&&f&&b.getAttribute('aria-pressed')==='true'){try{f.contentWindow.postMessage(JSON.stringify({event:'command',func:'mute',args:[]}),'*');}catch(e){}b.setAttribute('aria-pressed','false');b.textContent='소리 켜기';}
        });
        cmd('unMute');cmd('setVolume',[80]);cmd('playVideo');
      }else{cmd('mute');}
      btn.setAttribute('aria-pressed',on?'true':'false');
      btn.textContent=on?'소리 끄기':'소리 켜기';
    });
  });
})();

(function(){var l=document.querySelector('.sup-list'),b=document.querySelector('.sup-more');if(!l||!b)return;
function chk(){if(l.classList.contains('open'))return;b.hidden=l.scrollHeight<=l.clientHeight+2;}
chk();window.addEventListener('resize',chk);
b.addEventListener('click',function(){var o=l.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false');b.textContent=o?'접기':'전체보기';if(!o)chk();});})();
