# ⚡ DropBeam v2.0

> **High-speed iPhone ↔ Mac file transfer — no cables, no accounts, no AirDrop.**  
> Pure Safari web interface. Works on any local Wi-Fi network.

![Platform](https://img.shields.io/badge/platform-macOS%2011%2B-blue?style=flat-square)
![Python](https://img.shields.io/badge/python-3.x-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen?style=flat-square)
![Author](https://img.shields.io/badge/author-Dr.%20ZinMyoTun-orange?style=flat-square)

---

## ✨ Features

- **Zero dependencies** — pure Python 3 standard library, nothing to install
- **Both directions** — iPhone → Mac upload and Mac → iPhone push
- **High-speed** — 4 MB chunks, 8 MB socket buffers, `TCP_NODELAY`, `sendfile()` zero-copy
- **Auto-push** — drop a file into the DropBeam folder on Mac → it appears on iPhone instantly
- **Native iOS save** — Web Share API opens the iOS share sheet (Files, Photos, AirDrop…)
- **Live status** — SSE connection with polling fallback, always stays connected
- **Beautiful UI** — dark blue mobile-first Safari interface with real-time speed readout
- **Auto-discovery** — registers via Bonjour so iPhone finds Mac by name, not IP

---

## 🚀 Quick Start

### Option A — Run the DMG (recommended)
1. Download `DropBeam.dmg` from [Releases](../../releases)
2. Open DMG → drag `DropBeam.app` to Applications
3. Double-click `DropBeam.app` — Terminal opens automatically

### Option B — Run the script directly
```bash
python3 dropbeam.py
```

---

## 📱 How to Use

### Connect iPhone
1. Open **Safari** on your iPhone
2. Type the address shown in Terminal:
   ```
   http://MacBook-Pro.local:7070
   ```
3. Wait for the **Live ●** badge in the top-right corner

### Send files: iPhone → Mac
- Tap **📤 Send to Mac** → choose any file from Photos or Files app
- Watch the real-time upload speed in the progress bar
- File saves to `~/Desktop/DropBeam/` automatically

### Send files: Mac → iPhone
- Copy or move any file into `~/Desktop/DropBeam/` on your Mac
- A card appears on iPhone Safari within 2 seconds
- Tap **↓ Save** → iOS share sheet opens → save to Files, Photos, or anywhere

---

## ⚙️ Technical Details

| Optimisation | Value |
|---|---|
| Transfer chunk size | 4 MB |
| Socket send buffer | 8 MB |
| Socket receive buffer | 8 MB |
| TCP_NODELAY | Enabled |
| Download method | `os.sendfile()` zero-copy |
| Push mechanism | Server-Sent Events + 2s polling fallback |
| Discovery | Bonjour via `dns-sd` |
| Threads | Per-connection daemon threads |

---

## 🗂 Project Structure

```
DropBeam/
├── dropbeam.py          # Main server — run this
├── build_dropbeam.sh    # Builds DropBeam.app + DropBeam.dmg
├── README.md
└── DropBeam.dmg         # Standalone macOS installer (built output)
```

---

## 🔨 Build the DMG Yourself

```bash
git clone https://github.com/drzmyohtun/DropBeam
cd DropBeam
bash build_dropbeam.sh
```

Requirements: macOS with `python3`, `sips`, `iconutil`, `hdiutil` (all built-in).

---

## 🛜 Network Requirements

- Mac and iPhone must be on the **same Wi-Fi network**
- Default port: **7070** (configurable)
- No internet required — entirely local

---

## 📁 File Storage

All transferred files are saved to:
```
~/Desktop/DropBeam/
```

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👨‍💻 Author

**Dr. ZinMyoTun**  
GitHub: [@drzmyohtun](https://github.com/drzmyohtun)

---

*Built with ❤️ for Hackintosh users who need fast, reliable file transfer without the Apple ecosystem lock-in.*
