#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if sh app/iniciar_linux_mac.sh install; then exit 0; fi
# Package-manager provisioning is optional and only uses an existing official manager.
if [ "$(uname -s)" = Linux ] && command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
  printf 'Instalar Python/Tk/venv pelos repositorios do sistema (sudo)? [s/N] '
  read -r reply || exit 1
  case "$reply" in s|S) sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-tk libgomp1 || exit 1;; *) exit 1;; esac
elif [ "$(uname -s)" = Darwin ] && command -v brew >/dev/null 2>&1; then
  printf 'Instalar Python 3.12 e Tk via Homebrew existente? [s/N] '
  read -r reply || exit 1
  case "$reply" in s|S) brew install python@3.12 python-tk@3.12 || exit 1;; *) exit 1;; esac
else
  echo 'Gerenciador suportado indisponivel. Use a release nativa ou instale CPython 3.12 com Tk.' >&2; exit 1
fi
exec sh app/iniciar_linux_mac.sh install
