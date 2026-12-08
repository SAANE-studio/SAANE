"""One canonical local SAANE preview. Obsidian remains the source of truth."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import webbrowser
from urllib.parse import urlsplit
from urllib.request import urlopen
from publish_sync import ROOT, fingerprint
from sync_batch import sync_batch

PORT = 1313
TITLE = "SAANE - Obsidian Sync and Preview"
STATE = ROOT / ".saane-preview"

def preview_url(root=ROOT):
    import re
    config=(root/"hugo.toml").read_text(encoding="utf-8-sig")
    match=re.search(r"""(?m)^baseURL\s*=\s*[\'"]([^\'"]+)""",config)
    prefix=urlsplit(match[1]).path if match else "/"
    return "http://127.0.0.1:1313/"+prefix.strip("/")+"/portofolio.html" if prefix.strip("/") else "http://127.0.0.1:1313/portofolio.html"

class WatcherLock:
    """The OS lock, never file existence or a stored PID, determines ownership."""
    def __init__(self,state=STATE):
        state.mkdir(parents=True,exist_ok=True)
        self.file=(state/"watcher.lock").open("a+b")
        if self.file.seek(0,2)==0:
            self.file.write(b"0");self.file.flush()
        self.file.seek(0)
        import msvcrt
        try:msvcrt.locking(self.file.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            self.file.close()
            raise RuntimeError("already running")
    def close(self):
        self.file.close()

def occupied(port=PORT):
    with socket.socket() as probe:
        return probe.connect_ex(("127.0.0.1",port))==0

def read_status():
    try:return json.loads((STATE/"runtime.json").read_text(encoding="utf-8"))
    except (OSError,ValueError):return {}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--once",action="store_true")
    group.add_argument("--stop",action="store_true")
    group.add_argument("--status",action="store_true")
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    url=preview_url()
    try:lock=WatcherLock()
    except RuntimeError:
        status=read_status()
        print("SAANE SUDAH BERJALAN. Tidak membuat watcher/server kedua.",flush=True)
        print("Terminal: "+status.get("terminal",TITLE)+" | PID "+str(status.get("watcher_pid","unknown")),flush=True)
        print("Preview: "+url,flush=True)
        print("Log: "+str(STATE/"autosync.log"),flush=True)
        print("Sync: "+status.get('sync_status','unknown; see log'),flush=True)
        if args.stop:
            (STATE/"stop.request").write_text("stop",encoding="utf-8")
            print("Permintaan berhenti dikirim. Tunggu terminal utama selesai.",flush=True)
        elif not args.no_browser and not args.once and not args.status:webbrowser.open(url)
        return 0 if args.stop or args.status else 2
    if args.stop or args.status:
        print("SAANE tidak sedang berjalan.",flush=True);lock.close();return 0
    server=None
    log=None
    try:
        if args.once:
            result=sync_batch(report=lambda message:print(message,flush=True))
            return 1 if result['errors'] else 0
        if occupied():
            raise RuntimeError("Port 1313 dipakai proses lain. SAANE tidak akan memakai atau menghentikannya secara otomatis. Tutup server lama yang benar lalu jalankan lagi.")
        stop=STATE/"stop.request"
        if stop.exists():stop.unlink()  # owned control marker, never the OS lock
        log=(STATE/"autosync.log").open("a",encoding="utf-8")
        def report(message):
            line=time.strftime("%Y-%m-%d %H:%M:%S")+" "+message
            print(line,flush=True);log.write(line+"\n");log.flush()
        report("Obsidian -> Autosync -> Hugo. Projects + Research. Preview draft aktif; publish:false tetap tersembunyi.")
        report("Properties: publish: true + website_section: research atau projects.")
        report("Preview: "+url)
        report("Ctrl+C di terminal ini, atau python scripts/preview_saane.py --stop untuk berhenti.")
        try:
            initial=fingerprint()
            result=sync_batch(report=report)
            sync_status='PARTIAL' if result['errors'] else 'OK'
            last=initial  # A save immediately after sync must remain pending.
        except Exception as error:
            report("SYNC ERROR (hasil sebelumnya dipertahankan): "+str(error));last=None;sync_status='ERROR'
        hugo_log=(STATE/"hugo.log").open("a",encoding="utf-8")
        server=subprocess.Popen(["hugo","server","--source",str(ROOT),"--bind","127.0.0.1","--port",str(PORT),
                                 "--buildDrafts","--renderToMemory","--disableFastRender","--cleanDestinationDir"],
                                 cwd=ROOT,stdout=hugo_log,stderr=subprocess.STDOUT)
        hugo_log.close()
        (STATE/"runtime.json").write_text(json.dumps({"watcher_pid":os.getpid(),"hugo_pid":server.pid,
            "url":url,"sync_status":sync_status,"terminal":("Background; lihat autosync.log atau gunakan --stop" if os.environ.get("SAANE_BACKGROUND")=="1" else TITLE),"started":time.strftime("%Y-%m-%d %H:%M:%S")},indent=2),encoding="utf-8")
        opened=args.no_browser;ready=False;observed=None;stable=time.monotonic();last_error=None
        retry_at=0;retry_delay=2
        while not stop.exists():
            if server.poll() is not None:raise RuntimeError("Hugo berhenti. Periksa "+str(STATE/"hugo.log"))
            if not ready or not opened:
                try:
                    with urlopen(url,timeout=1) as response:
                        if response.status==200:
                            if not ready:report("HUGO READY: "+url+" | SYNC "+sync_status+" (server tersedia tidak berarti semua note tersinkron)")
                            ready=True
                            if not opened:webbrowser.open(url);opened=True
                except OSError:pass
            try:
                current=fingerprint()
                if current!=observed:
                    observed=current;stable=time.monotonic();retry_at=0;retry_delay=2
                if current!=last and time.monotonic()-stable>=1.5 and time.monotonic()>=retry_at:
                    result=sync_batch(report=report);last=current;last_error=None;retry_delay=2;retry_at=0
                    sync_status='PARTIAL' if result['errors'] else 'OK'
            except Exception as error:
                sync_status='ERROR'
                if str(error)!=last_error:
                    report("SYNC ERROR (perbaiki sumber/manifest): "+str(error));last_error=str(error)
                retry_at=time.monotonic()+retry_delay;retry_delay=min(30,retry_delay*2)
            status=read_status()
            if status.get('sync_status')!=sync_status:
                status['sync_status']=sync_status
                staged=STATE/'runtime.next.json';staged.write_text(json.dumps(status,indent=2),encoding='utf-8')
                os.replace(staged,STATE/'runtime.json')
            time.sleep(2)
        report("Permintaan berhenti diterima.")
    except KeyboardInterrupt:
        print("\nSAANE dihentikan.",flush=True)
    except Exception as error:
        print("ERROR: "+str(error),flush=True)
        return 1
    finally:
        if server and server.poll() is None:
            server.terminate()
            try:server.wait(timeout=5)
            except subprocess.TimeoutExpired:server.kill();server.wait()
        if log:log.close()
        lock.close()
    return 0

if __name__=="__main__":
    sys.exit(main())

