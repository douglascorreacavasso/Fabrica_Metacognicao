# -*- coding: utf-8 -*-
"""Versão CUDA: 10 mil comparações GPU (float32) x CPU (float64) da correlação por janela do MCR, e medida de velocidade.
Rodar com o Python que tem torch+CUDA: D:\\PROGRAMAS\\MY_AI\\ai\\Scripts\\python.exe teste_cuda.py"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / 'original_mcr' / 'MCR_META_V3_FUNCIONAL'))


def vram_livre_gb():
    out = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True)
    return int(out.stdout.split()[0]) / 1024


def main():
    try:
        import torch
    except ImportError:
        print('CUDA NÃO TESTADO: PyTorch não instalado', file=sys.stderr)
        return 2
    if not torch.cuda.is_available():
        print('CUDA NÃO TESTADO: GPU indisponível', file=sys.stderr)
        return 2
    from mcrmeta.accelerator import Accelerator
    import mcr_melhorias as MM
    deadline = time.monotonic() + 300
    while vram_livre_gb() < 1.0:
        if time.monotonic() >= deadline:
            print('CUDA NÃO TESTADO: VRAM insuficiente', file=sys.stderr)
            return 2
        time.sleep(5)
    cpu = Accelerator('cpu')
    gpu_antigo = Accelerator('cuda')
    rng = np.random.default_rng(20261111)
    pior = 0.0
    falhas = 0
    for i in range(10000):
        n = int(rng.integers(50, 3000))
        x = rng.normal(0, 1, n).cumsum() * rng.uniform(0.01, 1000) + rng.uniform(-1e4, 1e4)
        k = int(rng.integers(4, 40))
        p = x[int(rng.integers(0, n - k)):][:k] + rng.normal(0, .1, k)
        a = cpu.window_correlation(x, p)
        b = MM.correlacao_gpu32(x, p)
        d = float(np.max(np.abs(a - b))) if len(a) else 0.0
        pior = max(pior, d)
        falhas += d > 2e-3
    x = rng.normal(0, 1, 2_000_000).cumsum()
    p = x[1000:1024].copy()
    t = time.perf_counter(); cpu.window_correlation(x, p); t_cpu = time.perf_counter() - t
    MM.correlacao_gpu32(x[:10000], p); torch.cuda.synchronize()
    t = time.perf_counter(); MM.correlacao_gpu32(x, p); torch.cuda.synchronize(); t_g32 = time.perf_counter() - t
    t = time.perf_counter(); gpu_antigo.window_correlation(x, p); torch.cuda.synchronize(); t_g64 = time.perf_counter() - t
    r = {'casos': 10000, 'acima_de_0.002': falhas, 'maior_diferenca': pior, 'gpu': torch.cuda.get_device_name(0),
         'serie_2M_janela_24_s': {'cpu_float64': round(t_cpu, 3), 'gpu_float64_original': round(t_g64, 3), 'gpu_float32_v31': round(t_g32, 3)}}
    (AQUI / 'RESULTADOS').mkdir(exist_ok=True)
    (AQUI / 'RESULTADOS' / 'estresse_cuda.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False))
    return int(falhas > 0)


if __name__ == '__main__':
    sys.exit(main())