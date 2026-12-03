import json, os, sys, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import carousel
from PIL import Image, ImageDraw

def test_render(tmp_path):
    ims = carousel.render("deck.json", str(tmp_path))
    deck = json.load(open("deck.json"))
    assert len(ims) == len(deck["slides"]) == len([f for f in os.listdir(tmp_path) if f.startswith("slide-")])
    assert all(im.size == (1080, 1350) for im in ims)
    assert Image.open(tmp_path / "slide-01.png").getpixel((5, 5)) == (16, 20, 24)

def test_fit_shrinks_and_wraps():
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f, lines, lh = carousel.fit(d, "word " * 30, carousel.json.load(open("deck.json"))["theme"]["font"], 800, 400, 80)
    assert f.size < 80 and all(d.textlength(l, font=f) <= 800 for l in lines) and len(lines) * lh <= 400

def test_overflow_raises():
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    with pytest.raises(ValueError):
        carousel.fit(d, "word " * 400, "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 300, 100, 60)
