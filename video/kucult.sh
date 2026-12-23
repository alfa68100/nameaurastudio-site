#!/bin/bash
# kucult.sh girdi.mp4 cikti.mp4 : tarayicidan yuklenebilsin diye 3,6 MB altina indirir (iki gecis)
L=$(mktemp -d); C="-c:v libx264 -preset slow -b:v 1650k -maxrate 3500k -bufsize 5000k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -nostdin -y -loglevel error -i "$1" $C -pass 1 -passlogfile $L/p -an -f null - && ffmpeg -nostdin -y -loglevel error -i "$1" $C -pass 2 -passlogfile $L/p -c:a aac -b:a 128k -movflags +faststart "$2"; rm -rf $L
