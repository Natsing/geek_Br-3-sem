(function(window,document){
  "use strict";
  var counter=109936294, location=window.location;
  var articles=[
    'razbor-mrt-pozvonochnika',
    'bol-v-poyasnice-uprazhneniya-i-nagruzka',
    'rehabilitaciya-posle-plastiki-pks',
    'povrezhdenie-meniska-uprazhneniya-i-vosstanovlenie',
    'adgezivnyj-kapsulit-zamorozhennoe-plecho',
    'povrezhdenie-vrashchatelnoj-manzhety-plecha',
    'rehabilitaciya-posle-endoprotezirovaniya-tazobedrennogo-sustava',
    'razryv-sustavnoy-guby-plecha',
    'golovnaya-bol-napryazheniya-lfk',
    'bol-v-shee-uprazhneniya-i-nagruzka',
    'bol-v-poyasnice-otdaet-v-nogu',
    'patellofemoralnaya-bol-kolena',
    'artroz-kolena-uprazhneniya-reabilitaciya',
    'reabilitaciya-posle-shva-meniska',
    'reabilitaciya-posle-razryva-ahillova-suhozhiliya'
  ];
  var contacts=['click_telegram','click_phone','click_max','click_lasalute','click_smp_med'];
  function siteURL(url){return url.protocol==='https:'&&['docbratus.ru','www.docbratus.ru'].indexOf(url.hostname)!==-1;}
  function page(path){
    if(path==='/'||path==='/index.html')return {type:'home',id:'home'};
    if(path==='/wellness.html')return {type:'wellness',id:'wellness'};
    if(path==='/articles/'||path==='/articles/index.html')return {type:'articles',id:'articles'};
    for(var i=0;i<articles.length;i++)if(path==='/articles/'+articles[i]+'.html')return {type:'article',id:articles[i]};
    return null;
  }
  var here=page(location.pathname);
  if(!siteURL(location)||!here||window.__docbratusAnalyticsBound)return;
  window.__docbratusAnalyticsBound=true;
  function send(goal,params){try{if(typeof window.ym==='function')window.ym(counter,'reachGoal',goal,params);}catch(ignore){}}
  function init(){
    if(window.__docbratusCounterInitialized)return;
    window.__docbratusCounterInitialized=true;
    if(typeof window.ym!=='function'){
      window.ym=function(){(window.ym.a=window.ym.a||[]).push(arguments);};
      window.ym.l=Date.now();
    }
    var referrer='';
    try{var ref=new URL(document.referrer);if(ref.protocol==='http:'||ref.protocol==='https:')referrer=ref.origin+'/';}catch(ignore){}
    try{
      window.ym(counter,'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:false,
        url:location.origin+location.pathname,referrer:referrer});
      var loaded=false;
      for(var i=0;i<document.scripts.length;i++)if((document.scripts[i].src||'').indexOf('https://mc.yandex.ru/metrika/tag.js')===0)loaded=true;
      if(!loaded){var script=document.createElement('script');script.async=true;script.src='https://mc.yandex.ru/metrika/tag.js?id='+counter;document.head.appendChild(script);}
    }catch(ignore){}
  }
  var sourceArticle=here.type==='article'?here.id:null;
  if(!sourceArticle){try{var ref=new URL(document.referrer),previous=siteURL(ref)?page(ref.pathname):null;if(previous&&previous.type==='article')sourceArticle=previous.id;}catch(ignore){}}
  function params(link){
    var placement='body';
    if(link){
      if(link.closest('header,.db-header'))placement='header';
      else if(link.closest('.float-cta'))placement='floating';
      else if(link.closest('footer'))placement='footer';
      else if(link.closest('#consultation,.article-cta'))placement='article_cta';
      else if(link.closest('.hero'))placement='hero';
      else if(link.closest('#booking'))placement='booking';
      else if(link.closest('#pricing'))placement='pricing';
    }
    var value={page_type:here.type,page_id:here.id,placement:placement};
    if(sourceArticle)value.article_id=sourceArticle;
    return value;
  }
  function click(event){
    if(event.isTrusted===false||(event.type==='auxclick'?event.button!==1:event.button>0))return;
    var target=event.target;
    if(target&&target.nodeType===3)target=target.parentElement;
    var link=target&&typeof target.closest==='function'?target.closest('a[href]'):null;
    if(!link)return;
    var goal=link.getAttribute('data-metrika-goal'),value=params(link);
    if(contacts.indexOf(goal)!==-1){send(goal,value);return;}
    var url;try{url=new URL(link.href,location.href);}catch(ignore){return;}
    // Only known public targets contribute strings. No link text, user input,
    // arbitrary URL/query/hash, client ID or storage enters custom parameters.
    if(url.protocol==='https:'&&url.hostname==='t.me'&&url.pathname.toLowerCase()==='/docbratus'){send('click_telegram',value);return;}
    if(url.protocol==='tel:'&&url.pathname==='+79657616543'){send('click_phone',value);return;}
    if(!siteURL(url))return;
    var destination=page(url.pathname);if(!destination)return;
    if(destination.type==='home'&&url.hash==='#booking'&&(link.matches('.btn,.db-book,.button')||link.closest('.db-library-footer'))){send('booking_click',value);return;}
    if(destination.type==='article'){value.article_id=destination.id;send('article_click',value);return;}
    if(destination.type==='articles')send('articles_open',value);
  }
  init();
  document.addEventListener('click',click,true);
  document.addEventListener('auxclick',click,true);
  if(here.type==='article')send('article_view',params(null));
})(window,document);
