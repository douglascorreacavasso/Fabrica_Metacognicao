#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
mode=${1:-run}
if [ "$#" -gt 0 ]; then shift; fi
case "$mode" in run|install|verify) ;; *) echo 'Invalid mode' >&2; exit 2;; esac
for python in "${MMC_PYTHON:-}" /opt/homebrew/bin/python3.12 /usr/local/bin/python3.12 python3.12 python3.13 python3.14 python3.11 python3 python; do
  [ -n "$python" ] || continue
  command -v "$python" >/dev/null 2>&1 || continue
  if [ "$mode" = run ]; then
    exe=$("$python" app/install_recovery.py --target .venv-runtime) || continue
    exec "$exe" app/launcher.py "$@"
  else
    exe=$("$python" app/install_recovery.py --target .venv-runtime --smoke) || continue
    printf 'Instalacao e nove cenarios verificados: %s\n' "$exe"
    exit 0
  fi
done
echo 'Nenhuma rota de instalacao funcionou. Consulte logs/recovery-*.json e docs/PROTOCOLO_INSTALACAO.md. Use pacote nativo, ou instale Python 3.12 com Tk e venv pelo gerenciador do sistema.' >&2
exit 1
