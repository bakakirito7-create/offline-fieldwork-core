function openDB(){return new Promise((resolve,reject)=>{const q=indexedDB.open(DB,3);q.onupgradeneeded=()=>{if(!q.result.objectStoreNames.contains('photos'))q.result.createObjectStore('photos',{keyPath:'id'});if(!q.result.objectStoreNames.contains('trash'))q.result.createObjectStore('trash',{keyPath:'id'});if(!q.result.objectStoreNames.contains('drafts'))q.result.createObjectStore('drafts',{keyPath:'id'});};q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error);q.onblocked=()=>reject(Error('blocked'))})}
function transaction(mode,work,store='photos'){return new Promise((resolve,reject)=>{if(!db)return reject(Error('DB unavailable'));let result;const t=db.transaction(store,mode);try{result=work(t.objectStore(store))}catch(e){t.abort();reject(e)}t.oncomplete=()=>resolve(result?.result);t.onerror=()=>reject(t.error);t.onabort=()=>reject(t.error||Error('aborted'))})}

/* Exclusive editing session. Web Locks releases the lock when the document
   is destroyed. A competing tab never opens the database. */
async function acquireEditingSession(){
  if(!navigator.locks || typeof navigator.locks.request!=='function')return 'unsupported';
  for(let attempt=0;attempt<4;attempt++){
    const result=await new Promise((resolve,reject)=>{
      navigator.locks.request(DB+':editing-session',{mode:'exclusive',ifAvailable:true},lock=>{
        if(!lock){resolve('occupied');return;}
        resolve('acquired');return new Promise(()=>{});
      }).catch(reject);
    });
    if(result==='acquired')return result;
    if(attempt<3)await new Promise(resolve=>setTimeout(resolve,200));
  }
  return 'occupied';
}
/* Reject writes to an ID already in trash in the same transaction. */
function putActivePhoto(row){return new Promise((resolve,reject)=>{
  if(!db)return reject(Error('DB unavailable'));
  const t=db.transaction(['photos','trash'],'readwrite');let conflict=null;
  t.oncomplete=()=>resolve();t.onerror=()=>reject(t.error);t.onabort=()=>reject(conflict||t.error||Error('aborted'));
  const q=t.objectStore('trash').getKey(row.id);
  q.onsuccess=()=>{if(q.result!==undefined){conflict=Error('Photo is in trash; reload before editing');t.abort();return;}t.objectStore('photos').put(row);};
});}
