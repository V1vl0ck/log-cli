#!/usr/bin/env bash

set -e

cd "$(dirname "$0")/.."

python main.py -i data/server.log -o data/process.json -m process --level ERROR

python main.py -i data/server.log -o data/analyze.json -m analyze

python main.py -i data/server.log -o data/stats.json -m stats

python main.py -i data/server.log -o data/filtered_stats.json -m stats --path /api/users -v