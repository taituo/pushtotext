#!/usr/bin/env python3
import sounddevice as sd
import scipy.io.wavfile as wav
import mlx_whisper
from pynput import keyboard
import sys
import pyperclip
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
sys.stderr = open(os.devnull, 'w')

RATE = 16000
recording = []
is_recording = False
stream = None
LOG_FILE = Path.home() / "transcription_log.txt"

model = sys.argv[1] if len(sys.argv) > 1 else 'mlx-community/whisper-large-v3-mlx'
lang = sys.argv[2] if len(sys.argv) > 2 else 'en'

t_start = 0

def on_press(key):
    global is_recording, stream, recording, t_start
    try:
        if key == keyboard.Key.shift_r and not is_recording:
            t_start = time.time()
            is_recording = True
            recording = []
            stream = sd.InputStream(samplerate=RATE, channels=1, dtype='int16', 
                                   callback=lambda indata, frames, time, status: recording.append(indata.copy()))
            stream.start()
    except:
        pass

def on_release(key):
    global is_recording, stream, recording, t_start
    try:
        if key == keyboard.Key.shift_r and is_recording:
            t_release = time.time()
            is_recording = False
            stream.stop()
            stream.close()
            
            if len(recording) == 0:
                return
                
            import numpy as np
            audio_data = np.concatenate(recording, axis=0)
            
            tmp = "/tmp/ptt.wav"
            wav.write(tmp, RATE, audio_data)
            
            t_transcribe_start = time.time()
            result = mlx_whisper.transcribe(tmp, path_or_hf_repo=model, language=lang)
            t_transcribe_end = time.time()
            
            text = result['text'].strip()
            
            pyperclip.copy(text)
            
            t_paste_start = time.time()
            time.sleep(0.15)
            subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "v" using command down'])
            time.sleep(0.1)
            subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke return'])
            t_paste_end = time.time()
            
            audio_len = t_release - t_start
            transcribe_time = t_transcribe_end - t_transcribe_start
            paste_time = t_paste_end - t_paste_start
            total_time = t_paste_end - t_release
            speed = audio_len/transcribe_time if transcribe_time > 0 else 0
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] audio={audio_len:.2f}s transcribe={transcribe_time:.2f}s paste={paste_time:.2f}s total={total_time:.2f}s speed={speed:.2f}x | {text}\n"
            
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(log_entry)
            
    except Exception as e:
        pass

with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()
