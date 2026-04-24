#!/usr/bin/env bash
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║   DropBeam v2.0 — DMG Builder                                           ║
# ║   High-speed iPhone ↔ Mac file transfer                                 ║
# ║   Created by Dr. ZinMyoTun                                              ║
# ║   Usage: bash build_dropbeam.sh                                         ║
# ╚══════════════════════════════════════════════════════════════════════════╝
set -e

RESET="\033[0m"; BOLD="\033[1m"; DIM="\033[2m"
BL="\033[38;5;39m"; BLL="\033[38;5;75m"; AM="\033[38;5;214m"
GR="\033[92m"; RD="\033[91m"
C() { printf "${1}${2}${RESET}"; }

echo ""
echo "$(C $BL $BOLD)╔══════════════════════════════════════════════════════╗$(C $RESET '')"
echo "$(C $BL '║')   $(C $BOLD '⚡  DropBeam v2.0 — DMG Builder                ')  $(C $BL '║')"
echo "$(C $BL '║')   $(C $DIM '   High-speed iPhone ↔ Mac · No dependencies   ')  $(C $BL '║')"
echo "$(C $BL '║')   $(C $DIM '   Created by Dr. ZinMyoTun                    ')  $(C $BL '║')"
echo "$(C $BL '╚══════════════════════════════════════════════════════╝')"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/DropBeam_build"
APP_BUNDLE="$BUILD_DIR/DropBeam.app"
DMG_STAGE="$BUILD_DIR/dmg_stage"
DMG_PATH="$SCRIPT_DIR/DropBeam.dmg"
PY_SCRIPT="$SCRIPT_DIR/dropbeam.py"
ICON_PNG="$BUILD_DIR/AppIcon.png"
ICONSET="$BUILD_DIR/AppIcon.iconset"

[ -f "$PY_SCRIPT" ] || {
    echo "$(C $RD '[!]') dropbeam.py not found beside this script."; exit 1; }
command -v python3 &>/dev/null || {
    echo "$(C $RD '[!]') python3 not found."; exit 1; }
echo "$(C $GR '✔') Found dropbeam.py"

rm -rf "$BUILD_DIR" "$DMG_PATH"
mkdir -p "$BUILD_DIR" "$ICONSET"
echo "$(C $GR '✔') Build directory ready"

# ═══════════════════════════════════════════════════════════
# STEP 1 — Generate icon (Electric Blue theme)
# ═══════════════════════════════════════════════════════════
echo ""
echo "$(C $BL $BOLD)[1/5] Generating icon…$(C $RESET '')"

python3 - "$ICON_PNG" <<'PYEOF'
import sys, math
from pathlib import Path
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    import subprocess
    subprocess.run([sys.executable,"-m","pip","install","Pillow",
                    "--break-system-packages","-q"], capture_output=True)
    from PIL import Image, ImageDraw, ImageFont

out  = Path(sys.argv[1])
SIZE = 1024
img  = Image.new("RGBA", (SIZE, SIZE), (0,0,0,0))

# Dark navy gradient background
bg = Image.new("RGBA", (SIZE, SIZE))
bd = ImageDraw.Draw(bg)
for y in range(SIZE):
    t = y / SIZE
    r = int(5  + t*8);  g = int(8  + t*18);  b = int(22 + t*35)
    bd.line([(0,y),(SIZE,y)], fill=(r,g,b,255))
mask = Image.new("L", (SIZE,SIZE), 0)
ImageDraw.Draw(mask).rounded_rectangle([0,0,SIZE-1,SIZE-1], radius=192, fill=255)
bg.putalpha(mask)
img.paste(bg, (0,0))
draw = ImageDraw.Draw(img)

# Hex grid
hr = 40
for row in range(-1, 15):
    for col in range(-1, 14):
        cx = col*hr*1.74 + (row%2)*hr*0.87
        cy = row*hr*1.50
        pts = [(cx+hr*math.cos(math.radians(60*i+30)),
                cy+hr*math.sin(math.radians(60*i+30))) for i in range(6)]
        draw.polygon(pts, outline=(18,55,130,35))

