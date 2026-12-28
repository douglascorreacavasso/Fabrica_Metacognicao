"""Explicit optional CAIN exploration; candidates are not promoted."""
import json,os,queue,threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from creative_core import execute,example

def open_panel(parent,factory,base=None):
    if base is None:
        base=Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"CAIN-Factories"
    w=tk.Toplevel(parent); w.title("Exploração criativa • CAIN R19")
    w.geometry("850x720"); w.minsize(580,450)
    frame=ttk.Frame(w,padding=16);frame.pack(fill="both",expand=True)
    ttk.Label(frame,text="Exploração criativa • CAIN R19",font=("Segoe UI",16,"bold")).pack(anchor="w")
    ttk.Label(frame,text="Motor independente • candidato validado no motor nativo • sem promoção automática",wraplength=700).pack(anchor="w",pady=(4,10))
    line=ttk.Frame(frame);line.pack(fill="x")
    ttk.Label(line,text="Projeto (obrigatório)").pack(side="left")
    project=ttk.Entry(line);project.pack(side="left",fill="x",expand=True,padx=10)
    ttk.Label(frame,text="Dados estruturados: treinamento e validação independente quando disponíveis").pack(anchor="w",pady=(8,2))
    inp=tk.Text(frame,height=10,wrap="none",undo=True);inp.pack(fill="both",expand=True)
    def fill():
        inp.delete("1.0","end");inp.insert("1.0",json.dumps(example(factory),ensure_ascii=False,indent=2))
    def fill_method_lab():
        inp.delete("1.0","end");inp.insert("1.0",json.dumps({"method_plan_lab":{"seed":17,"mode":"complement"}},indent=2))
    status=tk.StringVar(value="Informe o projeto e dados; o exemplo é apenas um teste sintético.")
    line=ttk.Frame(frame);line.pack(fill="x",pady=8)
    ttk.Button(line,text="Exemplo sintético",command=fill).pack(side="left")
    if factory=="metacognicao":ttk.Button(line,text="Bancada R24 sintetica",command=fill_method_lab).pack(side="left")
    output=tk.Text(frame,height=12,wrap="word",state="disabled");output.pack(fill="both",expand=True)
    ttk.Label(frame,textvariable=status,wraplength=700).pack(anchor="w",pady=4)
    results=queue.Queue()
    def put(raw):
        output.configure(state="normal");output.delete("1.0","end");output.insert("1.0",raw);output.configure(state="disabled")
    def run():
        try:
            name=project.get().strip();data=json.loads(inp.get("1.0","end"))
            if not name:raise ValueError("Informe o projeto.")
        except Exception as err:
            status.set(str(err));return
        run_button.state(["disabled"]);status.set("Em execução: CAIN, receptor nativo e verificação…");put("")
        def work():
            try:results.put((True,execute(factory,name,data,base)))
            except Exception as err:results.put((False,str(err)))
        threading.Thread(target=work,name="CAIN-exploration",daemon=True).start()
        def poll():
            try:ok,r=results.get_nowait()
            except queue.Empty:w.after(100,poll);return
            put(json.dumps(r,ensure_ascii=False,indent=2) if ok else r)
            status.set(("Concluído • "+r["status"]+" • confira evidências") if ok else "Não concluído; revise os dados.")
            run_button.state(["!disabled"])
        w.after(100,poll)
    run_button=ttk.Button(line,text="Explorar automaticamente",command=run);run_button.pack(side="right")
    w.cain_controls={"project":project,"input":inp,"output":output,"run":run_button,"status":status,"fill":fill}
    return w
