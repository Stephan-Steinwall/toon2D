# Projects

Each folder is a toon2d project: `script.txt`, `storyboard.json`, `voice.wav` (ElevenLabs narration) and
`words.json` (word timings). Renders, caches and models are git-ignored and rebuilt by the tool.

| Folder | Story | Voice | Length |
|---|---|---|---|
| `moon-coins` | The bundled demo: a knight pays a baker in moon coins | George (ElevenLabs) | 17 s |
| `99-cent-planet` | Earth costs 99¢ in a space shop; a kid buys it and learns why | Mike - 2D & 3D POV/Storytime (ElevenLabs, `zfc8CJQpe8Kqyl0vvCzo`) | 77 s |
| `week01/` | Toon Logic week 1: seven scripts with captions and fact notes (see `week01/README.md`) | Mike | 65–75 s each |

Re-render a project (words.json is kept, so no speech model is needed):

```bash
python t2d.py plan projects/99-cent-planet
python t2d.py render projects/99-cent-planet --workers 4   # repeat until DONE
python t2d.py join projects/99-cent-planet
python t2d.py check projects/99-cent-planet
```

## Notes for Linux / cloud containers

* skia-python needs the system libraries `libegl1 libgl1 libfontconfig1` (`apt-get install -y ...`).
  Windows and macOS need nothing extra.
* If Hugging Face's xet storage host is blocked, download the Whisper model over plain HTTPS with
  `HF_HUB_DISABLE_XET=1 python t2d.py words <project> --force`.
