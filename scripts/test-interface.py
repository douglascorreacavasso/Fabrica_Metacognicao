import json,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'app'))
from interface import App
from PIL import ImageGrab
with tempfile.TemporaryDirectory(prefix='MMC layout ') as tmp:
    p=Path(tmp);ui=App(memory_path=p/'memoria.sqlite');ui.geometry('900x650');ui.update();source=p/'ação.txt';source.write_text('texto energia solar',encoding='utf-8');ui.add([str(source)]);ui.start()
    def wait():
        deadline=time.monotonic()+30
        while ui.busy and time.monotonic()<deadline:ui.update();time.sleep(.01)
        assert not ui.busy
    wait();assert ui.result and ui.result['fontes']==1;old=ui.result;tab=ui.nb.select();checks=0
    for i in range(100):
        ui.geometry(['900x650','1024x700','1190x780'][i%3]);ui.update()
        assert ui.current_page=='work';ui.nav['help'].invoke();ui.update();assert ui.current_page=='help';ui.back.invoke();ui.update();assert ui.current_page=='work' and ui.result is old and ui.nb.select()==tab;ui.nav['lab'].invoke();ui.update();assert ui.current_page=='lab';ui.back.invoke();ui.update();assert ui.current_page=='work' and ui.sources==[str(source)]
        for b in [*ui.buttons,*ui.nav.values()]:
            assert b.winfo_rootx()+b.winfo_width()<=ui.winfo_rootx()+ui.winfo_width()+1,(b.cget('text'),ui.winfo_width(),b.winfo_rootx(),b.winfo_width())
        checks+=1
    ui.nav['lab'].invoke();ui.prepare();ui.run_lab();wait();ui.validate_lab();assert ui.progress['value']==3
    ui.run_lab();assert float(ui.progress['value'])==1 and str(ui.lab_save_b.cget('state'))=='disabled',(ui.progress['value'],ui.lab_save_b.cget('state'));wait();assert float(ui.progress['value'])==2 and str(ui.lab_save_b.cget('state'))=='disabled',(ui.progress['value'],ui.lab_save_b.cget('state'));ui.validate_lab();assert ui.progress['value']==3
    ui.back.invoke();ui.geometry('1190x780');ui.update();ui.update_idletasks();time.sleep(.15)
    if sys.platform=='linux':
        ImageGrab.grab(bbox=(ui.winfo_rootx(),ui.winfo_rooty(),ui.winfo_rootx()+ui.winfo_width(),ui.winfo_rooty()+ui.winfo_height())).save(ROOT/'docs/relatorios/mmc3133/interface-linux.png')
    ui.close()
    result={'transicoes_completas':checks,'alternancias_de_modo':checks*4,'redimensionamento':True,'reexecucao_da_aula':True,'sessao_preservada':True,'platform':sys.platform};(ROOT/'docs/relatorios/mmc3133/interface-dinamica.json').write_text(json.dumps(result,indent=2));print(result)
