# tools/art/render.py が描き出した PNG を assets/art/ に置く(README の見出しは docs/hero.png、アイコンは assets/art/icon.png)。
# 使い方: python tools/art/pack.py <render.py の出力フォルダ> [--hero <blendkit の hero.py>]
#   car  → そのまま(画面の 4 倍。144 px = 画面の 36 px)
#   deep → そのまま(512 px 四方。道の下に薄く重ねて、道より遅く流す)
#   --hero を付けると、promo-hero.png / promo-icon.png から hero.py で見出しとアイコンを組む(字体は hero.py の側にある)
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "art"
C_AMBER = "#FFB84D"
BG = "#1D232D,#0E1116"  # 板の地(明るい方)と背景の色


def save(im, name):
    p = OUT / f"{name}.png"
    im.save(p, optimize=True)
    print(name, im.size, p.stat().st_size)


def main():
    src = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    save(Image.open(src / "car.png").convert("RGBA"), "car")
    save(Image.open(src / "deep.png").convert("RGB"), "deep")
    if "--hero" in sys.argv:
        hero = sys.argv[sys.argv.index("--hero") + 1]
        py = sys.executable
        subprocess.run([py, hero, "hero", str(src / "promo-hero.png"), str(ROOT / "docs" / "hero.png"), "--title", "Steer",
                        "--title2", "Row", "--tag", "10 キーがハンドルの目盛り", "--sub", "ブラウザで遊べる上から見たタイムアタック",
                        "--accent", C_AMBER, "--bg", BG], check=True)
        subprocess.run([py, hero, "icon", str(src / "promo-icon.png"), str(OUT / "icon.png"), "--accent", C_AMBER, "--bg", BG,
                        "--size", "256"], check=True)
        print("hero", (ROOT / "docs" / "hero.png").stat().st_size, "icon", (OUT / "icon.png").stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
