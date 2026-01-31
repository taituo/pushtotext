# PushToText

Proof-of-concept snippet for push-to-talk transcription on macOS using MLX Whisper. Not complete or production-ready.

Works on Apple Silicon from a base M1 Air 8GB up to the latest models.

## Usage

```bash
python3 pushtotext.py [model] [lang]
```

Hold the right Shift key to record. On release, audio is transcribed, copied to the clipboard, pasted into the active app, and a Return key is sent.

## Notes

- Default model: `mlx-community/whisper-large-v3-mlx`
- Default language: `en` (see `pushtotext_fin.py` for Finnish defaults)
- Log file: `~/transcription_log.txt`
- Requires macOS Accessibility permissions for keyboard events and paste automation.
- If you want tmux output, replace the paste block with `tmux send-keys -t <session> "<text>" Enter`.
