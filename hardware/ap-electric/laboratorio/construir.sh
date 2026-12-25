#!/usr/bin/env bash
# Prueba el laboratorio en la PC y, si hay emcc en el PATH, genera web/motor.js (JavaScript puro, sin WebAssembly).
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -r "$T"' EXIT
g++ -std=c++17 -O2 -DPC -o "$T/lab" lab.cpp; "$T/lab"
command -v emcc >/dev/null || { echo "Sin emcc: web/motor.js no se regeneró"; exit 0; }
emcc -std=c++17 -O2 -sWASM=0 -sMODULARIZE=1 -sEXPORT_NAME=Motor -sENVIRONMENT=web -sALLOW_MEMORY_GROWTH=0 -sINITIAL_MEMORY=33554432 -sFILESYSTEM=0 \
  -sEXPORTED_RUNTIME_METHODS=ccall,UTF8ToString,HEAPU8 -o web/motor.js lab.cpp
ls -l web/motor.js
