#!/bin/sh
# Adds the pilot's own voice, music and effects plus a rain bed and the captions to the Freudix render.  sh finish.sh
A=D:/henry_ford_video/public/audio
ffmpeg -y -v error -i out/render/film.mp4 -i audio/vo_60.5.wav -ss 60.5 -t 23 -i $A/bg_music.mp3 \
 -i $A/sfx/bonk.wav -i $A/sfx/whoosh.wav -i $A/sfx/brick_smash.wav -i $A/sfx/brick_smash.wav \
 -f lavfi -t 23 -i "anoisesrc=c=pink:r=48000:a=0.5:s=7" -f lavfi -t 2.8 -i "aevalsrc='0.5*sin(2*PI*62*t)*exp(-mod(t*9,1)*5)':s=48000" \
 -filter_complex "[0:v]ass=captions.ass[v];
 [1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:23,asplit[vo][key];
 [2:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=23,volume=0.35[mu];
 [7:a]highpass=f=900,lowpass=f=7000,aformat=channel_layouts=stereo,volume='if(gte(t,17.85),0.20,0.07)':eval=frame[rain];
 [3:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.9,adelay=7900:all=1[bonk];
 [4:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.7,adelay=17200:all=1[wh];
 [5:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.45,adelay=17430:all=1[h1];
 [6:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.85,adelay=18230:all=1[h2];
 [8:a]aformat=channel_layouts=stereo,volume=0.5,adelay=20300:all=1[eng];
 [mu][rain][bonk][wh][h1][h2][eng]amix=inputs=7:normalize=0:duration=longest[bed];
 [bed][key]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[duck];
 [vo][duck]amix=inputs=2:normalize=0,atrim=0:23,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -t 23 -movflags +faststart out/henry_ford_axe_3d.mp4
