import json, pathlib, subprocess, sys
import whisper

out = pathlib.Path(sys.argv[1])
src = r"C:\Users\user\Downloads\The Rise of Anthropic Explained Like You're 5 - Crayon Capital.mp3"
wav = out / 'crayon-8min.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', '480', '-i', src, '-ac', '1', '-ar', '16000', str(wav)], check=True)
r = whisper.load_model('base.en').transcribe(str(wav), word_timestamps=True, language='en', condition_on_previous_text=False)
segs = [{'s': round(s['start'], 1), 'e': round(s['end'], 1), 't': s['text'].strip()} for s in r['segments']]
(out / 'crayon-segments.json').write_text(json.dumps(segs, indent=1, ensure_ascii=False), encoding='utf-8')
print(len(segs), 'segments, last ends at', segs[-1]['e'])
