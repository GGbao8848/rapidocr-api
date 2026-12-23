#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "${1:-podman}" in
  podman) exec podman compose up -d --build ;;
  docker) exec docker compose up -d --build ;;
  *) echo "Usage: $0 [podman|docker]" >&2; exit 2 ;;
esac
