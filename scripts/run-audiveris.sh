#!/bin/bash
# Run Audiveris 5.11.0 in batch mode, export MusicXML. Usage: run-audiveris.sh <input.png> <outdir>
IN="$1"; OUT="$2"
AUV="$HOME/workspace/audiveris/pkg/opt/audiveris"
JAVA="$AUV/lib/runtime/bin/java"
CP="$AUV/lib/app/*"
mkdir -p "$OUT"
cd "$OUT"
"$JAVA" -Xmx1024m -Djava.awt.headless=true -cp "$CP" Audiveris -batch -export -output "$OUT" "$IN" 2>&1
