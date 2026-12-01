#!/usr/bin/env python3
"""Tests for media/face-thumbnail. No network. Layout tests are skipped when Pillow is not installed.
Run: python3 -m unittest discover -s tests -v"""
import importlib.util, io, json, os, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "media", "face-thumbnail", "scripts", "face_thumbnail.py")
spec = importlib.util.spec_from_file_location("face_thumbnail", SCRIPT)
ft = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ft)

try:
    from PIL import Image
    PILLOW = True
except ImportError:
    PILLOW = False

def read(path):
    with open(path, "rb") as f:
        return f.read()


def dims(path):
    with Image.open(path) as img:
        return img.size


CFG = dict(ft.DEFAULTS, trained_model_id="model-1", reference_image_urls=["https://example.com/a.jpg"])
SPEC = dict(title=["The steering committee", "*is theatre"], scene="he sits in an empty theatre", slug="copil")


class Fake:
    """A context with no network: each service is a canned answer or an exception."""

    def __init__(self, folder, pro=None, model=None, verdicts=None, vision=True, bank=3, layout_failures=0, deadline=10 ** 12, cfg=CFG):
        self.cfg, self.calls, self.folder = cfg, [], folder
        self.state = ft.State(os.path.join(folder, "state.json"))
        self._pro, self._model, self._verdicts, self._vision, self._failures = pro, model, list(verdicts or []), vision, layout_failures
        self.deadline = deadline
        self.bank = os.path.join(folder, "bank")
        os.makedirs(self.bank, exist_ok=True)
        for i in range(bank):
            with open(os.path.join(self.bank, "p%02d.jpg" % i), "wb") as f:
                f.write(b"photo%d" % i)

    def now(self):
        return 0

    def is_image(self, data):
        return data != b"broken"

    def _play(self, name, value):
        self.calls.append(name)
        if isinstance(value, Exception):
            raise value
        return value or []

    def generate_pro(self, prompt):
        return self._play("pro", self._pro)

    def generate_model(self, prompt):
        return self._play("model", self._model)

    def vision_ready(self):
        if isinstance(self._vision, Exception):
            raise self._vision
        return self._vision

    def check(self, data):
        v = self._verdicts.pop(0) if self._verdicts else (True, "")
        if isinstance(v, Exception):
            raise v
        return v

    def compose(self, photo, spec, plain_backdrop):
        if self._failures:
            self._failures -= 1
            raise RuntimeError("layout")
        return self._write("out.jpg", photo)

    def card(self, spec):
        return self._write("card.jpg", b"card")

    def _write(self, name, data):
        path = os.path.join(self.folder, name)
        with open(path, "wb") as f:
            f.write(data)
        return path


class Titles(unittest.TestCase):
    def test_three_lines_at_most_and_one_banner(self):
        self.assertEqual(ft.clean_title("One|*Two|*Three|Four"), ["One", "*Two", "Three"])

    def test_banner_added_when_missing(self):
        self.assertEqual(ft.clean_title("One|Two|Three"), ["One", "*Two", "Three"])
        self.assertEqual(ft.clean_title("Alone"), ["*Alone"])

    def test_long_dashes_become_commas_and_lines_are_cut(self):
        self.assertEqual(ft.clean_title("Stop — now"), ["*Stop, now"])
        self.assertEqual(len(ft.clean_title("x" * 80)[0].strip("*")), 26)

    def test_empty_title_is_refused(self):
        with self.assertRaises(ValueError):
            ft.clean_title(" | * | ")


class Colours(unittest.TestCase):
    def test_same_slug_same_colour(self):
        self.assertEqual(ft.pick_color(CFG, "my-post"), ft.pick_color(CFG, "my-post"))
        self.assertIn(ft.pick_color(CFG, "my-post"), CFG["colors"])

    def test_every_colour_is_reachable(self):
        self.assertEqual({ft.pick_color(CFG, "post-%d" % i) for i in range(200)}, set(CFG["colors"]))

    def test_prompts_carry_subject_colour_and_rules(self):
        cfg = dict(CFG, subject="Round glasses, short beard.", extra_rules="Never a hat.")
        p = ft.prompt_pro(cfg, "he juggles  with\nclocks.", "slug")
        self.assertIn("Round glasses, short beard.", p)
        self.assertIn("he juggles with clocks", p)
        self.assertIn(ft.pick_color(cfg, "slug"), p)
        self.assertIn("No text, no letters, no logos", p)
        self.assertTrue(p.endswith("Never a hat."))


