# ⚡ DropBeam v2.0

> **High-speed iPhone ↔ Mac file transfer — no cables, no accounts, no AirDrop.**  
> Pure Safari web interface. Works on any local Wi-Fi network.

![Platform](https://img.shields.io/badge/platform-macOS%2011%2B-blue?style=flat-square)
![Python](https://img.shields.io/badge/python-3.x-blue?style=flat-square&logo=python)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen?style=flat-square)
![Author](https://img.shields.io/badge/author-Dr.%20ZinMyoTun-orange?style=flat-square)

---

## 🇲🇲 မြန်မာဘာသာ ရှင်းလင်းချက်

**DropBeam** သည် iPhone နှင့် Mac ကွန်ပျူတာကြားတွင် ဖိုင်များ လွှဲပြောင်းရာ၌ သုံးနိုင်သော ပရိုဂရမ်တစ်ခုဖြစ်ပါသည်။

### 🔑 အဓိက လုပ်ဆောင်ချက်များ
- **ကေဘယ်မလို** — Wi-Fi ကွန်ရက်တစ်ခုတည်းနှင့် ချိတ်ဆက်၍ ဖိုင်လွှဲနိုင်သည်
- **App မလို** — iPhone ၏ Safari browser တစ်ခုတည်းဖြင့် အသုံးပြုနိုင်သည်
- **နှစ်ဘက်လွှဲနိုင်** — iPhone မှ Mac သို့ ဖိုင်ပို့နိုင်၊ Mac မှ iPhone သို့ ဖိုင်ပို့နိုင်သည်
- **မြန်နှုန်းမြင့်** — 4MB chunk size၊ TCP socket optimization ဖြင့် AirDrop နှင့်နီးစပ်သော မြန်နှုန်းရသည်
- **အလိုအလျောက် ဖော်ထုတ်** — Mac folder ထဲသို့ ဖိုင်ထည့်လိုက်သည်နှင့် iPhone တွင် ချက်ချင်းပေါ်လာသည်
- **Python 3** သာသုံးထားသောကြောင့် အပိုပရိုဂရမ် တပ်ဆင်ရန်မလို

### 📲 အသုံးပြုနည်း

**Mac တွင်**
```bash
python3 dropbeam.py
```

**iPhone တွင်**
1. Safari ဖွင့်ပါ
2. Terminal တွင်ပြထားသော လိပ်စာကို ရိုက်ထည့်ပါ (ဥပမာ — `http://MacBook-Pro.local:7070`)
3. ညာဘက်အပေါ်ထောင့်တွင် **Live ●** ပေါ်လာသည်အထိ စောင့်ပါ

**iPhone မှ Mac သို့ ဖိုင်ပို့ရန်**
- Safari ၏ **📤 Send to Mac** ကို နှိပ်၍ ဖိုင်ရွေးပါ
- Upload မြန်နှုန်းကို အချိန်နှင့်တစ်ပြေးညီ မြင်နိုင်သည်
- ဖိုင်သည် `~/Desktop/DropBeam/` တွင် သိမ်းဆည်းသွားမည်

**Mac မှ iPhone သို့ ဖိုင်ပို့ရန်**
- Mac ၏ `~/Desktop/DropBeam/` ဖိုင်တွဲထဲသို့ ဖိုင်ကူးထည့်ပါ
- ၂ စက္ကန့်အတွင်း iPhone Safari တွင် ဖိုင် card ပေါ်လာမည်
- **↓ Save** နှိပ်ပါ → iOS share sheet ပွင့်လာမည် → Files၊ Photos စသည်တို့တွင် သိမ်းနိုင်သည်

---

## ✨ Features (English)

- **Zero dependencies** — pure Python 3 standard library, nothing to install
- **Both directions** — iPhone → Mac upload and Mac → iPhone push
- **High-speed** — 4 MB chunks, 8 MB socket buffers, `TCP_NODELAY`, `sendfile()` zero-copy
- **Auto-push** — drop a file into the DropBeam folder on Mac → appears on iPhone instantly
- **Native iOS save** — Web Share API opens the iOS share sheet (Files, Photos, AirDrop…)
- **Live status** — SSE connection with polling fallback, always stays connected
- **Beautiful UI** — dark blue mobile-first Safari interface with real-time speed readout
- **Auto-discovery** — registers via Bonjour so iPhone finds Mac by name, not IP

---

## 🚀 Quick Start

### Option A — DMG Installer (recommended)
1. Download `DropBeam.dmg` from [Releases](../../releases)
2. Open DMG → drag `DropBeam.app` to Applications
3. Double-click `DropBeam.app` — Terminal opens automatically

### Option B — Script directly
```bash
python3 dropbeam.py
```

---

## 📱 How to Use

### Connect iPhone
1. Open **Safari** on iPhone
2. Type the address shown in Terminal:
   ```
   http://MacBook-Pro.local:7070
   ```
3. Wait for **Live ●** badge top-right

### iPhone → Mac
- Tap **📤 Send to Mac** → pick files from Photos or Files app
- Real-time speed shown in progress bar
- Saved to `~/Desktop/DropBeam/` automatically

### Mac → iPhone
- Drop any file into `~/Desktop/DropBeam/` on Mac
- Card appears on iPhone Safari within 2 seconds
- Tap **↓ Save** → iOS share sheet → save anywhere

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
└── DropBeam.dmg         # Standalone macOS installer
```

---

## 🔨 Build DMG Yourself

```bash
git clone https://github.com/zmyohtun/DropBeam
cd DropBeam
bash build_dropbeam.sh
```

Requires: macOS with `python3`, `sips`, `iconutil`, `hdiutil` (all built-in).

---

## 🛜 Network Requirements

- Mac and iPhone on the **same Wi-Fi network**
- Default port: **7070**
- No internet required — entirely local

---

## 📁 File Storage

```
~/Desktop/DropBeam/
```

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👨‍💻 Author

**Dr. ZinMyoTun**  
GitHub: [@zmyohtun](https://github.com/zmyohtun)

---

*Built with ❤️ for Hackintosh users who need fast, reliable file transfer without Apple ecosystem lock-in.*
