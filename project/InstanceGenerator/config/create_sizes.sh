#!/usr/bin/env bash
set -e

generator_dir="$(cd "$(dirname "$0")/.." && pwd)"

for i in 1024 2048 4096 8192 16384; do
    for j in 1 2 3; do
        python3 "$generator_dir/Main.py" "$i" 80 "instance82_${j}_${i}"
    done
done
