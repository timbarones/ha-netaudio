#!/bin/sh
set -eu
mkdir -p /data/netaudio
export HOME=/data/netaudio
export NETAUDIO_CONFIG=/data/netaudio/config.toml
export PYTHONUNBUFFERED=1
cd /data/netaudio
exec /usr/local/bin/netaudio daemon run