# Central glow
orb = Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
od  = ImageDraw.Draw(orb)
for r in range(340,0,-1):
    a = int(90*(1-r/340)**2)
    od.ellipse([SIZE//2-r,SIZE//2-r,SIZE//2+r,SIZE//2+r], fill=(20,100,240,a))
img = Image.alpha_composite(img, orb)
draw = ImageDraw.Draw(img)

# Lightning bolt
cx, cy = SIZE//2, SIZE//2
bolt = [(cx-70,cy-200),(cx+30,cy-30),(cx-20,cy-30),
        (cx+80,cy+180),(cx-20,cy+20),(cx+40,cy+20),(cx-70,cy-200)]
# Glow layers
for expand, alpha in [(18,40),(12,80),(6,140),(0,255)]:
    expanded = [(x+(-expand if x<cx else expand),
                 y+(-expand if y<cy else expand)) for x,y in bolt]
    a_col = (80,160,255,alpha)
    draw.polygon(expanded, fill=a_col)
draw.polygon(bolt, fill=(200,230,255,255))

# Fonts
try:
    fb = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 104)
    fs = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
    ft = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
    fa = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
except Exception:
    fb = fs = ft = fa = ImageFont.load_default()

def ctr(text, font, y, fill):
    bb = draw.textbbox((0,0), text, font=font)
    draw.text(((SIZE-(bb[2]-bb[0]))//2, y), text, font=font, fill=fill)

# Shadow + title
ctr("DropBeam", fb, 244, (0,20,70,150))
ctr("DropBeam", fb, 240, (210,235,255,255))
ctr("v2.0 · High Speed Transfer", fs, 368, (80,160,255,220))
ctr("iPhone  ↔  Mac",             ft, 440, (60,120,200,180))

# Badges
for bx, label in [(SIZE//2-155, "4MB Chunks"), (SIZE//2+15, "TCP Tuned")]:
    bw=140; bh=36
    draw.rounded_rectangle([bx,840,bx+bw,840+bh], radius=9,
                            fill=(12,35,90,200), outline=(35,110,220,160))
    lb=draw.textbbox((0,0),label,font=ft); lw=lb[2]-lb[0]
    draw.text((bx+(bw-lw)//2, 845), label, font=ft, fill=(110,185,255,230))

ctr("Created by Dr. ZinMyoTun", fa, 900, (55,115,195,180))

img.save(str(out), "PNG")
print(f"  Saved → {out}")
PYEOF

echo "$(C $GR '✔') Icon generated"

# ═══════════════════════════════════════════════════════════
# STEP 2 — Build .icns
# ═══════════════════════════════════════════════════════════
echo ""
echo "$(C $BL $BOLD)[2/5] Building .icns…$(C $RESET '')"

for SZ in 16 32 64 128 256 512 1024; do
    sips -z $SZ $SZ "$ICON_PNG" --out "$ICONSET/icon_${SZ}x${SZ}.png" >/dev/null 2>&1
done
cp "$ICONSET/icon_32x32.png"    "$ICONSET/icon_16x16@2x.png"
cp "$ICONSET/icon_64x64.png"    "$ICONSET/icon_32x32@2x.png"
cp "$ICONSET/icon_256x256.png"  "$ICONSET/icon_128x128@2x.png"
cp "$ICONSET/icon_512x512.png"  "$ICONSET/icon_256x256@2x.png"
cp "$ICONSET/icon_1024x1024.png" "$ICONSET/icon_512x512@2x.png"
ICNS="$BUILD_DIR/AppIcon.icns"
iconutil -c icns "$ICONSET" -o "$ICNS"
echo "$(C $GR '✔') AppIcon.icns built"

# ═══════════════════════════════════════════════════════════
# STEP 3 — Assemble .app bundle
# ═══════════════════════════════════════════════════════════
echo ""
echo "$(C $BL $BOLD)[3/5] Assembling DropBeam.app…$(C $RESET '')"

mkdir -p "$APP_BUNDLE/Contents/MacOS"
mkdir -p "$APP_BUNDLE/Contents/Resources"

cp "$PY_SCRIPT" "$APP_BUNDLE/Contents/Resources/dropbeam.py"
cp "$ICNS"       "$APP_BUNDLE/Contents/Resources/AppIcon.icns"

cat > "$APP_BUNDLE/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleExecutable</key>        <string>DropBeam</string>
  <key>CFBundleIconFile</key>          <string>AppIcon</string>
  <key>CFBundleIdentifier</key>        <string>com.drzmyohtun.dropbeam</string>
  <key>CFBundleName</key>              <string>DropBeam</string>
  <key>CFBundleDisplayName</key>       <string>DropBeam</string>
  <key>CFBundleVersion</key>           <string>2.0</string>
  <key>CFBundleShortVersionString</key><string>2.0</string>
  <key>CFBundlePackageType</key>       <string>APPL</string>
  <key>LSMinimumSystemVersion</key>    <string>11.0</string>
  <key>NSHighResolutionCapable</key>   <true/>
  <key>NSHumanReadableCopyright</key>  <string>© 2025 Dr. ZinMyoTun</string>
</dict></plist>
PLIST

PYTHON_PATH="$(which python3)"
cat > "$APP_BUNDLE/Contents/MacOS/DropBeam" <<LAUNCHER
#!/usr/bin/env bash
SCRIPT="\$(dirname "\$0")/../Resources/dropbeam.py"
osascript <<EOF
tell application "Terminal"
    activate
    set w to do script "clear; $PYTHON_PATH '\$SCRIPT'"
    set current settings of w to settings set "Homebrew"
    set bounds of front window to {100, 80, 980, 620}
end tell
EOF
LAUNCHER
chmod +x "$APP_BUNDLE/Contents/MacOS/DropBeam"
echo "$(C $GR '✔') DropBeam.app assembled"

# ═══════════════════════════════════════════════════════════
# STEP 4 — Stage DMG
# ═══════════════════════════════════════════════════════════
echo ""
echo "$(C $BL $BOLD)[4/5] Staging DMG contents…$(C $RESET '')"

mkdir -p "$DMG_STAGE"
cp -R "$APP_BUNDLE" "$DMG_STAGE/"
ln -s /Applications "$DMG_STAGE/Applications"

cat > "$DMG_STAGE/README.txt" <<README
DropBeam v2.0 — High-Speed iPhone ↔ Mac File Transfer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Created by Dr. ZinMyoTun
GitHub: https://github.com/drzmyohtun

INSTALL
───────
Drag DropBeam.app into the Applications folder, then double-click to launch.

HOW TO USE
──────────
1. Double-click DropBeam.app — Terminal opens automatically
2. Open Safari on your iPhone
3. Type the address shown in Terminal (e.g. http://MacBook-Pro.local:7070)
4. Tap Upload to send files from iPhone → Mac
5. Drop files into ~/Desktop/DropBeam/ to push Mac → iPhone automatically

SPEED OPTIMISATIONS
───────────────────
• 4 MB transfer chunks (vs default 64 KB)
• 8 MB socket send/receive buffers
• TCP_NODELAY for minimal latency
• os.sendfile() zero-copy downloads
• Multi-threaded connection handling

REQUIREMENTS
────────────
• macOS 11+  •  Python 3  •  iPhone with Safari
• Both devices on the same Wi-Fi network
• No third-party Python libraries required

FILES ARE SAVED TO
──────────────────
~/Desktop/DropBeam/
README
echo "$(C $GR '✔') DMG stage ready"

# ═══════════════════════════════════════════════════════════
# STEP 5 — Create DMG
# ═══════════════════════════════════════════════════════════
echo ""
echo "$(C $BL $BOLD)[5/5] Creating DropBeam.dmg…$(C $RESET '')"

hdiutil create \
    -volname   "DropBeam" \
    -srcfolder "$DMG_STAGE" \
    -ov -format UDZO \
    -imagekey  zlib-level=9 \
    "$DMG_PATH" >/dev/null 2>&1

DMG_SIZE=$(du -sh "$DMG_PATH" | cut -f1)
echo "$(C $GR '✔') DropBeam.dmg created  (${DMG_SIZE})"

echo ""
echo "$(C $BL $BOLD)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(C $RESET '')"
echo "$(C $GR $BOLD)  ✔  Build complete! Ready for GitHub.$(C $RESET '')"
echo ""
echo "  $(C $DIM 'DMG :') $DMG_PATH"
echo "  $(C $DIM 'App :') $BUILD_DIR/DropBeam.app"
echo ""
echo "  $(C $BLL '📱 Open on iPhone Safari:')"
LHOST=$(scutil --get LocalHostName 2>/dev/null || hostname -s)
echo "$(C $AM "     http://${LHOST}.local:7070")"
echo "$(C $BL $BOLD)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(C $RESET '')"
echo ""

open -R "$DMG_PATH"
