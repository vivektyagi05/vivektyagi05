"""Re-draws the static artwork in assets/. Run:  python scripts/build_assets.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from teddy import art

if __name__ == "__main__":
    print("assets generated ->", art.build_all())
    try:  # the social preview must be a PNG to upload on GitHub
        import cairosvg
        cairosvg.svg2png(url="assets/social-preview.svg", write_to="assets/social-preview.png", output_width=1280)
        print("social-preview.png written")
    except ImportError:
        print("tip: pip install cairosvg to also export assets/social-preview.png")
