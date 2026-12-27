"""Desktop MMC: direct analysis workspace, optional help and isolated training."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



import json, queue, threading, sys, tempfile, tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from fabrica import run, Memory
import cognicao31 as c31
import tutorial
from runtime_policy import safe_export, atomic_json, lab_controls

BG='#14121d'; PANEL='#201d2c'; CARD='#292536'; INK='#f5f2fa'; MUTED='#bcb4cd'; GOLD='#eac47b'; VIOLET='#b6a0e8'; GREEN='#81dfb6'; BORDER='#3b344a'
APP_ID='Douglas.Cavasso.MMC.Desktop'

def windows_identity():
    if sys.platform=='win32':
        import ctypes
        result=ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        if result != 0: return False
    return True

class App(tk.Tk):
    def __init__(self,memory_path=None):
        windows_identity();super().__init__(); janela_desktop(self);self.title('Fábrica de Metacognição | MMC 31.3');self.geometry('1190x780');self.minsize(900,650);self.configure(bg=BG)
        self.sources=[];self.q=queue.Queue();self.result=None;self.lab_report=None;self.lab_temp=None;self.lab_files=[];self.lab_key=None;self.busy=False;self.pages={};self.nav={};self.buttons=[]
        self.asset_dir=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent.parent))/'assets'
        self.icon_img=tk.PhotoImage(file=str(self.asset_dir/'logo.png'));self.iconphoto(True,self.icon_img)
        if sys.platform=='win32':
            try:self.iconbitmap(default=str(self.asset_dir/'mmc.ico'))
            except tk.TclError:pass
        self.db=Path(memory_path) if memory_path else Path.home()/'.mmc29'/'memoria.sqlite';self.db.parent.mkdir(parents=True,exist_ok=True)
        st=ttk.Style(self);st.theme_use('clam');st.configure('.',background=PANEL,foreground=INK,fieldbackground=CARD,font=('Segoe UI',10));st.configure('TButton',padding=(10,8),bordercolor=BORDER,lightcolor=BORDER,darkcolor=BORDER,background=CARD);st.map('TButton',background=[('active','#624886'),('disabled','#30263e')]);st.configure('Gold.TButton',background=GOLD,foreground=BG,font=('Segoe UI',10,'bold'));st.map('Gold.TButton',background=[('active','#ffdf94'),('disabled','#51455c')]);st.configure('TNotebook',background=BG,borderwidth=0,bordercolor=BORDER,lightcolor=BORDER,darkcolor=BORDER);st.configure('TNotebook.Tab',padding=(16,8),bordercolor=BORDER,lightcolor=BORDER,darkcolor=BORDER);st.map('TNotebook.Tab',background=[('selected',CARD),('active','#40354e')],foreground=[('selected',GOLD)]);st.configure('Treeview',rowheight=30,background=CARD,fieldbackground=CARD);st.configure('Treeview.Heading',foreground=GOLD);st.configure('TCombobox',fieldbackground=CARD,foreground=INK);st.map('TCombobox',fieldbackground=[('readonly',CARD)],foreground=[('readonly',INK)]);st.configure('TProgressbar',background=GOLD,troughcolor=CARD)
        # Two optional top-level modes; the real workspace is always the startup page.
        header=tk.Frame(self,bg=PANEL,highlightbackground=BORDER,highlightthickness=1);header.pack(fill='x',side='top')
        from PIL import Image,ImageTk
        self.brand_img=ImageTk.PhotoImage(Image.open(self.asset_dir/'logo.png').resize((44,44)))
        brand=tk.Frame(header,bg=PANEL);brand.pack(side='left',padx=18,pady=12)
        tk.Label(brand,image=self.brand_img,bg=PANEL).pack(side='left',padx=(0,12))
        title=tk.Frame(brand,bg=PANEL);title.pack(side='left')
        self.label(title,'Fábrica de Metacognição',16,INK,PANEL,True).pack(anchor='w')
        self.label(title,'MMC 31.3  /  Análise e memória local',9,MUTED,PANEL).pack(anchor='w')
        actions=tk.Frame(header,bg=PANEL);actions.pack(side='right',padx=16,pady=12)
        self.nav['help']=self.button(actions,'Como funciona',lambda:self.page('help'));self.nav['help'].pack(side='left',padx=4)
        self.nav['lab']=self.button(actions,'Modo aula',lambda:self.page('lab'));self.nav['lab'].pack(side='left',padx=4)
        self.back=self.button(actions,'← Voltar ao programa',lambda:self.page('work'),True)
        self.status=tk.StringVar(value='Pronto • Processamento local.');self.mode_status=tk.StringVar(value='PROGRAMA')
        footer=tk.Frame(self,bg=PANEL,highlightbackground=BORDER,highlightthickness=1);footer.pack(side='bottom',fill='x')
        tk.Label(footer,textvariable=self.status,bg=PANEL,fg=MUTED,anchor='w',padx=15,pady=9,font=('Segoe UI',9)).pack(side='left',fill='x',expand=True)
        tk.Label(footer,textvariable=self.mode_status,bg=PANEL,fg=GOLD,padx=16,font=('Segoe UI',9,'bold')).pack(side='right')
        self.host=tk.Frame(self,bg=BG);self.host.pack(fill='both',expand=True,padx=24,pady=12)
        for key in ('work','help','lab'):self.pages[key]=tk.Frame(self.host,bg=BG)
        self.workspace();self.help();self.lab();self.page('work');self.after(100,self.poll);self.protocol('WM_DELETE_WINDOW',self.close)
    def label(self,p,text,size=11,fg=INK,bg=BG,bold=False):return tk.Label(p,text=text,bg=bg,fg=fg,font=('Segoe UI',size,'bold' if bold else 'normal'),justify='left',anchor='w')
    def title_block(self,p,kicker,title,desc):
        self.label(p,kicker,10,GOLD,BG,True).pack(anchor='w');self.label(p,title,22,INK,BG,True).pack(anchor='w',pady=(3,4));label=self.label(p,desc,11,MUTED);label.pack(fill='x',pady=(0,13));label.bind('<Configure>',lambda e:label.configure(wraplength=max(100,e.width-4)))
    def button(self,p,text,cmd,gold=False):return ttk.Button(p,text=text,command=cmd,style='Gold.TButton' if gold else 'TButton')
    def text_box(self,p):
        box=tk.Frame(p,bg=PANEL);box.pack(fill='both',expand=True,padx=4,pady=4);s=ttk.Scrollbar(box);s.pack(side='right',fill='y');t=tk.Text(box,bg=CARD,fg=INK,insertbackground=INK,wrap='word',font=('Segoe UI',11),padx=14,pady=12,relief='flat',yscrollcommand=s.set);t.pack(fill='both',expand=True);s.configure(command=t.yview);t.configure(state='disabled');return t
    def put(self,t,content):
        t.configure(state='normal');t.delete('1.0','end');t.insert('1.0',content);t.configure(state='disabled')
    def page(self,k):
        if k not in self.pages:raise ValueError('Modo desconhecido')
        if getattr(self,'current_page',None)==k:return
        for f in self.pages.values():f.pack_forget()
        self.pages[k].pack(fill='both',expand=True)
        self.current_page=k
        for name,b in self.nav.items():b.configure(style='Gold.TButton' if name==k else 'TButton')
        if k=='work':
            self.back.pack_forget()
            for b in self.nav.values():b.pack(side='left',padx=4)
        else:
            for b in self.nav.values():b.pack_forget()
            self.back.pack(side='left',padx=4)
        self.mode_status.set({'work':'PROGRAMA','help':'GUIA OPCIONAL','lab':'AULA • MEMÓRIA ISOLADA'}[k])
    def help(self):
        p=self.pages['help'];self.title_block(p,'GUIA PARA INICIANTES','Como funciona?','Em linguagem simples, sem exigir conhecimento de programação.')
        self.button(p,'Ir para o teste guiado →',lambda:self.page('lab'),True).pack(side='bottom',anchor='e',pady=8);t=self.text_box(p);self.put(t,"O QUE É METACOGNIÇÃO?\nÉ observar o próprio processo de conhecer: de onde veio a informação, como foi analisada, se há problemas e qual método usar a seguir.\n\nPARA QUE SERVE ESTE PROGRAMA?\nImagine que uma IA recebe milhares de arquivos e guarda conhecimento. A fábrica ajuda a organizar evidências, identificar problemas, recomendar procedimentos e recuperar o que foi registrado. Ela é um laboratório separado do Nerael.\n\nCOMO FUNCIONA EM 5 ETAPAS\n1. Recebe arquivos ou uma pasta.\n2. Identifica o tipo: texto, imagem, áudio, vídeo, grafo ou SQLite.\n3. Extrai características e aponta limitações.\n4. Guarda evidências na memória local e propõe métodos de análise.\n5. Permite buscar evidências e exportar relatórios para revisão.\n\nEXEMPLO 1 — Duas cópias do mesmo arquivo\nSe duas anotações são idênticas, não devem ser tratadas como duas provas independentes. O cenário de duplicatas mostra o alerta.\n\nEXEMPLO 2 — Memória de IA com relação quebrada\nUm nó aponta para outro que não existe. O cenário de grafo encontra a aresta órfã sem corrigir silenciosamente a fonte.\n\nEXEMPLO 3 — Imagem e áudio\nA fábrica mede dimensões, cores e características do sinal. Não reconhece automaticamente objetos nem transcreve fala nesta versão.\n\nRECEITAS COGNITIVAS\nSão planos de operações para chegar a um objetivo; atualmente são planos simbólicos, não execução autônoma de todos os passos.\n\nTESTE VOCÊ MESMO\nClique em Modo aula no topo, escolha um cenário, gere dados fictícios, execute o motor e compare o que foi observado com os critérios. Exporte seu relatório e anote problemas. A memória do laboratório é isolada da memória pessoal.\n\nLIMITES\nNão altera o grafo original, não interpreta completamente o significado da mídia, não substitui validação humana e não integra diretamente o Nerael.")
    def lab(self):
        p=self.pages['lab'];self.title_block(p,'LABORATÓRIO  /  BETA TESTER','Teste guiado passo a passo','Use cenários fictícios e confira os resultados do motor real.')
        bar=tk.Frame(p,bg=PANEL);bar.pack(fill='x');self.lab_choice=tk.StringVar(value=next(iter(tutorial.SCENARIOS.values()))[0]);self.combo=ttk.Combobox(bar,textvariable=self.lab_choice,values=[v[0] for v in tutorial.SCENARIOS.values()],state='readonly');self.combo.pack(fill='x',padx=12,pady=(10,5));self.combo.bind('<<ComboboxSelected>>',lambda e:self.lab_select());self.lab_hint=tk.Label(bar,text='',bg=PANEL,fg=MUTED,justify='left',anchor='w',wraplength=540,padx=12,pady=5);self.lab_hint.pack(fill='x');self.lab_step=tk.StringVar();tk.Label(bar,textvariable=self.lab_step,bg=PANEL,fg=GOLD,anchor='w',padx=12,pady=6,font=('Segoe UI',10,'bold')).pack(fill='x');self.progress=ttk.Progressbar(bar,maximum=3);self.progress.pack(fill='x',padx=12,pady=(0,8))
        row=tk.Frame(p,bg=BG);row.pack(fill='x',pady=8);self.prepare_b=self.button(row,'1. Gerar arquivos',self.prepare,True);self.prepare_b.grid(row=0,column=0,sticky='ew',padx=3,pady=2);self.run_b=self.button(row,'2. Executar teste',self.run_lab);self.run_b.grid(row=0,column=1,sticky='ew',padx=3,pady=2);self.check_b=self.button(row,'3. Validar resultado',self.validate_lab);self.check_b.grid(row=1,column=0,sticky='ew',padx=3,pady=2);self.lab_save_b=self.button(row,'Exportar',self.save_lab);self.lab_save_b.grid(row=1,column=1,sticky='ew',padx=3,pady=2);row.columnconfigure((0,1),weight=1)
        note=tk.Frame(p,bg=PANEL);note.pack(side='bottom',fill='x',pady=(4,0));self.label(note,'Observação do beta tester (opcional):',10,GOLD,PANEL).pack(anchor='w',padx=8,pady=3);self.lab_note=tk.StringVar();ttk.Entry(note,textvariable=self.lab_note).pack(fill='x',padx=8,pady=(0,7));self.lab_text=self.text_box(p);self.lab_select()
    def lab_select(self):
        if self.busy:return
        if self.lab_temp:self.lab_temp.cleanup();self.lab_temp=None
        self.lab_key=next(k for k,v in tutorial.SCENARIOS.items() if v[0]==self.lab_choice.get());self.lab_files=[];self.lab_report=None;self.lab_note.set('');self.lab_hint.configure(text=tutorial.SCENARIOS[self.lab_key][1]);self.lab_step.set('ETAPA 1 DE 3 · Gere os arquivos fictícios.');self.progress['value']=0;self.prepare_b.configure(state='normal');self.run_b.configure(state='disabled');self.check_b.configure(state='disabled');self.lab_save_b.configure(state='disabled');self.put(self.lab_text,'O QUE DEVE ACONTECER\n'+tutorial.SCENARIOS[self.lab_key][2]+'\n\nClique em Gerar arquivos. Nenhum dado real será necessário.')
    def prepare(self):
        if self.busy:return
        self.lab_select()
        try:
            self.lab_temp=tempfile.TemporaryDirectory(prefix='mmc-beta-');self.lab_files=tutorial.generate(self.lab_key,Path(self.lab_temp.name)/'fontes');self.lab_step.set('ETAPA 2 DE 3 · Execute o motor real.');self.progress['value']=1;self.run_b.configure(state='normal');self.put(self.lab_text,'ARQUIVOS GERADOS\n'+'\n'.join(f'• {f.name} ({f.stat().st_size} bytes)' for f in self.lab_files)+'\n\nClique em Executar teste. Os arquivos serão analisados e guardados em uma memória temporária.')
        except Exception as e:messagebox.showerror('Não foi possível gerar cenário',str(e))
    def run_lab(self):
        if self.busy or not self.lab_files:return
        k=self.lab_key;files=list(self.lab_files);db=Path(self.lab_temp.name)/'laboratorio.sqlite';self.lab_report=None;self.progress['value']=1;self.set_busy(True);self.lab_step.set('Executando análise real…');self.put(self.lab_text,'Executando motor local. Os resultados aparecerão aqui.')
        def job():
            try:self.q.put(('lab',True,tutorial.execute(k,files,db)))
            except Exception as e:self.q.put(('lab',False,str(e)))
        threading.Thread(target=job,daemon=True).start()
    def validate_lab(self):
        r=self.lab_report
        if self.busy or not r:return
        self.lab_step.set('ETAPA 3 DE 3 · '+('APROVADO' if r['aprovado'] else 'REPROVADO — revise os critérios'));self.progress['value']=3
        lines=[r['titulo'],'RESULTADO: '+('APROVADO' if r['aprovado'] else 'REPROVADO'),'Esperado: '+r['esperado'],'']
        for c in r['verificacoes']:lines.append(('PASSOU' if c['aprovado'] else 'FALHOU')+' — '+c['teste']+'\nObservado: '+json.dumps(c['observado'],ensure_ascii=False)[:1500]+'\n')
        lines+=['Agora registre sua observação e exporte o relatório para o desenvolvedor.','A aprovação é deste cenário, não de todo o programa.'];self.put(self.lab_text,'\n'.join(lines));self.lab_save_b.configure(state='normal')
    def save_lab(self):
        if lab_controls(self.busy,self.lab_files,self.lab_report,self.progress['value'])['export']:self.write({**self.lab_report,'observacao_beta':self.lab_note.get()})
    def workspace(self):
        p=self.pages['work'];self.title_block(p,'AMBIENTE DE TRABALHO  /  MMC','Análise de dados e memória','Investigue arquivos, grafos e bancos locais. Consulte evidências, métodos e conhecimentos registrados.')
        summary=tk.Frame(p,bg=BG);summary.pack(fill='x',pady=(0,8));summary.columnconfigure((0,1,2),weight=1,uniform='metrics')
        self.source_count=tk.StringVar(value='0');self.analysis_count=tk.StringVar(value='—');self.alert_count=tk.StringVar(value='—')
        for i,(caption,var,desc) in enumerate([('FONTES SELECIONADAS',self.source_count,'Arquivos ou pastas'),('CONTEÚDOS ÚNICOS',self.analysis_count,'Última análise'),('APONTAMENTOS',self.alert_count,'Última análise')]):
            tile=tk.Frame(summary,bg=PANEL,highlightbackground=BORDER,highlightthickness=1);tile.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 5,0 if i==2 else 5))
            self.label(tile,caption,9,MUTED,PANEL,True).pack(anchor='w',padx=13,pady=(5,0))
            tk.Label(tile,textvariable=var,bg=PANEL,fg=GOLD,font=('Segoe UI',19,'bold'),anchor='w').pack(fill='x',padx=13)
            self.label(tile,desc,9,MUTED,PANEL).pack(anchor='w',padx=13,pady=(0,5))
        controls=tk.Frame(p,bg=PANEL,highlightbackground=BORDER,highlightthickness=1);controls.pack(fill='x')
        self.label(controls,'FONTES E EXECUÇÃO  ·  EXPORTAÇÃO',9,MUTED,PANEL,True).grid(row=0,column=0,columnspan=3,sticky='w',padx=10,pady=(6,0))
        for i,(label,cmd) in enumerate([('Adicionar arquivos',self.files),('Adicionar pasta',self.folder),('Limpar seleção',self.clear),('Analisar',self.start),('Exportar relatório',self.save),('Exportar memória',self.export)]):
            b=self.button(controls,label,cmd,i==3);b.grid(row=1+i//3,column=i%3,sticky='ew',padx=6,pady=4);controls.columnconfigure(i%3,weight=1,uniform='commands');self.buttons.append(b)
        self.nb=ttk.Notebook(p);self.nb.pack(fill='both',expand=True,pady=10);f=ttk.Frame(self.nb);self.nb.add(f,text='Fontes');self.label(f,'Arquivos e pastas a processar',11,INK,PANEL,True).pack(anchor='w',padx=12,pady=(10,2));self.label(f,'Adicione fontes usando os comandos acima e clique em Analisar.',10,MUTED,PANEL).pack(anchor='w',padx=12,pady=(0,5));scroll=ttk.Scrollbar(f);scroll.pack(side='right',fill='y');self.list=tk.Listbox(f,bg=CARD,fg=INK,selectbackground='#73559b',yscrollcommand=scroll.set,relief='flat',highlightthickness=0,font=('Segoe UI',10),activestyle='none');self.list.pack(fill='both',expand=True,padx=8,pady=8);scroll.configure(command=self.list.yview)
        f=ttk.Frame(self.nb);self.diagnosis_tab=f;self.nb.add(f,text='Diagnóstico');self.tree=ttk.Treeview(f,columns=('modal','estado','bytes'),show='tree headings');
        for k,title,w in [('#0','Fonte',205),('modal','Modalidade',95),('estado','Estado',115),('bytes','Bytes',75)]:self.tree.heading(k,text=title);self.tree.column(k,width=w,minwidth=50)
        s=ttk.Scrollbar(f,command=self.tree.yview);s.pack(side='right',fill='y');self.tree.configure(yscrollcommand=s.set);self.tree.pack(fill='both',expand=True,padx=8,pady=8)
        f=ttk.Frame(self.nb);self.nb.add(f,text='Evidências');self.text=self.text_box(f);f=ttk.Frame(self.nb);self.nb.add(f,text='Receitas');self.evo_text=self.text_box(f);f=ttk.Frame(self.nb);self.mem_tab=f;self.nb.add(f,text='Memória');bar=ttk.Frame(f);bar.pack(fill='x',padx=8,pady=8);self.query=tk.StringVar();ttk.Entry(bar,textvariable=self.query).pack(side='left',fill='x',expand=True);self.search_b=self.button(bar,'Buscar evidências',self.search);self.search_b.pack(side='left',padx=4);self.mem_text=self.text_box(f)
    def set_busy(self,busy):
        self.busy=busy
        for b in self.buttons+[self.search_b,self.prepare_b]:b.configure(state='disabled' if busy else 'normal')
        state=lab_controls(busy,self.lab_files,self.lab_report,self.progress['value'])
        self.combo.configure(state='disabled' if busy else 'readonly')
        for b,k in [(self.prepare_b,'prepare'),(self.run_b,'run'),(self.check_b,'validate'),(self.lab_save_b,'export')]:b.configure(state='normal' if state[k] else 'disabled')
    def show_memory(self,data):self.put(self.mem_text,json.dumps(data,ensure_ascii=False,indent=2))
    def search(self):
        try:
            m=Memory(self.db)
            try:self.show_memory(c31.retrieve(m.db,self.query.get()))
            finally:m.close()
        except Exception as exc:messagebox.showerror('Busca',str(exc))
    def add(self,paths):
        if self.busy:return
        for p in paths:
            if p and p not in self.sources:self.sources.append(p);self.list.insert('end',p)
        self.source_count.set(str(len(self.sources)));self.nb.select(0)
    def files(self):self.add(filedialog.askopenfilenames())
    def folder(self):self.add([filedialog.askdirectory()])
    def clear(self):
        if self.busy:return
        self.sources.clear();self.list.delete(0,'end');self.source_count.set('0')
    def start(self):
        if self.busy:return
        if not self.sources:messagebox.showinfo('Fontes','Selecione arquivos ou pasta.');return
        paths=list(self.sources);self.status.set('Analisando localmente…');self.set_busy(True)
        def job():
            try:self.q.put(('work',True,run(paths,self.db)))
            except Exception as e:self.q.put(('work',False,str(e)))
        threading.Thread(target=job,daemon=True).start()
    def poll(self):
        try:
            kind,ok,r=self.q.get_nowait();self.set_busy(False)
            if kind=='lab':
                if ok:
                    self.lab_report=r;self.check_b.configure(state='normal');self.progress['value']=2;self.lab_step.set('ETAPA 3 DE 3 · Compare o resultado com o esperado.');d=r['relatorio_motor'];self.put(self.lab_text,f"ANÁLISE CONCLUÍDA\nFontes: {d['fontes']}\nConteúdos únicos: {d['conteudos_unicos']}\nModalidades: {d['modalidades']}\nAlertas: {len(d['diagnosticos'])}\n\nClique em Validar resultado para ver cada critério.")
                else:self.lab_step.set('Falha de execução');self.put(self.lab_text,r)
            elif ok:
                self.result=r;self.analysis_count.set(str(r['conteudos_unicos']));self.alert_count.set(str(len(r['diagnosticos'])));self.show_memory(r.get('metacognicao_v31',{}));self.put(self.evo_text,json.dumps(r.get('metacognicao_v30',{}),ensure_ascii=False,indent=2));self.tree.delete(*self.tree.get_children())
                for x in r['observacoes']:self.tree.insert('','end',text=x['nome'],values=(x['modalidade'],x['estado'],x['bytes']))
                self.put(self.text,json.dumps(r,ensure_ascii=False,indent=2));self.nb.select(self.diagnosis_tab);self.status.set(f"{r['fontes']} fontes • {r['conteudos_unicos']} conteúdos únicos • {len(r['diagnosticos'])} apontamentos")
            else:self.status.set('Falha na análise');messagebox.showerror('Erro',r)
        except queue.Empty:pass
        except Exception as e:
            self.set_busy(False);self.status.set('Falha ao apresentar resultado');messagebox.showerror('Erro',str(e))
        finally:self.after(100,self.poll)
    def write(self,data):
        dest=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('JSON','*.json')]);
        if dest:
            try:
                if not safe_export(dest,self.db,self.sources+self.lab_files):raise ValueError('Escolha um destino fora das fontes e da base de memória.')
                atomic_json(dest,data);self.status.set('Relatório exportado com sucesso.')
            except (OSError,ValueError,TypeError) as e:messagebox.showerror('Erro',str(e))
    def save(self):
        if self.result is not None:self.write(self.result)
        else:messagebox.showinfo('Relatório','Faça uma análise primeiro.')
    def export(self):
        try:
            m=Memory(self.db)
            try:self.write(m.export())
            finally:m.close()
        except Exception as e:messagebox.showerror('Exportação',str(e))
    def close(self):
        if self.busy:messagebox.showinfo('Processamento','Aguarde a operação local terminar antes de fechar.');return
        if self.lab_temp:self.lab_temp.cleanup()
        self.destroy()
if __name__=='__main__':App().mainloop()
