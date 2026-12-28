"""Entry point for the packaged desktop application and smoke checks."""
import argparse
import json
import sys
import tempfile
import multiprocessing
import platform
import traceback
from pathlib import Path


def smoke(report):
    from fabrica import run, Memory
    from cognicao31 import retrieve
    from PIL import Image
    import cv2, soundfile, numpy, tkinter
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        source = root / 'source.txt'
        source.write_text('memoria cognitiva', encoding='utf-8')
        img = root / 'image.png'
        Image.new('RGB', (8, 8), 'purple').save(img)
        db = root / 'memory.sqlite'
        result = run([source, img], db)
        assert result['fontes'] == 2, result
        m = Memory(db)
        try:
            assert retrieve(m.db, 'memoria')
        finally:
            m.close()
        window = tkinter.Tk()
        window.withdraw()
        window.update_idletasks()
        window.destroy()
    from tutorial import self_test_all
    cases = self_test_all()
    assert all(r['aprovado'] for r in cases.values()), cases
    from interface import App
    import time
    with tempfile.TemporaryDirectory() as td:
        ui = App(memory_path=Path(td) / 'real.sqlite'); ui.withdraw(); ui.update_idletasks()
        source = Path(td) / 'real.txt'; source.write_text('energia solar', encoding='utf-8')
        assert ui.current_page == 'work' and not ui.back.winfo_manager()
        ui.add([str(source)]); ui.start()
        deadline = time.monotonic() + 30
        while ui.busy and time.monotonic() < deadline:
            ui.update(); time.sleep(.02)
        assert not ui.busy and ui.result and ui.result['fontes'] == 1
        original = ui.result; selected_tab = ui.nb.select()
        ui.nav['help'].invoke(); assert ui.current_page == 'help'
        ui.back.invoke(); assert ui.current_page == 'work' and ui.result is original
        ui.nav['lab'].invoke(); assert ui.current_page == 'lab'
        ui.prepare(); ui.run_lab()
        deadline = time.monotonic() + 30
        while ui.busy and time.monotonic() < deadline:
            ui.update(); time.sleep(.02)
        assert not ui.busy and ui.lab_report and ui.lab_report['aprovado']
        ui.validate_lab(); assert ui.progress['value'] == 3
        ui.back.invoke(); assert ui.current_page == 'work'
        assert ui.result is original and ui.sources == [str(source)] and ui.nb.select() == selected_tab
        assert ui.source_count.get() == '1' and ui.analysis_count.get() == '1'
        ui.nav['lab'].invoke(); assert ui.progress['value'] == 3
        ui.back.invoke(); ui.clear(); assert ui.source_count.get() == '0'
        ui.close()
    Path(report).write_text(json.dumps({'ok': True, 'cenarios': len(cases), 'verificacoes': sum(len(r['verificacoes']) for r in cases.values()), 'interface': True, 'navegacao_e_preservacao': True, 'platform': sys.platform, 'machine':platform.machine(), 'version':'31.3.4', 'numpy': numpy.__version__, 'opencv': cv2.__version__, 'soundfile': soundfile.__version__}), encoding='utf-8')


def main():
    if len(sys.argv)==3 and sys.argv[1]=="--cain-r24-method-self-test":
        from creative_core import execute
        with tempfile.TemporaryDirectory() as d:
            a=execute("metacognicao","synthetic-qa",{"method_plan_lab":{"seed":17,"mode":"complement"}},Path(d))
            b=execute("metacognicao","synthetic-qa",{"method_plan_lab":{"seed":403,"mode":"overlap"}},Path(d))
            assert a["status"]=="structural_candidate" and b["status"]=="abstention"
            with Path(sys.argv[2]).open("x",encoding="utf8") as f:json.dump({"positive":a,"negative":b},f)
        return
    if len(sys.argv)==3 and sys.argv[1]=="--cain-self-test":
        from creative_qa import run as cain_qa
        raise SystemExit(cain_qa("metacognicao",sys.argv[2]))
    multiprocessing.freeze_support()
    parser = argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--self-test', metavar='REPORT_JSON')
    group.add_argument('--verify-install',action='store_true')
    args = parser.parse_args()
    if args.self_test:
        smoke(args.self_test)
    elif args.verify_install:
        import tkinter as tk
        from tkinter import messagebox
        report=Path.home()/'.mmc29'/'verificacao-instalacao.json'
        report.parent.mkdir(parents=True,exist_ok=True)
        report.unlink(missing_ok=True)
        smoke(report)
        root=tk.Tk();root.withdraw();messagebox.showinfo('Instalação verificada',f'Os nove cenários e a navegação passaram. Relatório: {report}');root.destroy()
    else:
        from interface import App
        App().mainloop()

if __name__ == '__main__':
    try:main()
    except Exception:
        log=Path.home()/'.mmc29'/'startup-error.log'
        try:
            log.parent.mkdir(exist_ok=True);log.write_text(traceback.format_exc(),encoding='utf-8')
        except OSError:pass
        if '--self-test' not in sys.argv:
            try:
                import tkinter as tk
                from tkinter import messagebox
                root=tk.Tk();root.withdraw();messagebox.showerror('MMC — erro de inicialização',f'Não foi possível abrir. Consulte {log}');root.destroy()
            except Exception:pass
        raise
