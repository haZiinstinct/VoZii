<div align="center">

<img src="docs/banner.svg" alt="VoZii — Local AI voice-to-text for Windows" width="100%" />

<h1>VoZii</h1>

<p><b>Local AI voice-to-text for Windows.</b><br />
Hold a hotkey, speak, and your words are typed at the cursor — powered by
whisper.cpp, GPU-accelerated, and <b>100&nbsp;% offline</b>. No cloud, no API keys,
no account. One 42&nbsp;MB file.</p>

<p>
  <a href="https://github.com/haZiinstinct/VoZii/releases/latest"><img alt="Download VoZii.exe" src="https://img.shields.io/badge/%E2%AC%87%20download-VoZii.exe-00d4ff?style=for-the-badge&labelColor=0a0a0f" /></a>
</p>

<p>
  <a href="https://github.com/haZiinstinct/VoZii/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/haZiinstinct/VoZii/actions/workflows/ci.yml/badge.svg" /></a>
  <img alt="Version" src="https://img.shields.io/badge/version-1.15.0-00d4ff?labelColor=0a0a0f" />
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-00d4ff?labelColor=0a0a0f" />
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12+-00d4ff?labelColor=0a0a0f&logo=python&logoColor=white" />
  <img alt="Windows 11" src="https://img.shields.io/badge/Windows-11-00d4ff?labelColor=0a0a0f&logo=windows&logoColor=white" />
  <img alt="whisper.cpp v1.9.5" src="https://img.shields.io/badge/whisper.cpp-v1.9.5-12121a?labelColor=0a0a0f" />
</p>

<sub><a href="#-highlights">Highlights</a> · <a href="#-how-it-works">How it works</a> · <a href="#-get-vozii">Get it</a> · <a href="#-ai-correction-optional">AI correction</a> · <a href="#-build-from-source">Build</a></sub>

</div>

---

VoZii turns your voice into text **anywhere you can type** — a chat box, an email, an
IDE, a form field. Press and hold your hotkey, talk, let go: the transcription lands
right at the cursor. The Whisper model runs **on your own machine**, so nothing you
say ever leaves it — no upload, no subscription, no waiting on a server.

