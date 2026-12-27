"""Windows-friendly launcher: python launcher.py start|stop|setup  (stdlib only until the server starts)."""
import hashlib, logging, os, socket, subprocess, sys, threading, time, urllib.request, venv, webbrowser
from pathlib import Path

ROOT=Path(__file__).resolve().parent
RUN,LOGS,VENV=ROOT/".run",ROOT/"logs",ROOT/".venv"
PORT_FILE,STOP_FILE,STAMP=RUN/"port",RUN/"stop",VENV/".installed"
VPY=VENV/("Scripts/python.exe" if os.name=="nt" else "bin/python")

class Problem(Exception): pass

def lock():
    """Exclusive per-folder lock. The OS releases it when the process ends, so it never goes stale."""
    f=open(RUN/"lock","a+")
    try:
        if os.name=="nt":
            import msvcrt; f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl; fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError: f.close(); return None
    return f

def get(port):
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never send localhost to a proxy
    with opener.open(f"http://127.0.0.1:{port}/api/cities",timeout=2) as r: return r.status==200

def logged(cmd):
    with open(LOGS/"setup.log","a",encoding="utf-8") as log:
        p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace")
        for line in p.stdout: print(line,end=""); log.write(line)
    return p.wait()

def setup(force=False):
    if sys.version_info[:2]!=(3,12) or sys.maxsize<2**32: raise Problem("64-bit Python 3.12 is required.")
    works=VPY.exists() and subprocess.run([str(VPY),"-c","import sys,pip;sys.exit(sys.version_info[:2]!=(3,12))"],capture_output=True).returncode==0
    if not works:
        print("Creating the private Python environment (.venv)...")
        venv.EnvBuilder(with_pip=True,clear=VENV.exists()).create(VENV)
    wanted=hashlib.sha256((ROOT/"requirements.txt").read_bytes()+(ROOT/"constraints.txt").read_bytes()).hexdigest()
    ready=(STAMP.exists() and STAMP.read_text()==wanted and
           subprocess.run([str(VPY),"-c","import fastapi,uvicorn,numpy;from ortools.constraint_solver import pywrapcp"],capture_output=True).returncode==0)
    if ready and not force: return
    print("Installing components. The first time needs internet and can take several minutes.")
    STAMP.unlink(missing_ok=True)
    if logged([str(VPY),"-m","pip","install","--disable-pip-version-check","-r",str(ROOT/"requirements.txt"),"-c",str(ROOT/"constraints.txt")]):
        raise Problem("Installation failed. Check your internet connection, then run SETUP.bat again. Details: logs/setup.log")
    STAMP.write_text(wanted)

def open_app(port):
    url=f"http://127.0.0.1:{port}"
    if not webbrowser.open(url): print("Open this address in your browser:",url)

def serve():
    """Runs inside .venv. Shuts down cleanly when STOP.bat creates the stop file."""
    import uvicorn
    logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(LOGS/"server.log",encoding="utf-8"),logging.StreamHandler()])
    for port in range(8000,8011):
        with socket.socket() as probe:
            probe.settimeout(0.3)
            if probe.connect_ex(("127.0.0.1",port))==0: continue  # something already answers here
        sock=socket.socket()
        if os.name=="nt": sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        else: sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        try: sock.bind(("127.0.0.1",port)); break
        except OSError: sock.close()
    else: raise Problem("Ports 8000 to 8010 are all in use. Close other programs and try again.")
    from main import app
    server=uvicorn.Server(uvicorn.Config(app,log_config=None,access_log=False,timeout_graceful_shutdown=3))
    def watch():
        announced,began=False,time.time()
        while not server.should_exit:
            if STOP_FILE.exists(): server.should_exit=True
            elif not announced and server.started:
                try:
                    if get(port):
                        PORT_FILE.write_text(str(port)); announced=True
                        print(f"\nREADY at http://127.0.0.1:{port}\nKeep this window open. To stop: close it or double-click STOP.bat.\n")
                        open_app(port)
                except OSError: pass
            if not announced and time.time()-began>60:
                logging.error("The server did not become ready within 60 seconds."); server.should_exit=True
            time.sleep(0.2)
    threading.Thread(target=watch,daemon=True).start()
    server.run(sockets=[sock])

def start():
    held=lock()
    if not held:
        print("The application is already running or starting. Opening it...")
        for _ in range(600):
            try:
                port=int(PORT_FILE.read_text())
                if get(port): return open_app(port)
            except (OSError,ValueError): pass
            time.sleep(1)
        raise Problem("The other window is not responding. Run STOP.bat, then START.bat.")
    PORT_FILE.unlink(missing_ok=True); STOP_FILE.unlink(missing_ok=True)
    if not (ROOT/"frontend/dist/index.html").exists(): raise Problem("The built interface is missing. Extract the ZIP again.")
    setup()
    if STOP_FILE.exists(): return
    print("Starting the server...")
    child=subprocess.Popen([str(VPY),str(ROOT/"launcher.py"),"serve"],cwd=ROOT)
    try: code=child.wait()
    except KeyboardInterrupt: code=child.wait(); return
    finally: PORT_FILE.unlink(missing_ok=True)
    if code: raise Problem("The server stopped with an error. See logs/server.log")

def stop():
    held=lock()
    if held: print("The application is not running."); return
    STOP_FILE.write_text("stop")
    for _ in range(100):
        time.sleep(0.2)
        held=lock()
        if held: STOP_FILE.unlink(missing_ok=True); print("The application has stopped."); return
    raise Problem("It has not stopped yet (it may still be installing). Close the START window.")

def repair():
    held=lock()
    if not held: raise Problem("The application is running. Run STOP.bat first.")
    setup(force=True); print("\nSetup succeeded. Double-click START.bat to begin.")

if __name__=="__main__":
    os.chdir(ROOT); RUN.mkdir(exist_ok=True); LOGS.mkdir(exist_ok=True)
    command=(sys.argv[1:] or ["start"])[0]
    try: {"start":start,"stop":stop,"setup":repair,"serve":serve}[command]()
    except Exception as e:
        with open(LOGS/"launcher.log","a",encoding="utf-8") as log:
            import traceback; log.write(time.ctime()+"\n"+traceback.format_exc())
        print("\nPROBLEM:",e if isinstance(e,Problem) else f"{e} (details in logs/launcher.log)")
        sys.exit(1)
