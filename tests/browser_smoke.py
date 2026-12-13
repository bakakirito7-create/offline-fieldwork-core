"""Optional integration smoke test, using only synthetic data. Requires Playwright Chromium."""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from zipfile import ZipFile
import json
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]

def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True); thread.start()
    url = f'http://127.0.0.1:{server.server_port}/'
    try:
        with TemporaryDirectory() as tmp, sync_playwright() as pw:
            browser = pw.chromium.launch()
            context = browser.new_context(accept_downloads=True, geolocation={'latitude': 1.0, 'longitude': 2.0}, permissions=['geolocation'], viewport={'width': 390, 'height': 844})
            page = context.new_page(); errors = []; page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('dialog', lambda dialog: dialog.accept())
            page.goto(url); expect(page.locator('#global')).to_contain_text('Siap digunakan', timeout=10000)
            expect(page.locator('#offlineStatus')).to_contain_text('Cache aplikasi siap', timeout=20000)
            page.locator('#site').fill('Synthetic site'); page.locator('#context').fill('Synthetic inspection')
            # Generate a synthetic JPEG inside the browser, with no EXIF.
            data = page.evaluate("""() => {const c=document.createElement('canvas');c.width=640;c.height=480;const x=c.getContext('2d');x.fillStyle='#316040';x.fillRect(0,0,640,480);return c.toDataURL('image/jpeg').split(',')[1]}""")
            import base64
            photo = {'name':'sample.jpg','mimeType':'image/jpeg','buffer':base64.b64decode(data)}
            page.locator('#galfile').set_input_files(photo)
            expect(page.locator('#storage')).to_contain_text('1 foto aktif', timeout=15000)
            expect(page.locator('#preview')).to_be_visible()
            page.locator('#context').fill('Second inspection'); page.locator('#auto').check(); page.locator('#camfile').set_input_files(photo)
            expect(page.locator('#storage')).to_contain_text('2 foto aktif', timeout=30000)
            expect(page.locator('#gpsState')).to_contain_text('1.000000, 2.000000')
            page.reload(); expect(page.locator('#preview')).to_be_visible(timeout=15000); expect(page.locator('#storage')).to_contain_text('2 foto aktif')
            with page.expect_download() as d: page.locator('#export').click()
            jpath = Path(tmp)/'metadata.json'; d.value.save_as(jpath); doc=json.loads(jpath.read_text()); assert len(doc['records'])==2; assert {r['context'] for r in doc['records']}=={'Synthetic inspection','Second inspection'}; assert any(r['location'] and r['location']['source']=='device' for r in doc['records'])
            with page.expect_download() as d: page.locator('#batchAll').click()
            zpath=Path(tmp)/'photos.zip'; d.value.save_as(zpath)
            with ZipFile(zpath) as z: assert z.testzip() is None; assert len(json.loads(z.read('manifest.json'))['records'])==2
            # A competing tab must not open the database or allow writes.
            blocked=context.new_page(); blocked.on('pageerror', lambda error: errors.append(str(error)))
            blocked.goto(url); expect(blocked.locator('#global')).to_contain_text('Tab lain sedang aktif',timeout=10000)
            for control in ['camera','gallery','save','backup','restore','trashSelected','persist']:
                expect(blocked.locator('#'+control)).to_be_disabled()
            expect(blocked.locator('#storage')).to_contain_text('Database tidak dibuka')
            page.locator('#selectAll').click(); page.locator('#trashSelected').click(); expect(page.locator('#storage')).to_contain_text('0 foto aktif'); expect(page.locator('#trashCount')).to_contain_text('2 foto')
            page.locator('#trashCount').click(); page.locator('#trashList button').first.click(); expect(page.locator('#storage')).to_contain_text('1 foto aktif')
            with page.expect_download() as d: page.locator('#backup').click()
            backup=Path(tmp)/'backup.zip'; d.value.save_as(backup)
            with ZipFile(backup) as z: assert z.testzip() is None
            fresh=browser.new_context(accept_downloads=True); other=fresh.new_page(); other.on('dialog',lambda dialog:dialog.accept()); other.on('pageerror',lambda error:errors.append(str(error))); other.goto(url); expect(other.locator('#global')).to_contain_text('Siap digunakan')
            for _ in range(2):
                other.locator('#backupFile').set_input_files([]); other.locator('#backupFile').set_input_files(str(backup)); expect(other.locator('#global')).to_contain_text('Restore selesai',timeout=15000); expect(other.locator('#global')).to_contain_text('2 baru' if _ == 0 else '0 baru') ; expect(other.locator('#storage')).to_contain_text('1 foto aktif'); expect(other.locator('#trashCount')).to_contain_text('1 foto')
            # Rebuild a valid-CRC/SHA backup containing an undecodable JPEG.
            # A rejected restore must leave an empty target unchanged.
            invalid=browser.new_context(accept_downloads=True); empty=invalid.new_page()
            empty.on('dialog',lambda dialog:dialog.accept()); empty.on('pageerror',lambda error:errors.append(str(error)))
            empty.goto(url); expect(empty.locator('#global')).to_contain_text('Siap digunakan')
            broken=empty.evaluate("""async data=>{
                const z=await zipRead(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))]));
                const m=JSON.parse(await z.get('manifest.json').text());
                const r=m.active[0],bad=new Blob([new Uint8Array([255,216,255,217])],{type:'image/jpeg'});
                r.bytes=r.meta.bytes=bad.size;r.sha256=await sha(bad);z.set(r.path,bad);
                z.set('manifest.json',jblob(m));
                const zip=await zipWrite([...z].map(([name,blob])=>({name,blob})));
                return Array.from(new Uint8Array(await zip.arrayBuffer()));
            }""",base64.b64encode(backup.read_bytes()).decode())
            empty.locator('#backupFile').set_input_files({'name':'invalid.zip','mimeType':'application/zip','buffer':bytes(broken)})
            expect(empty.locator('#global')).to_contain_text('Gagal:',timeout=15000)
            assert empty.evaluate("""async()=> (await allMetadata()).length===0 && (await allMetadata('trash')).length===0 && !(await transaction('readonly',s=>s.get('active'),'drafts'))""")
            # Simulate an abort after a write was scheduled: no partial rows may survive.
            assert empty.evaluate("""async()=>{
                const id='12345678-1234-4123-8123-123456789abc';
                let rejected=false;
                try{await multiTx(['photos','trash','drafts'],t=>{
                    t.objectStore('photos').add({id,meta:{id},blob:new Blob(['synthetic'])});
                    t.objectStore('photos').add({id,meta:{id},blob:new Blob(['duplicate'])});
                })}catch{rejected=true}
                return rejected && (await allMetadata()).length===0 && (await allMetadata('trash')).length===0;
            }""")
            # Verify an unfinished form in an older backup does not invalidate its media.
            legacy=empty.evaluate("""async data=>{
                const z=await zipRead(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))]));
                const m=JSON.parse(await z.get('manifest.json').text());
                m.settings={...m.settings,context:''};
                z.set('manifest.json',jblob(m));
                const zip=await zipWrite([...z].map(([name,blob])=>({name,blob})));
                return Array.from(new Uint8Array(await zip.arrayBuffer()));
            }""",base64.b64encode(backup.read_bytes()).decode())
            empty.locator('#backupFile').set_input_files({'name':'legacy.zip','mimeType':'application/zip','buffer':bytes(legacy)})
            expect(empty.locator('#global')).to_contain_text('Restore selesai',timeout=15000)
            expect(empty.locator('#storage')).to_contain_text('1 foto aktif')
            expect(empty.locator('#trashCount')).to_contain_text('1 foto')
            invalid.close()
            context.set_offline(True); page.reload(); expect(page.locator('#storage')).to_contain_text('1 foto aktif',timeout=15000)
            # Transfer editing ownership only after the active page is closed.
            context.set_offline(False); page.close(); blocked.reload()
            expect(blocked.locator('#storage')).to_contain_text('1 foto aktif',timeout=15000)
            expect(blocked.locator('#trashCount')).to_contain_text('1 foto')
            expect(blocked.locator('#gallery')).to_be_enabled()
            # The guarded photo transaction must not recreate a trashed ID.
            assert blocked.evaluate("""async()=>{const t=(await allMetadata('trash'))[0];const row=await transaction('readonly',s=>s.get(t.id),'trash');try{await putActivePhoto(row);return false}catch{return (await allMetadata()).length===1&&(await allMetadata('trash')).length===1}}""")
            assert not errors, errors
            browser.close()
            print('Browser smoke PASS (synthetic files and mocked geolocation; not physical Android camera/GPS)')
    finally:
        server.shutdown(); server.server_close()

if __name__=='__main__': main()
