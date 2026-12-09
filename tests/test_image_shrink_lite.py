import io, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
import image_shrink_lite as s


def make(path, size=(800, 600), mode="RGB", exif=False):
    im = Image.new(mode, size, (200, 30, 30, 128) if mode == "RGBA" else (200, 30, 30))
    kw = {}
    if exif:
        e = Image.Exif(); e[0x0112] = 6; e[0x010F] = "TestCam"  # orientation: rotate 90
        kw["exif"] = e.tobytes()
    im.save(path, **kw)


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def test_webp_default_and_original_untouched(self):
        src = os.path.join(self.d, "a.png"); make(src)
        before = open(src, "rb").read()
        self.assertEqual(s.main([src]), 0)
        self.assertTrue(os.path.exists(os.path.join(self.d, "a.webp")))
        self.assertEqual(open(src, "rb").read(), before)

    def test_resize_only_shrinks(self):
        src = os.path.join(self.d, "b.png"); make(src, (400, 300))
        out = os.path.join(self.d, "out")
        s.main([src, "-o", out, "--to", "jpeg", "--max-width", "200"])
        self.assertEqual(Image.open(os.path.join(out, "b.jpg")).size, (200, 150))
        s.main([src, "-o", out, "--to", "png", "--max-width", "4000"])
        self.assertEqual(Image.open(os.path.join(out, "b.png")).size, (400, 300))

    def test_alpha_to_jpeg_white(self):
        src = os.path.join(self.d, "c.png"); make(src, (10, 10), "RGBA")
        s.main([src, "--to", "jpeg"])
        self.assertEqual(Image.open(os.path.join(self.d, "c.jpg")).mode, "RGB")

    def test_exif_removed_and_rotated(self):
        src = os.path.join(self.d, "d.jpg"); make(src, (80, 40), exif=True)
        s.main([src, "--to", "jpeg", "-o", os.path.join(self.d, "o")])
        im = Image.open(os.path.join(self.d, "o", "d.jpg"))
        self.assertEqual(im.size, (40, 80))
        self.assertFalse(im.info.get("exif"))

    def test_skip_then_overwrite(self):
        src = os.path.join(self.d, "e.png"); make(src)
        s.main([src]); self.assertEqual(s.main([src]), 0)
        self.assertEqual(s.main([src, "--overwrite"]), 0)

    def test_bad_file_does_not_stop_others(self):
        bad = os.path.join(self.d, "bad.png"); open(bad, "w").write("not an image")
        good = os.path.join(self.d, "good.png"); make(good)
        self.assertEqual(s.main([self.d]), 1)
        self.assertTrue(os.path.exists(os.path.join(self.d, "good.webp")))
        self.assertFalse(os.path.exists(os.path.join(self.d, "bad.webp.tmp")))

    def test_errors(self):
        self.assertEqual(s.main(["/no/such.png"]), 2)
        with self.assertRaises(SystemExit):
            s.main([self.d, "--quality", "0"])

    def test_same_name_gets_suffix(self):
        src = os.path.join(self.d, "f.webp"); make(src)
        s.main([src])
        self.assertTrue(os.path.exists(os.path.join(self.d, "f-small.webp")))


if __name__ == "__main__":
    unittest.main()
