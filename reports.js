/* Official report pilot. No fabricated observations or lift counts. */
const reportLinks={
 'Breckenridge':['https://www.breckenridge.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx','https://www.breckenridge.com/the-mountain/mountain-conditions/terrain-and-lift-status'],
 'Keystone':['https://www.keystoneresort.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx','https://www.keystoneresort.com/the-mountain/mountain-conditions/terrain-and-lift-status'],
 'Vail':['https://www.vail.com/the-mountain/mountain-conditions/snow-and-weather-report','https://www.vail.com/the-mountain/mountain-conditions/terrain-and-lift-status'],
 'Beaver Creek':['https://www.beavercreek.com/the-mountain/mountain-conditions/snow-and-weather-report.aspx','https://www.beavercreek.com/the-mountain/mountain-conditions/terrain-and-lift-status'],
 'Crested Butte':['https://www.skicb.com/the-mountain/mountain-conditions/weather-report.aspx'],
 'Copper Mountain':['https://www.coppercolorado.com/','https://www.coppercolorado.com/the-mountain/trail-lift-info/winter-trail-report/'],
 'Monarch Mountain':['https://skimonarch.com/conditions/','https://skimonarch.com/conditions/terrain/'],
 'Loveland':['https://skiloveland.com/snow-report/','https://skiloveland.com/trail-lift-report/'],
 'Wolf Creek':['https://wolfcreekski.com/wcs-snow-report/','https://wolfcreekski.com/wcs-snow-report/'],
 'Arapahoe Basin':['https://www.arapahoebasin.com/'],
 'Winter Park':['https://www.winterparkresort.com/the-mountain','https://www.winterparkresort.com/the-mountain/hours-of-operation'],
 'Steamboat':['https://www.steamboat.com/blog/~/~/~/~/link.aspx?_id=6703B3FD50CA49729728333BA8E23D75&_z=z','https://www.steamboat.com/the-mountain/hours-and-operations']
};
const reportIds={'Copper Mountain':'copper','Monarch Mountain':'monarch','Loveland':'loveland','Wolf Creek':'wolf-creek'};
const cameraLinks={
 'Copper Mountain':'https://www.coppercolorado.com/the-mountain/webcams/',
 'Breckenridge':'https://www.breckenridge.com/the-mountain/mountain-conditions/mountain-cams',
 'Keystone':'https://www.keystoneresort.com/the-mountain/mountain-conditions/mountain-cams.aspx',
 'Vail':'https://www.vail.com/the-mountain/mountain-conditions/mountain-cams.aspx',
 'Arapahoe Basin':'https://www.arapahoebasin.com/mountain-cams/',
 'Loveland':'https://skiloveland.com/webcams/',
 'Wolf Creek':'https://wolfcreekski.com/wcs-snow-report/',
 'Steamboat':'https://www.steamboat.com/the-mountain/live-cams',
 'Winter Park':'https://www.winterparkresort.com/the-mountain/mountain-cams'
};
const reports=new Map();
const reportFields=[['overnight','Overnight'],['snow24','24 hours'],['snow48','48 hours'],['snow72','72 hours'],['snow7','7 days'],['base','Base depth'],['midway','Mid-mountain depth'],['summit','Summit depth'],['season','Season total']];
function reportLink(label,url){const a=node('a',label,'source');a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a}
function reportAge(published){ // calendar date only: no invented timezone or precise age
 const m=/^(\d{4}-\d{2}-\d{2})/.exec(published||'');if(!m)return 'Report date unknown';
 const today=mountainDay(0);return m[1]===today?'Dated today':m[1]<today?'Earlier report · verify before relying on it':'Unexpected future date · verify with resort';
}
function reportState(name){if(!reports.has(name))reports.set(name,{data:null,error:'',pending:null,at:0});return reports.get(name)}
function fetchOfficial(name,force=false){
 const r=reportState(name);if(r.pending||(!force&&Date.now()-r.at<(r.error?60000:900000)))return;
 r.at=Date.now();r.error='';r.pending=fetch('/api/resort-report?resort='+encodeURIComponent(reportIds[name]),{cache:'no-store',signal:AbortSignal.timeout(25000)}).then(async response=>{
  const d=await response.json();if(!response.ok||d.error)throw Error(d.reason||'HTTP '+response.status);
  if(!d.published||!d.retrieved)throw Error('Report timestamp missing');r.data=d;
 }).catch(e=>{r.error=e.message;r.data=null}).finally(()=>{r.pending=null;document.querySelectorAll('[data-report-mountain]').forEach(el=>{if(el.dataset.reportMountain===name)renderOfficial(el,name)})});
}
function renderOfficial(box,name,force=false){
 if(!box)return;box.dataset.reportMountain=name;box.replaceChildren(node('h2','Resort snow & terrain report · '+name,'subhead'));
 const links=reportLinks[name],id=reportIds[name];
 if(id&&!window.FC_HOSTED){
  const r=reportState(name);fetchOfficial(name,force);
  box.append(node('p','Official resort observations · separate from the weather forecast','note'));
  if(r.data){
   const d=r.data,grid=node('div',undefined,'forecaststrip');
   const add=(label,value)=>{const col=node('div');col.append(node('small',label),node('b',value));grid.append(col)};
   for(const [key,label] of reportFields)if(typeof d[key]==='number'&&Number.isFinite(d[key]))add(label,d[key]+'″');
   for(const [key,label] of [['lifts','Reported open lifts'],['trails','Reported open trails']])if(typeof d[key+'_open']==='number')add(label,d[key+'_open']+(typeof d[key+'_total']==='number'?' / '+d[key+'_total']:''));
   if(typeof d.terrain_pct==='number')add('Reported terrain open',d.terrain_pct+'%');
   box.append(grid,node('p',reportAge(d.published)+' · Resort published: '+d.published+' (source clock). Retrieved: '+new Date(d.retrieved).toLocaleString()+'.','note'));
   if(id==='copper')box.append(node('p','Automated lift and trail counts not connected for Copper.','note'));
   else box.append(node('p','Published operating figures may differ from real-time lift status. Missing figures are omitted.','note'));
  }else box.append(node('p',r.error?'Official report unavailable: '+r.error:'Loading resort report…','note'));
  const refresh=node('button',r.pending?'Refreshing…':'Refresh resort report','outline');refresh.type='button';refresh.disabled=!!r.pending;refresh.onclick=()=>{renderOfficial(box,name,true)};box.append(refresh);
  box.append(node('p','Reports may be cached for up to 15 minutes. Verify with the resort before leaving.','note'));
 }else box.append(node('p',window.FC_HOSTED?'Automated reports are paused in this hosted preview. See the resort’s own report for measured snowfall, lifts and trails.':'See the resort’s own report for measured snowfall, lifts and trails. Automatic measurements are not available for this mountain.','note'));
 if(links){box.append(reportLink('Official snow / mountain report ↗',links[0]));if(links[1]&&links[1]!==links[0])box.append(reportLink('Official lift & trail information ↗',links[1]))}
 else box.append(reportLink('Colorado Ski Country resort directory (member areas) ↗','https://www.coloradoski.com/resorts/'));
 if(cameraLinks[name])box.append(reportLink('Mountain webcams ↗',cameraLinks[name]));
}
