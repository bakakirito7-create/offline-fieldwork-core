/* Validate untrusted backup metadata before committing to IndexedDB. */
const ID_RE=/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;
const MODES=['Field survey','Activity log'];
const textOK=(v,max=120)=>typeof v==='string'&&v.length<=max;
const dateOK=v=>typeof v==='string'&&v.length<=40&&Number.isFinite(Date.parse(v));
const hashOK=v=>typeof v==='string'&&/^[a-f0-9]{64}$/.test(v);
const imageOK=v=>['image/jpeg','image/png','image/webp','image/gif','image/bmp','image/avif','image/heic','image/heif',''].includes(v);
const posOK=p=>p===null||p===undefined||(p&&['device','exif','manual'].includes(p.source)&&Number.isFinite(p.lat)&&Math.abs(p.lat)<=90&&Number.isFinite(p.lon)&&Math.abs(p.lon)<=180&&(p.accuracy==null||(Number.isFinite(p.accuracy)&&p.accuracy>=0))&&(p.fix_at==null||dateOK(p.fix_at)));
function validIdentity(f){return !!f&&MODES.includes(f.mode)&&textOK(f.context)&&!!f.context.trim()&&textOK(f.site)&&textOK(f.area,100)&&textOK(f.block,80)&&textOK(f.point,80)&&textOK(f.activity)&&textOK(f.place)&&['0.82','0.65','0.92'].includes(f.quality);}
function validBackupRecord(r){const m=r?.meta,i=m?.identity;return !!m&&!!i&&typeof r.media_id==='string'&&ID_RE.test(r.media_id)&&m.id===r.media_id&&MODES.includes(m.mode)&&textOK(m.context)&&!!m.context.trim()&&textOK(m.place)&&['site','area','block','point','activity','region'].every(k=>textOK(i[k]))&&dateOK(m.received_at)&&posOK(m.location)&&['camera','gallery'].includes(m.source)&&[m.photo_time,m.photo_offset].every(v=>v==null||textOK(v))&&m.mime==='image/jpeg'&&Number.isInteger(r.bytes)&&r.bytes>0&&r.bytes<=ZIP_LIMIT&&m.bytes===r.bytes&&Number.isInteger(m.width)&&m.width>0&&m.width<=1440&&Number.isInteger(m.height)&&m.height>0&&m.height<=20000&&r.mime==='image/jpeg'&&hashOK(r.sha256)&&safePath(r.path);}
function validBackupDraft(d,o){const s=d?.source;return !!s&&d.id==='active'&&typeof s.id==='string'&&ID_RE.test(s.id)&&dateOK(s.received_at)&&['camera','gallery'].includes(s.from)&&validIdentity(s.fields)&&validIdentity(d.fields)&&posOK(d.selected)&&posOK(d.exif)&&[s.photo_time,s.offset].every(v=>v==null||textOK(v))&&o?.path==='draft/original.bin'&&textOK(o.name,255)&&imageOK(o.mime==='application/octet-stream'?'':o.mime)&&Number.isInteger(o.bytes)&&o.bytes>0&&o.bytes<=25*1024*1024&&hashOK(o.sha256);}
/* Recheck both stores in the same write transaction, including races with other tabs. */
function mergePending(pending,draft){return new Promise((resolve,reject)=>{const t=db.transaction(['photos','trash','drafts'],'readwrite'),a=t.objectStore('photos'),b=t.objectStore('trash'),d=t.objectStore('drafts');let failure=null;const abort=()=>{failure=Error('Database changed during restore; retry');t.abort()};t.oncomplete=resolve;t.onabort=()=>reject(failure||t.error||Error('aborted'));t.onerror=()=>reject(t.error);for(const entry of pending){const x=a.getKey(entry.row.id),y=b.getKey(entry.row.id);let count=0;const check=()=>{if(++count!==2)return;if(x.result!==undefined||y.result!==undefined){abort();return}t.objectStore(entry.store).add(entry.row)};x.onsuccess=check;y.onsuccess=check}if(draft){const q=d.getKey('active');q.onsuccess=()=>{if(q.result!==undefined){abort();return}d.add(draft)}}});}

/* Check the complete manifest topology before reading or writing any media. */
function validBackupManifest(m){
  if(!m||m.format!=='offline_fieldwork_backup'||m.version!==1||
     !Array.isArray(m.active)||!Array.isArray(m.trash)||
     m.active.length+m.trash.length>ZIP_COUNT)return false;
  // Settings are optional UI preferences, not photo data. Older exports may contain an unfinished form; restore ignores invalid settings.
  const ids=new Set(),trashIds=new Set(),paths=new Set(['manifest.json','draft/original.bin']);
  for(const [rows,isTrash] of [[m.active,false],[m.trash,true]]){
    for(const r of rows){
      if(!validBackupRecord(r)||r.media_id!==r.media_id.toLowerCase()||
         ids.has(r.media_id)||paths.has(r.path))return false;
      ids.add(r.media_id);paths.add(r.path);
      if(isTrash)trashIds.add(r.media_id);
    }
  }
  if(m.draft!=null){
    if(!validBackupDraft(m.draft,m.draft.original)||
       m.draft.source.id!==m.draft.source.id.toLowerCase()||
       trashIds.has(m.draft.source.id))return false;
  }
  return true;
}
