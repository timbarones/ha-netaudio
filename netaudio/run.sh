#!/bin/sh
set -eu
mkdir -p /data/netaudio
export HOME=/data/netaudio
export NETAUDIO_CONFIG=/data/netaudio/config.toml
export PYTHONUNBUFFERED=1
cd /data/netaudio
/usr/local/bin/python3 /ha-ingress.py &
proxy=$!
/usr/local/bin/netaudio daemon run &
daemon=$!
trap 'kill "$proxy" "$daemon" 2>/dev/null || true' TERM INT EXIT
while kill -0 "$proxy" 2>/dev/null && kill -0 "$daemon" 2>/dev/null; do sleep 2; done
exit 1