It ships as a **single 42&nbsp;MB `.exe`**. No Python to install, no runtime to set up.
It's built to stay light: idle in the tray it uses **~85&nbsp;MB of RAM**. The speech model
loads while you speak and is unloaded again after 30 minutes without dictation (or stays
loaded permanently, if you prefer). An optional local LLM (via [Ollama](https://ollama.com))
can correct spelling and grammar — still 100&nbsp;% offline.

## ✨ Highlights

- 👀 **Live preview** — watch your words appear in the overlay while you speak; the text is typed when you let go. Switch it off on slow laptops to save power
- 🎙️ **Push-to-talk, your key** — any keyboard or mouse button (default `Ctrl+Shift+Space`); press-and-hold or toggle
- 🔒 **100&nbsp;% local & private** — no cloud, no API keys, no telemetry; works with the network cable pulled
- ⚡ **No per-dictation lag** — the model stays resident in a persistent `whisper-server`, saving ~2–10&nbsp;s every time
- 🚀 **GPU-accelerated** — NVIDIA (CUDA) & AMD (Vulkan), automatic detection; 5–10× faster with a GPU. Vulkan also runs on Intel Iris Xe / Arc (select it manually)
- 💻 **Fast on any laptop** — the **Parakeet** engine (NVIDIA Parakeet TDT 0.6B v3) runs ~20× faster than real time on a plain CPU: a 10-second dictation is typed in about half a second, punctuation included. Picked automatically on PCs without a graphics card, switchable any time
- 🛟 **Real CPU fallback** — if the GPU backend crashes, VoZii keeps dictating on the CPU instead of failing
- 🌍 **9-language UI + 18 dictation languages + auto-detect** — the interface follows your Windows language; dictation covers all ~99 Whisper languages
- 🎯 **Speed / Accuracy toggle** — greedy decoding for snappy dictation, beam search when you want it exact
- 🧹 **Hallucination filter** — silence and phantom phrases (*"thanks for watching"*, …) are dropped, not typed
- 📋 **Clipboard-safe & private** — inserts at the cursor, keeps temporary paste data out of Windows 11 Clipboard History (`Win+V`) and Cloud Clipboard sync, and restores whatever was on your clipboard afterwards
- 🎧 **Bluetooth-friendly** — optional idle microphone release lets Bluetooth headsets stay in stereo mode (A2DP) and hides the Windows microphone indicator when you're not dictating
- 🕘 **History** — your last dictations are re-copyable from the tray menu (local, toggleable)
- 🪶 **Light on memory** — ~85&nbsp;MB idle; the model loads on demand and unloads when you stop dictating
- 🧠 **Optional AI correction** — a small local Ollama model fixes spelling, grammar and filler words
- 🛡️ **Verified downloads** — models and binaries are checked against pinned SHA-256 hashes before they run
- 🩺 **Self-healing** — a watchdog re-arms the global hotkey and reopens the microphone stream if Windows drops either, so long sessions don't need a restart
- 📦 **Single 42&nbsp;MB file** — no installer, no dependencies, dark UI in the haZii design language

## 🖼️ Screenshots

<div align="center">
  <img src="docs/screenshot-en.png" alt="VoZii settings — English" width="31%" />
  &nbsp;
  <img src="docs/screenshot-ar.png" alt="VoZii settings — Arabic (right-to-left)" width="31%" />
  &nbsp;
  <img src="docs/screenshot-zh.png" alt="VoZii settings — Chinese" width="31%" />
</div>

> One window, many languages — the UI is fully translated (with right-to-left layout for
> Arabic) and picks your Windows language on first run. Switch any time with the 🌐 picker.

## ⌨️ How it works

1. **Hold** your hotkey (default `Ctrl+Shift+Space`).
2. **Speak** into your microphone — a small status overlay shows `● REC`.
3. **Release** the hotkey — VoZii transcribes locally (`· · ·`) …
4. … and **types the text** at your cursor. Optionally, a local LLM cleans it up first.

Right-click the tray icon for your **last transcriptions**, **settings** (or left-click the icon),
the **log**, or to **quit**. The status overlay reports everything at a glance — `COPIED — CTRL+V`
(text is on the clipboard, no field was focused), `TOO SHORT` / `NOTHING HEARD` / `TOO LONG`,
or `ERR: MIC` / `RECOGNITION FAILED` — plus a live timer and level bars while recording.

### What's inside

| | |
| --- | --- |
| 🗣️ **Whisper models** | Fast (Tiny, 75&nbsp;MB) · **Recommended** (large-v3-turbo Q5, ~550&nbsp;MB) · Best (large-v3-turbo, ~1.5&nbsp;GB) |
| 🦜 **Parakeet (CPU)** | NVIDIA Parakeet TDT 0.6B v3, int8 (~650&nbsp;MB, ~750&nbsp;MB RAM while loaded) — 25 European languages, automatic punctuation, no GPU needed |
| 🌐 **UI languages** | Deutsch · English · Español · Français · Português · Русский · 中文 · 日本語 · العربية |
| 🎧 **Dictation** | 18 hand-picked languages + **Auto-detect** covering all ~99 Whisper languages |
| 🖥️ **Compute** | NVIDIA CUDA · AMD Vulkan · CPU (Parakeet or whisper.cpp) — auto-detected and cached |
| 🎚️ **Decoding** | **Fast** (greedy) for everyday use · **Accurate** (beam search) when it matters |
| 🔧 **Extras** | Persistent audio stream (no clipped first syllable) · microphone level test · autostart with Windows |
| 🆕 **v1.15** | **Parakeet** more accurate (German word error rate 7.6&nbsp;% → 5.6&nbsp;%) and faster · **AI correction** with a new model that only corrects and never answers your dictation |

## 🚀 Get VoZii

1. **[Download `VoZii.exe`](https://github.com/haZiinstinct/VoZii/releases/latest)** from the latest release.
2. **Double-click** — the settings window opens; your GPU is detected automatically.
3. **Download a model** (~550&nbsp;MB the first time; the *Recommended* turbo model is a great default).
4. *(Optional)* **Test your microphone** — a live level meter confirms the signal.
5. Click **Start** — VoZii lives in your system tray, ready whenever you hold the hotkey.

> **SmartScreen warning?** That's expected for an unsigned `.exe`. Click *More info →
> Run anyway*, or right-click the file → *Properties → Unblock → Apply*.

**Requirements**

- **OS:** Windows 11 (64-bit)
- **RAM:** 2&nbsp;GB free (4&nbsp;GB recommended for larger models)
- **GPU:** optional — NVIDIA GeForce (CUDA) or AMD Radeon (Vulkan) speed up Whisper; without one, the Parakeet engine is fast on any modern CPU
- **Data:** models, config and log live under `%LOCALAPPDATA%\VoZii` (or next to the
  `.exe` if a `config.yaml`/`whisper-cpp` folder already sits there — portable installs)

## 🩺 Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| SmartScreen warning on first launch | Unsigned `.exe` (expected) | *More info → Run anyway* |
| Recording works, but **no text appears** | **Smart App Control** blocks the unsigned speech engine (`0xC0E90002` in the log) | Windows Security → App & browser control → turn Smart App Control **off** — VoZii shows a dialog explaining this since v1.8 |
| No text on a **fresh Windows** | Microsoft **VC++ Runtime** missing (`0xC0000135`) | Install the [VC++ Redistributable x64](https://aka.ms/vs/17/release/vc_redist.x64.exe) — VoZii detects this and shows a download link |
| Overlay shows **`TOO LONG`** | The dictation took longer to transcribe than the timeout allows (long recording, *Accurate* mode on CPU) | Dictate in shorter chunks or switch to *Fast* in settings |
| Wrong backend in the settings badge (e.g. CUDA on an AMD system) | Leftover driver entry of a removed graphics card | Settings → Options → **Acceleration**: pick your GPU, then click *Update* |
| A copied **image or file** is gone after dictating | Clipboard restore only covers text (known limitation) | Paste the image before dictating, or turn off *Restore clipboard* |
| App won't start at all | AV/AppLocker blocks the onefile extraction in `%TEMP%` | Check `%TEMP%\vozii_boot_error.log`; allow the app or adjust the policy |

Full guide with log locations and more cases: **[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)**

## 🧠 AI correction (optional)

VoZii can correct transcripts with a **local** LLM through [Ollama](https://ollama.com) —
no text ever leaves your machine. Deliberately minimal: one mode, one small model
(`gemma4:e2b`, ~4.6&nbsp;GB). It fixes spelling, grammar, punctuation and filler words
and rewords nothing else. If the model ever answers a dictation instead of correcting it,
VoZii notices and inserts the raw transcript.

Just pick **Correct**: if needed, VoZii installs Ollama itself (signature-checked), starts it
and downloads the model — with live progress and a cancel button. Afterwards VoZii also
starts Ollama on its own whenever correction is enabled.

If Ollama isn't installed or a call fails, VoZii silently falls back to the raw transcript —
you never lose a dictation.

## 🔒 Privacy

VoZii runs **entirely on your machine**:

- ✅ No audio is ever sent to a server — transcription is fully local
- ✅ No internet needed to run (only once, to download a model)
- ✅ No telemetry, no analytics, no accounts
- ✅ Optional update check asks GitHub for the latest **version number only** —
  one request at startup, can be switched off in settings
- ✅ History (last 50) stays in a local `history.json` — toggleable and clearable in settings
- ✅ The speech engine runs as a local helper process on `127.0.0.1` with a random port —
  only programs on the same computer can reach it

## 🛠️ Build from source

Python 3.12+, quality-gated by [ruff](https://github.com/astral-sh/ruff) and a `pytest`
suite on GitHub Actions; releases are built and published automatically on `v*` tags.

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
python -m src.main            # run VoZii
pytest -q                     # run the test suite
python scripts/build.py       # build the single-file VoZii.exe (PyInstaller)
```

The tree is a clean set of single-purpose modules — `hotkey.py`, `transcriber.py`,
`text_processor.py` (Ollama), `filters.py` (hallucinations), `i18n.py`, `overlay.py`,
`downloader.py` (SHA-256 pins) and friends under [`src/`](src).

## ☁️ Why local instead of the cloud?

| | VoZii (local) | Typical cloud dictation |
| --- | --- | --- |
| Your voice | never leaves the PC | uploaded to a server |
| Cost | free, no subscription | monthly fee / per-minute |
| API key / account | none | usually required |
| Offline | ✅ works fully offline | ❌ needs a connection |
| Latency | local, no network | network round-trip |

## 📄 License

MIT — see [LICENSE](LICENSE). Third-party components are listed in
[THIRDPARTY-LICENSES.md](THIRDPARTY-LICENSES.md). VoZii uses
[whisper.cpp](https://github.com/ggerganov/whisper.cpp) by Georgi Gerganov for local
transcription.

## 💬 Contact & support

- **Bugs / feature requests:** [GitHub Issues](https://github.com/haZiinstinct/VoZii/issues)
- **Web:** [hazii.de](https://hazii.de) · **Email:** kontakt@hazii.de

<div align="center"><sub>Built by <a href="https://hazii.de">haZii</a> · <code>// code: haZii.de</code></sub></div>
