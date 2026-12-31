#!/bin/bash
# Video dersi yerel sunucuda acar. Cift tiklayarak calistir.
cd "$(dirname "$0")" || exit 1
P=8777
while lsof -i :$P >/dev/null 2>&1; do P=$((P+1)); done
echo "Video dersi aciliyor...  (port $P)"
echo "Bitirince bu pencereyi kapatabilirsin."
python3 -m http.server $P >/dev/null 2>&1 &
SUNUCU=$!
sleep 1
open "http://127.0.0.1:$P/DERS.html"
echo
echo "Sunucu calisiyor. Kapatmak icin bu pencerede Ctrl+C."
trap 'kill $SUNUCU 2>/dev/null; exit 0' INT TERM
wait $SUNUCU
