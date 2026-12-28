"""Isolated CAIN integration acceptance, runnable from the frozen app."""
import json,os,sys,tempfile,time,traceback
from pathlib import Path

def run(factory,report_path):
    out=Path(report_path)
    try:
        with tempfile.TemporaryDirectory(prefix="cain-factory-qa-") as d:
            base=Path(d)
            if factory=="formulas":
                os.environ["FABRICA_DATA_DIR"]=str(base/"native")
                from fabrica.server import Handler,LocalServer
                import threading,urllib.request
                s=LocalServer(("127.0.0.1",0),Handler)
                worker=threading.Thread(target=s.serve_forever,daemon=True);worker.start()
                try:
                    u="http://127.0.0.1:"+str(s.server_address[1])
                    assert b"cainExplore" in urllib.request.urlopen(u,timeout=15).read()
                    payload={"project":"frozen-proof","data":{"values":[3,3,8,8],"target":24}}
                    req=urllib.request.Request(u+"/api/cain-explore",json.dumps(payload).encode(),{"Content-Type":"application/json","Origin":u})
                    r=json.load(urllib.request.urlopen(req,timeout=45))
                finally:s.shutdown();s.server_close()
            else:
                os.environ["LOCALAPPDATA"]=str(base/"local");os.environ["FABRICA_DADOS"]=str(base/"native")
                import tkinter as tk
                old=tk.Toplevel
                class Hidden(old):
                    def __init__(self,*a,**kw):super().__init__(*a,**kw);self.withdraw()
                tk.Toplevel=Hidden
                if factory=="regras":
                    from interface import App
                    from fabrica import Banco
                    root=tk.Tk();root.withdraw();app=App(root,Banco(base/"rules.sqlite"));app.show("analise")
                elif factory=="receitas":
                    from desktop import App
                    root=tk.Tk();root.withdraw();app=App(root)
                    if not hasattr(app,"cain_btn"):app.show_oficina()
                else:
                    from interface import App
                    app=root=App(base/"meta.sqlite");root.withdraw()
                try:
                    root.update_idletasks();app.cain_btn.invoke()
                    w=next(v for v in root.winfo_children() if isinstance(v,Hidden))
                    c=w.cain_controls;c["project"].insert(0,"frozen-proof");c["fill"]();c["run"].invoke()
                    deadline=time.monotonic()+45
                    while "disabled" in c["run"].state() and time.monotonic()<deadline:
                        root.update();time.sleep(.02)
                    r=json.loads(c["output"].get("1.0","end"))
                finally:root.destroy();tk.Toplevel=old
            assert r["status"]=="candidato_verificado" and not r["automatic_promotion"]
            out.write_text(json.dumps({"ok":True,"frozen":bool(getattr(sys,"frozen",False)),"report":r},ensure_ascii=False,indent=2),encoding="utf8")
        return 0
    except Exception:
        out.write_text(json.dumps({"ok":False,"traceback":traceback.format_exc()},ensure_ascii=False,indent=2),encoding="utf8");return 1
