const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'../site/booking-metrika.js'),'utf8');
const slug='razbor-mrt-pozvonochnika';
function boot({pathname='/',query='',host='docbratus.ru',referrer='',initialized=false,missing=false}={}){
 const calls=[],handlers={},scripts=[];
 const doc={referrer,scripts:[],addEventListener(type,fn){(handlers[type]??=[]).push(fn)},createElement(){return {}},head:{appendChild(s){scripts.push(s)}},getElementsByTagName(){return []}};
 const win={location:new URL('https://'+host+pathname+query),document:doc,__docbratusCounterInitialized:initialized};
 if(!missing)win.ym=(...args)=>calls.push(args);
 const context=vm.createContext({window:win,document:doc,URL,Date,WeakSet});
 const run=()=>vm.runInContext(source,context);run();
 const click=(href,{goal=null,classes='',region='body',type='click',button=0,trusted=true,textNode=false}={})=>{
  const link={href:new URL(href,win.location).href,className:classes,getAttribute:k=>k==='href'?href:k==='data-metrika-goal'?goal:null,
   matches:s=>s.split(',').some(x=>x.trim().startsWith('.')&&classes.split(' ').includes(x.trim().slice(1))),
   closest:s=>s==='a[href]'||s==='[data-metrika-goal]'?link:s.includes('.db-library-footer')&&region==='library_footer'?{}:s.includes('.float-cta')&&region==='floating'?{}:s.includes('header')&&region==='header'?{}:s==='footer'&&['footer','library_footer'].includes(region)?{}:s.includes('#consultation')&&region==='article_cta'?{}:s.includes('.hero')&&region==='hero'?{}:s.includes('#booking')&&region==='booking'?{}:s.includes('#pricing')&&region==='pricing'?{}:null};
  const target=textNode?{nodeType:3,parentElement:link}:link;
  const event={type,button,isTrusted:trusted,target,preventDefault(){throw Error('ANALYTICS_MUST_NOT_BLOCK_NAVIGATION')}};
  for(const fn of handlers[type]??[])fn(event);
 };
 const goals=()=>calls.filter(x=>x[1]==='reachGoal').map(x=>({goal:x[2],params:JSON.parse(JSON.stringify(x[3]??{}))}));
 return {win,doc,calls,handlers,scripts,run,click,goals};
}
test('article counter and article_view start once without query or referrer secrets',()=>{
 const e=boot({pathname:'/articles/'+slug+'.html',query:'?phone=SECRET#patient',referrer:'https://google.com/search?q=SECRET'});
 e.run();const init=e.calls.filter(x=>x[1]==='init');assert.equal(init.length,1);assert.equal(init[0][2].webvisor,false);
 assert.equal(init[0][2].url,'https://docbratus.ru/articles/'+slug+'.html');assert.equal(init[0][2].referrer,'https://google.com/');
 assert.equal(e.goals().filter(x=>x.goal==='article_view').length,1);assert.equal(JSON.stringify(e.calls).includes('SECRET'),false);
});
test('existing home counter is retained and each booking click has its placement',()=>{
 const e=boot({initialized:true});e.run();e.click('#booking',{classes:'db-book',region:'header'});
 assert.equal(e.calls.filter(x=>x[1]==='init').length,0);assert.deepEqual(e.goals(),[{goal:'booking_click',params:{page_type:'home',page_id:'home',placement:'header'}}]);
});
test('published article button class is a booking CTA, not just the header button',()=>{
 const e=boot({pathname:'/articles/'+slug+'.html',initialized:true});e.click('/#booking',{classes:'button',region:'article_cta'});
 assert.equal(e.goals().at(-1).goal,'booking_click');assert.equal(e.goals().at(-1).params.placement,'article_cta');
});
test('a Contacts anchor is not a booking CTA',()=>{
 const e=boot({initialized:true});e.click('#booking',{region:'header'});assert.equal(e.goals().length,0);
});
test('catalogue footer booking link is tracked without counting ordinary Contacts links',()=>{
 const e=boot({pathname:'/articles/',initialized:true});e.click('/#booking',{region:'library_footer'});
 assert.equal(e.goals()[0]?.goal,'booking_click');assert.equal(e.goals()[0]?.params.placement,'footer');
});
test('mobile floating booking button is distinguished from a body button',()=>{
 const e=boot({initialized:true});e.click('#booking',{classes:'btn',region:'floating'});
 assert.equal(e.goals()[0].params.placement,'floating');
});
test('article card and catalogue navigation are distinct from article view',()=>{
 const e=boot({pathname:'/articles/',initialized:true});
 e.click(slug+'.html',{classes:'article-card',textNode:true});e.click('/articles/');
 assert.deepEqual(e.goals().map(x=>x.goal),['article_click','articles_open']);assert.equal(e.goals()[0].params.article_id,slug);
});
test('article booking and next home contact carry only a known public article ID',()=>{
 const a=boot({pathname:'/articles/'+slug+'.html',initialized:true});a.click('/#booking',{classes:'btn',region:'article_cta'});
 assert.equal(a.goals().at(-1).goal,'booking_click');assert.equal(a.goals().at(-1).params.article_id,slug);
 const b=boot({initialized:true,referrer:'https://docbratus.ru/articles/'+slug+'.html?patient=SECRET'});
 b.click('https://t.me/DocBratus',{goal:'click_telegram',region:'booking'});
 assert.equal(b.goals()[0].goal,'click_telegram');assert.equal(b.goals()[0].params.article_id,slug);assert.equal(JSON.stringify(b.goals()).includes('SECRET'),false);
});
test('old five contact goal IDs emit exactly one event each',()=>{
 const e=boot({initialized:true});for(const g of ['click_telegram','click_phone','click_max','click_lasalute','click_smp_med'])e.click('https://example.com/',{goal:g});
 assert.equal(e.goals().length,5);assert.deepEqual(e.goals().map(x=>x.goal),['click_telegram','click_phone','click_max','click_lasalute','click_smp_med']);
});
test('unknown goals, unknown articles and synthetic clicks cannot send free text',()=>{
 const e=boot({initialized:true});e.click('/articles/private-SECRET.html');e.click('https://example.com/',{goal:'SECRET'});
 e.click('#booking',{classes:'btn',trusted:false});assert.equal(e.goals().length,0);
});
test('native middle click is counted once while nonprimary click is ignored',()=>{
 const e=boot({initialized:true});e.click('/articles/'+slug+'.html',{type:'click',button:1});e.click('/articles/'+slug+'.html',{type:'auxclick',button:1});
 assert.deepEqual(e.goals().map(x=>x.goal),['article_click']);
});
test('preview and unknown private pages cannot initialize or dispatch analytics',()=>{
 for(const config of [{host:'localhost'},{pathname:'/private/SECRET'}]){const e=boot(config);e.click('#booking',{classes:'btn'});assert.equal(e.calls.length,0);assert.equal(e.scripts.length,0);}
});
test('missing or throwing analytics never prevents the native link action',()=>{
 const e=boot({initialized:true,missing:true});assert.doesNotThrow(()=>e.click('#booking',{classes:'btn'}));e.win.ym=()=>{throw Error('BLOCKED')};assert.doesNotThrow(()=>e.click('#booking',{classes:'btn'}));
});