class Chain(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def go(self, **k):
        ctx = Fake(self.d, **k)
        return ctx, ft.chain(ctx, SPEC)

    def test_first_accepted_photo_wins(self):
        ctx, r = self.go(pro=[b"a", b"b"])
        self.assertEqual((r["stage"], ctx.calls, r["notes"]), ("pro", ["pro"], []))
        self.assertEqual(read(r["file"]), b"a")

    def test_second_photo_used_when_first_is_rejected(self):
        ctx, r = self.go(pro=[b"a", b"b"], verdicts=[(False, "hands: six fingers"), (True, "")])
        self.assertEqual(r["stage"], "pro")
        self.assertEqual(read(r["file"]), b"b")
        self.assertIn("pro rejected: hands: six fingers", r["notes"])

    def test_all_rejected_goes_to_the_bank_not_to_the_cheaper_model(self):
        ctx, r = self.go(pro=[b"a", b"b"], verdicts=[(False, "logo"), (False, "text")], model=[b"m"])
        self.assertEqual((r["stage"], ctx.calls), ("bank", ["pro"]))

    def test_service_down_falls_back_to_trained_model(self):
        ctx, r = self.go(pro=ft.Unavailable("502"), model=[b"m"])
        self.assertEqual((r["stage"], ctx.calls), ("model", ["pro", "model"]))

    def test_no_trained_model_configured_skips_that_stage(self):
        ctx, r = self.go(pro=ft.Unavailable("502"), model=[b"m"], cfg=dict(CFG, trained_model_id=""))
        self.assertEqual((r["stage"], ctx.calls), ("bank", ["pro"]))

    def test_out_of_credits_is_reported_and_falls_back(self):
        ctx, r = self.go(pro=ft.OutOfCredits("balance"), model=ft.OutOfCredits("balance"))
        self.assertEqual(r["stage"], "bank")
        self.assertTrue(any("not enough credits" in n for n in r["notes"]))

    def test_no_vision_means_no_generation_at_all(self):
        ctx, r = self.go(pro=[b"a"], vision=False)
        self.assertEqual((r["stage"], ctx.calls), ("bank", []))
        ctx, r = self.go(pro=[b"a"], vision=OSError("down"))
        self.assertEqual((r["stage"], ctx.calls), ("bank", []))

    def test_a_failing_check_rejects_the_photo(self):
        ctx, r = self.go(pro=[b"a"], verdicts=[OSError("timeout")])
        self.assertEqual(r["stage"], "bank")

    def test_unreadable_file_is_skipped(self):
        ctx, r = self.go(pro=[b"broken", b"b"])
        self.assertEqual(read(r["file"]), b"b")

    def test_empty_bank_ends_with_the_card(self):
        ctx, r = self.go(pro=ft.Unavailable("x"), model=ft.Unavailable("x"), bank=0)
        self.assertEqual(r["stage"], "card")
        self.assertIn("bank empty", r["notes"])

    def test_out_of_time_skips_generation(self):
        ctx, r = self.go(pro=[b"a"], deadline=-1)
        self.assertEqual(ctx.calls, [])
        self.assertEqual(r["stage"], "bank")

    def test_bank_rotates_before_repeating(self):
        ctx = Fake(self.d, bank=4)
        self.assertEqual(len({ft.bank_photo(ctx)[0] for _ in range(4)}), 4)


class Verdict(unittest.TestCase):
    GOOD = dict(hands=True, text=False, logo=False, lookalike=False, deformed=False, subject=True, note="fine")

    def test_clean_answer_passes(self):
        self.assertEqual(ft.verdict(self.GOOD)[0], True)

    def test_each_defect_fails(self):
        for key, bad in (("hands", False), ("text", True), ("logo", True), ("lookalike", True), ("deformed", True), ("subject", False)):
            self.assertFalse(ft.verdict(dict(self.GOOD, **{key: bad}))[0], key)

    def test_missing_or_odd_values_count_as_defects(self):
        self.assertFalse(ft.verdict({})[0])
        self.assertFalse(ft.verdict(dict(self.GOOD, hands="yes"))[0])


@unittest.skipUnless(PILLOW, "Pillow not installed")
class Layout(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def photo(self, size=(900, 600), colour="teal"):
        buf = io.BytesIO()
        Image.new("RGB", size, colour).save(buf, "JPEG")
        return buf.getvalue()

    def test_compose_makes_a_1200x675_jpeg_from_any_photo_shape(self):
        for size in ((900, 600), (600, 900), (768, 768)):
            out = ft.compose(self.photo(size), ["Hello", "*World"], CFG, "vivid orange", os.path.join(self.d, "o.jpg"), browser=False)
            self.assertEqual(dims(out), (1200, 675))

    def test_title_side_takes_the_brand_colour_when_backdrop_is_not_plain(self):
        out = ft.compose(self.photo(), ["Hello", "*World"], CFG, "vivid orange", os.path.join(self.d, "o.jpg"), browser=False)
        with Image.open(out) as img:
            r, g, b = img.convert("RGB").getpixel((10, 10))
        self.assertTrue(r > 200 and 90 < g < 160 and b < 80, (r, g, b))

    def test_card_needs_no_photo(self):
        out = ft.card(["Only", "*a title"], CFG, "vivid cobalt blue", os.path.join(self.d, "c.jpg"), browser=False)
        self.assertEqual(dims(out), (1200, 675))

    def test_command_line_compose_and_card(self):
        p = os.path.join(self.d, "me.jpg")
        with open(p, "wb") as f:
            f.write(self.photo())
        out = os.path.join(self.d, "sub", "t.jpg")
        self.assertEqual(ft.main(["compose", "--photo", p, "--title", "Hi|*there", "--out", out, "--no-browser"]), 0)
        self.assertEqual(dims(out), (1200, 675))
        self.assertEqual(ft.main(["card", "--title", "Hi|*there", "--out", out, "--no-browser", "--color", "vivid emerald green"]), 0)

    def test_is_image_refuses_small_and_broken_files(self):
        self.assertTrue(ft.is_image(self.photo()))
        self.assertFalse(ft.is_image(self.photo((200, 200))))
        self.assertFalse(ft.is_image(b"not an image"))


class Config(unittest.TestCase):
    def test_example_config_loads_and_has_no_personal_data(self):
        path = os.path.join(ROOT, "media", "face-thumbnail", "config.example.json")
        cfg = ft.load_config(path)
        self.assertEqual(set(cfg) - set(ft.DEFAULTS), set())
        self.assertEqual(cfg["reference_image_urls"], [])
        self.assertEqual(cfg["trained_model_id"], "")


if __name__ == "__main__":
    unittest.main()
