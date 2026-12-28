#!/bin/bash
# Run a command (or a shell) in the Ubuntu 24.04 build container. Rootless; files stay owned by you.
R=$(cd "$(dirname "$0")/.." && pwd)
[ -t 0 ] && TTY=-it || TTY=-i
exec podman run --rm $TTY --userns=keep-id --security-opt label=disable --pids-limit=-1 --ulimit nofile=65536:65536 \
  --name "${CNAME:-evox-$$}" -v "$R:$R" -w "${WD:-$R/src}" -e HOME="$R/docker/home" -e USER="$(id -un)" \
  -e JOBS -e KEEP_GOING -e USE_CCACHE=1 -e CCACHE_EXEC=/usr/bin/ccache -e CCACHE_DIR="$R/ccache" localhost/evox-build:24.04 "${@:-bash}"
