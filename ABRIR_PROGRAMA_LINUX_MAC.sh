#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
exec sh app/iniciar_linux_mac.sh run "$@"
