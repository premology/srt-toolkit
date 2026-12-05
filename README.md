# 🎬 srt-toolkit

Small, **dependency-free** command-line tools for everyday subtitle work — built by a transcriber, for transcribers, captioners, and video editors.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

## ✨ What it does

| Command | What it does |
|---|---|
| `shift` | Move every cue earlier/later by N milliseconds (fix out-of-sync subs) |
| `to-vtt` | Convert `.srt` to WebVTT `.vtt` for web players |
| `clean` | Trim stray spaces, drop empty cues, renumber everything |
| `stats` | Cue count, duration, word count, and reading-speed (CPS) check — flags cues too fast to read |

## 🚀 Usage

No installation, no pip. Just Python 3.8+.

```bash
# Fix subtitles that run 1.5 seconds late
python srt_tool.py shift movie.srt -1500

# Convert for the web
python srt_tool.py to-vtt movie.srt        # -> movie.vtt

# Tidy a messy file
python srt_tool.py clean messy.srt         # -> messy.clean.srt

# Quality check before delivery
python srt_tool.py stats final.srt
```

Output is always written to a **new file** (e.g. `movie.shifted.srt`) — your original is never overwritten.

Try it on the included sample:

```bash
python srt_tool.py stats example.srt
```

## 💡 Why CPS matters

Viewers read comfortably at roughly **≤ 20 characters per second**. The `stats` command reports the average and maximum CPS of your file and counts how many cues break that limit — a fast pre-delivery check for Netflix-style QC.

## 📄 License

MIT — free to use anywhere. A star ⭐ is appreciated if it saved you time!
