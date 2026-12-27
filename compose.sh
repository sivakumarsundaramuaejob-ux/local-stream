#!/bin/sh
set -eu
cd "$(dirname "$0")"
resources=/Applications/Docker.app/Contents/Resources
export PATH="$PATH:$resources/bin"
if docker compose version >/dev/null 2>&1; then
  exec docker compose "$@"
fi
exec "$resources/cli-plugins/docker-compose" "$@"
