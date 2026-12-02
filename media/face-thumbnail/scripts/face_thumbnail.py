#!/usr/bin/env python3
"""face_thumbnail.py: article and video thumbnails (1200x675) with the same face every time and a big title.

Commands
  compose  --photo me.jpg --title "First line|*Banner line|Third line" --out thumb.jpg
      Lays out a photo you already have. No API key, no network needed (Pillow only).
  card     --title "..." --out thumb.jpg
      No photo at all: a plain drawn card in the brand colour. The last-resort fallback.
  generate --slug my-post --title "..." --scene "he sits alone in an empty theatre, bored face" --out thumb.jpg
      Generates the photo with PhotoGPT from reference photos, has a vision model check it
      (hands, stray text, logos, lookalikes), then lays it out. Falls back, in order, to a trained
      face model, a folder of approved photos, and the drawn card. A broken image service must
      never block a publication: this command always ends with a file.
      Prints one JSON line: {"file": ..., "stage": "pro|model|bank|card", "notes": [...]}.

All commands accept --config config.json (see config.example.json).
Environment for `generate`: PHOTOGPT_API_KEY and OPENAI_API_KEY. Nothing is read from disk for credentials.
"""
import argparse, base64, glob, hashlib, html, io, json, os, random, re, shutil, subprocess, sys, tempfile, time, urllib.request

DEFAULTS = {
    "brand": "example.com",
    "colors": {"vivid orange": "#ff7a1a", "vivid magenta pink": "#d81b7a", "vivid cobalt blue": "#0b55d9", "vivid emerald green": "#0a9a5f"},
    "ai_badge": "AI",
    "font": "",
    "subject": "Describe the face here: hair, glasses, beard, eye colour, approximate age.",
    "subject_short": "a person",
    "extra_rules": "",
    "reference_image_urls": [],
    "trained_model_id": "",
    "pro_model": "nanobanana-pro",
    "photo_bank": "",
    "vision_model": "gpt-5.5",
    "state_file": "~/.face_thumbnail/state.json",
}
RULES = (" Square composition. Exactly five fingers on every visible hand, natural anatomy, normal head-to-body proportions, coherent objects. "
         "Every other person has a clearly different face and does not resemble the main person, never show a second copy of the main person. "
         "No text, no letters, no logos, no brand marks, no watermark, no flags, no whiteboard, no sticky notes, no real-world vehicle model, no famous character.")
BANNER, INK_DARK = "#231a2c", "#231a2c"


class OutOfCredits(Exception):
    pass


class Unavailable(Exception):
    pass


def load_config(path):
    cfg = dict(DEFAULTS)
    if path:
        with open(path, encoding="utf-8") as f:
            cfg.update(json.load(f))
    if not cfg["colors"]:
        raise ValueError("config: at least one colour is required")
    return cfg


# ---------- text ----------
def clean_title(text):
    """'A|*B|C' -> at most three lines of 26 characters, exactly one of them marked '*' (the banner)."""
    lines = []
    for raw in text.split("|"):
        line = re.sub(r"\s+", " ", re.sub("[—–]", ",", raw)).replace(" ,", ",").strip()
        banner = line.startswith("*")
        line = line.strip("* ")[:26].strip()
        if line:
            lines.append(("*" if banner else "") + line)
    lines = lines[:3]
    if not lines:
        raise ValueError("empty title")
    seen = False
    for i, line in enumerate(lines):
        if line.startswith("*"):
            if seen:
                lines[i] = line[1:]
            seen = True
    if not seen:
        i = min(1, len(lines) - 1)
        lines[i] = "*" + lines[i]
    return lines


def pick_color(cfg, slug):
    """Same slug, same colour: a regenerated thumbnail keeps its background."""
    names = sorted(cfg["colors"])
    return names[int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(names)]


def clean_scene(text):
    return re.sub(r"\s+", " ", re.sub("[—–]", ",", text)).strip()[:500]


def prompt_pro(cfg, scene, slug):
    return ("Photorealistic image. The main person is the exact same person as in the reference photos: preserve their identity precisely. %s "
            "Ignore the clothes and backgrounds of the references. Expressive comic photo in the spirit of a bright video thumbnail: %s. "
            "Seamless studio backdrop in flat %s, the whole background and floor are this single flat color with no gradient and nothing else, "
            "subject large in the frame, waist-up or three-quarter, placed slightly right of center, left edge of the picture completely empty and plain, "
            "crisp studio light, saturated colors." % (cfg["subject"], clean_scene(scene).rstrip("."), pick_color(cfg, slug))
            + RULES + (" " + cfg["extra_rules"] if cfg["extra_rules"] else ""))


def prompt_model(cfg, scene, slug):
    return ("Expressive studio photo of %s, alone, %s. Flat %s seamless backdrop, waist-up, placed slightly right of center, crisp studio light, photorealistic."
            % (cfg["subject_short"], clean_scene(scene).rstrip("."), pick_color(cfg, slug))
            + RULES + (" " + cfg["extra_rules"] if cfg["extra_rules"] else ""))


# ---------- state (photo bank rotation) ----------
class State:
    def __init__(self, path):
        self.path = os.path.expanduser(path)

    def read(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def write(self, **values):
        data = dict(self.read(), **values)
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(self.path + ".tmp", self.path)


def bank_photo(ctx):
    """A photo from the approved folder, avoiding the ones used recently."""
    folder = ctx.bank
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith((".jpg", ".jpeg", ".png"))) if folder and os.path.isdir(folder) else []
    if not files:
        return None
    used = ctx.state.read().get("bank", [])
    free = [f for f in files if f not in used] or [f for f in files if f not in used[-len(files) // 2:]] or files
    name = random.choice(free)
    ctx.state.write(bank=(used + [name])[-30:])
    with open(os.path.join(folder, name), "rb") as f:
        return name, f.read()


# ---------- the chain ----------
def is_image(data):
    try:
        from PIL import Image
        img = Image.open(io.BytesIO(data))
        img.verify()
        return min(img.size) >= 500
    except Exception:
        return False


def chain(ctx, spec):
    """pro model -> trained model -> photo bank -> drawn card. Returns {"file", "stage", "notes"}; never raises for a service failure."""
    notes = []

    def attempt(name, produce, prompt):
        """None: nothing produced (try the next stage). False: produced but rejected. Path: accepted."""
        if ctx.now() > ctx.deadline:
            notes.append(name + ": out of time")
            return None
        try:
            batch = produce(prompt)
        except OutOfCredits as e:
            notes.append("%s: not enough credits (%s)" % (name, e))
            return None
        except Exception as e:
            notes.append("%s: %s %s" % (name, type(e).__name__, e))
            return None
        for data in batch:
            if not ctx.is_image(data):
                notes.append(name + ": unreadable file")
                continue
            try:
                ok, why = ctx.check(data)
            except Exception as e:
                ok, why = False, "check failed %r" % e
            if not ok:
                notes.append("%s rejected: %s" % (name, why))
                continue
            try:
                return ctx.compose(data, spec, True)
            except Exception as e:
                notes.append("%s: layout %r" % (name, e))
        return False if batch else None

    try:
        can_see = ctx.vision_ready()
    except Exception as e:
        can_see = False
        notes.append("vision: %r" % e)
    if can_see:
        out = attempt("pro", ctx.generate_pro, prompt_pro(ctx.cfg, spec["scene"], spec["slug"]))
        if out:
            return dict(file=out, stage="pro", notes=notes)
        if out is None and ctx.cfg["trained_model_id"]:
            out = attempt("model", ctx.generate_model, prompt_model(ctx.cfg, spec["scene"], spec["slug"]))
            if out:
                return dict(file=out, stage="model", notes=notes)
    else:
        notes.append("vision check unavailable: nothing generated")  # an unchecked AI photo is never published
    try:
        picked = bank_photo(ctx)
        if picked:
            notes.append("bank: " + picked[0])
            return dict(file=ctx.compose(picked[1], spec, False), stage="bank", notes=notes)
        notes.append("bank empty")
    except Exception as e:
        notes.append("bank: %r" % e)
    return dict(file=ctx.card(spec), stage="card", notes=notes)


# ---------- layout ----------
def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def is_light(c):
    return (c[0] * 299 + c[1] * 587 + c[2] * 114) / 1000 > 165


def background(photo, plain_backdrop, tint):
    """Photo on the right, room for the title on the left. Returns (canvas, average colour under the title)."""
    from PIL import Image, ImageFilter
    img = Image.open(io.BytesIO(photo)).convert("RGB")
    side = min(img.size)  # centre crop to a square
    left, top = (img.size[0] - side) // 2, (img.size[1] - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((675, 675), Image.LANCZOS)
    canvas = Image.new("RGB", (1200, 675), tint)
    if plain_backdrop:  # studio backdrop: stretch its left edge under the title
        col = img.crop((1, 0, 3, 675)).resize((40, 675)).filter(ImageFilter.GaussianBlur(5)).crop((18, 0, 20, 675))
        canvas.paste(col.resize((527, 675)), (0, 0))
        fill, fade = col.resize((675, 675)), 60
    else:
        fill, fade = Image.new("RGB", (675, 675), tint), 130
    mask = Image.new("L", (675, 675), 255)
    for x in range(fade):
        mask.paste(int(255 * x / fade), (x, 0, x + 1, 675))
    canvas.paste(Image.composite(img, fill, mask), (525, 0))
    return canvas, canvas.crop((0, 200, 300, 475)).resize((1, 1)).getpixel((0, 0))


def font_size(line):
    return min(118, int((1120 if line[0] == "*" else 1230) / max(1, len(line.strip("*")))))


def find_chrome():
    if os.environ.get("CHROME_BIN"):
        return os.environ["CHROME_BIN"]
    for name in ("chrome-headless-shell", "chromium", "chromium-browser", "google-chrome", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    found = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))
    return found[-1] if found else ""


def layout_chrome(base, lines, cfg, ink, ai, out):
    """Best quality: headless Chrome with the Anton typeface (needs network for the font)."""
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("no chrome")
    with tempfile.TemporaryDirectory() as d:
        base.save(os.path.join(d, "b.png"))
        spans = "".join('<div><span class="%s" style="font-size:%dpx">%s</span></div>' % ("b" if l[0] == "*" else "l", font_size(l), html.escape(l.strip("*"))) for l in lines)
        badge = '<div class="i">%s</div>' % html.escape(cfg["ai_badge"]) if ai and cfg["ai_badge"] else ""
        page = ('<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Anton&display=block" rel="stylesheet"><style>*{margin:0;box-sizing:border-box}'
                'body{width:1200px;height:675px;overflow:hidden;background:url(b.png);line-height:1.14;font-family:Anton,"DejaVu Sans Condensed",sans-serif;text-transform:uppercase}'
                ".t{position:absolute;left:44px;top:50%%;transform:translateY(-52%%);width:690px}.l{color:%s;text-shadow:%s}"
                ".b{display:inline-block;background:%s;color:#fff;padding:2px 24px 8px;margin:10px 0 26px -10px;transform:rotate(-2deg);box-shadow:0 10px 24px rgba(0,0,0,.25)}"
                ".s{position:absolute;left:46px;bottom:26px;font:700 20px Arial,sans-serif;color:%s;text-transform:none}"
                ".i{position:absolute;right:8px;bottom:8px;background:rgba(20,10,18,.45);color:#fff;font:700 10px/1 Arial,sans-serif;padding:3px 4px;border-radius:4px}</style>"
                '<div class="t">%s</div><div class="s">%s</div>%s'
                % (ink, "none" if ink != "#fff" else "0 4px 14px rgba(0,0,0,.28)", BANNER, ink, spans, html.escape(cfg["brand"]), badge))
        with open(os.path.join(d, "p.html"), "w", encoding="utf-8") as f:
            f.write(page)
        shot = os.path.join(d, "s.png")
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--window-size=1200,675",
                        "--virtual-time-budget=8000", "--screenshot=" + shot, "file:///" + os.path.join(d, "p.html").replace(os.sep, "/").lstrip("/")],
                       capture_output=True, timeout=60)
        from PIL import Image
        img = Image.open(shot).convert("RGB")
        if img.size != (1200, 675) or len(img.resize((60, 34)).getcolors(4000) or range(99)) < 4:
            raise RuntimeError("empty capture")
        img.save(out, quality=90)


def layout_pillow(base, lines, cfg, ink, ai, out):
    """Fallback without a browser: Pillow, with the font given in the config or a system one."""
    from PIL import ImageDraw, ImageFont

    def font(size):
        for path in (cfg["font"], "DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
            if path:
                try:
                    return ImageFont.truetype(os.path.expanduser(path), size)
                except OSError:
                    pass
        return ImageFont.load_default(size)

    draw = ImageDraw.Draw(base)
    y = 330 - 62 * len(lines)
    for line in lines:
        text, size = line.strip("*").upper(), 96
        while size > 24 and draw.textlength(text, font=font(size)) > 600:
            size -= 4
        if line[0] == "*":
            draw.rectangle((34, y, 34 + draw.textlength(text, font=font(size)) + 40, y + size * 1.3), fill=BANNER)
        draw.text((54 if line[0] == "*" else 46, y + size * .06), text, font=font(size), fill="#fff" if line[0] == "*" else ink)
        y += int(size * 1.42)
    draw.text((46, 628), cfg["brand"], font=font(20), fill=ink)
    if ai and cfg["ai_badge"]:
        draw.text((1170, 656), cfg["ai_badge"], font=font(10), fill="#fff")
    base.save(out, quality=90)


def lay_out(base, lines, cfg, under_title, ai, out, browser=True):
    ink = INK_DARK if is_light(under_title) else "#fff"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if browser:
        try:
            layout_chrome(base.copy(), lines, cfg, ink, ai, out)
            return out
        except Exception:
            pass
    layout_pillow(base, lines, cfg, ink, ai, out)
    return out


def compose(photo, lines, cfg, color_name, out, plain_backdrop=False, ai=False, browser=True):
    canvas, under = background(photo, plain_backdrop, rgb(cfg["colors"][color_name]))
    return lay_out(canvas, lines, cfg, under, ai, out, browser)


def card(lines, cfg, color_name, out, browser=True):
    from PIL import Image, ImageDraw
    c = rgb(cfg["colors"][color_name])
    canvas = Image.new("RGB", (1200, 675), c)
    draw = ImageDraw.Draw(canvas)
    for k, r in enumerate((420, 310, 200, 90)):
        draw.ellipse((960 - r, 340 - r, 960 + r, 340 + r), outline=tuple(min(255, v + 18 * (k + 1)) for v in c), width=10)
    return lay_out(canvas, lines, cfg, c, False, out, browser)


# ---------- real services ----------
class Context:
    API = "https://developer.photogptai.com/api"
    QUESTION = ("You are checking an AI-generated photo before publication. The expected subject is %s. Work in order, looking at the edges and the background too, "
                'then answer in strict JSON with these keys: "hands_seen": for each visible hand of each person, "who, where: ok" or the defect (missing, extra or fused finger, '
                'badly attached hand, impossible posture); "objects": computers, clothes, vehicles, posters and badges, flagging any brand, logo even partial, flag, crest, '
                'real vehicle model or famous character; "faces": every other person visible, with "different" or "resembles the subject"; "physics": physical inconsistencies '
                '(an arm through an object, a cut body, a floating object, a ghost face), or empty; "readable_text": readable text or letters, or empty. Conclude with: '
                '"hands": true if every sharp hand is correct, "text": true if there is readable text, "logo": true if there is a brand, logo, flag, crest, real vehicle or famous '
                'character, "lookalike": true if another person clearly resembles the subject, "deformed": true if a face, a body or the physics of the scene is clearly wrong, '
                '"subject": true if the expected subject is the main character, "note": one sentence. A deliberately absurd or whimsical scene is not a defect. '
                "Do not invent defects in blurry areas.")

    def __init__(self, cfg, spec, out, seconds=420, browser=True):
        self.cfg, self.spec, self.out, self.browser = cfg, spec, out, browser
        self.state, self.bank = State(cfg["state_file"]), os.path.expanduser(cfg["photo_bank"]) if cfg["photo_bank"] else ""
        self.deadline = time.time() + seconds

    def now(self):
        return time.time()

    def is_image(self, data):
        return is_image(data)

    def api(self, method, path, body=None):
        # curl on purpose: the service sits behind a bot filter that rejects urllib. The key goes through stdin, never the command line.
        headers = 'header = "Authorization: Bearer %s"\nheader = "API-Version: 1"\nheader = "Content-Type: application/json"\n' % os.environ.get("PHOTOGPT_API_KEY", "")
        cmd = ["curl", "-s", "-m", "60", "-X", method, "-K", "-", self.API + path]
        if body is not None:
            cmd += ["--data-raw", json.dumps(body)]
        raw = subprocess.run(cmd, input=headers, capture_output=True, text=True, timeout=90).stdout
        try:
            answer = json.loads(raw)
        except ValueError:
            raise Unavailable("unreadable answer " + raw[:80])
        if answer.get("status") != "OK":
            msg = " ".join(str(answer.get(k) or "") for k in ("message", "err", "reason", "result"))[:200]
            raise (OutOfCredits if re.search(r"credit|insufficient|balance|payment", msg, re.I) else Unavailable)(msg)
        return answer["result"]

    def generate(self, body, limit):
        for k in range(8):  # the account allows a few simultaneous jobs only
            try:
                job = self.api("POST", "/images/generation", body)["jobId"]
                break
            except Unavailable as e:
                if "maximum number of active" not in str(e) or k == 7:
                    raise
                time.sleep(12)
        end = time.time() + limit
        while time.time() < end:
            time.sleep(6)
            try:
                job_state = self.api("GET", "/jobs/" + job)
            except Unavailable:
                continue
            if job_state.get("status") in ("success", "completed"):
                return [subprocess.run(["curl", "-s", "-m", "60", i["url"]], capture_output=True, timeout=90).stdout for i in job_state.get("images") or []]
            if job_state.get("status") in ("failed", "error"):
                msg = str(job_state.get("error") or job_state.get("errorCode"))
                raise (OutOfCredits if re.search("credit", msg, re.I) else Unavailable)(msg)
        raise Unavailable("timed out")

    def generate_pro(self, prompt):
        if not self.cfg["reference_image_urls"]:
            raise Unavailable("no reference_image_urls in the config")
        return self.generate(dict(modelID=self.cfg["pro_model"], prompt=prompt, aspectRatio="1:1", numImages=2,
                                  referenceImageURLs=self.cfg["reference_image_urls"], options=dict(gemini=dict(imageSize="2K"))), 200)

    def generate_model(self, prompt):
        return self.generate(dict(modelID=self.cfg["trained_model_id"], prompt=prompt, width=1024, height=1024, numImages=2, steps=100, enhanceFace=True), 180)

    def ask(self, data, text):
        body = dict(model=self.cfg["vision_model"], response_format=dict(type="json_object"), messages=[dict(role="user", content=[
            dict(type="text", text=text), dict(type="image_url", image_url=dict(url="data:image/jpeg;base64," + base64.b64encode(data).decode(), detail="high"))])])
        req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", ""), "Content-Type": "application/json"})
        return json.loads(json.loads(urllib.request.urlopen(req, timeout=90).read())["choices"][0]["message"]["content"])

    def vision_ready(self):
        from PIL import Image
        buf = io.BytesIO()
        Image.new("RGB", (64, 64), "red").save(buf, "JPEG")
        return "color" in self.ask(buf.getvalue(), 'Answer in JSON: {"color": "..."}')

    def check(self, data):
        return verdict(self.ask(data, self.QUESTION % self.cfg["subject_short"]))

    def compose(self, photo, spec, plain_backdrop):
        return compose(photo, spec["title"], self.cfg, pick_color(self.cfg, spec["slug"]), self.out, plain_backdrop, ai=True, browser=self.browser)

    def card(self, spec):
        return card(spec["title"], self.cfg, pick_color(self.cfg, spec["slug"]), self.out, self.browser)


def verdict(answer):
    """Strict reading of the vision answer: a missing or odd value counts as a defect."""
    defects = [name for name, bad in (("hands", answer.get("hands") is not True), ("text", answer.get("text") is not False), ("logo", answer.get("logo") is not False),
                                      ("lookalike", answer.get("lookalike") is not False), ("deformed", answer.get("deformed") is not False),
                                      ("subject missing", answer.get("subject") is not True)) if bad]
    return not defects, ", ".join(defects) + ": " + str(answer.get("note"))[:160]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("compose", "card", "generate"):
        p = sub.add_parser(name)
        p.add_argument("--title", required=True, help='lines separated by "|", the banner line starts with "*"')
        p.add_argument("--out", required=True)
        p.add_argument("--config", default="")
        p.add_argument("--slug", default="", help="stable identifier of the post: it picks the colour")
        p.add_argument("--color", default="", help="force one of the colour names of the config")
        p.add_argument("--no-browser", action="store_true", help="skip headless Chrome, lay out with Pillow")
        if name == "compose":
            p.add_argument("--photo", required=True)
            p.add_argument("--plain-backdrop", action="store_true", help="the photo has a flat studio backdrop: extend it under the title")
            p.add_argument("--ai", action="store_true", help="the photo is AI-generated: show the badge")
        if name == "generate":
            p.add_argument("--scene", required=True, help="one sentence in English: the subject, an action, one or two props, a facial expression")
            p.add_argument("--seconds", type=int, default=420)
    a = parser.parse_args(argv)
    cfg = load_config(a.config)
    lines = clean_title(a.title)
    slug = a.slug or re.sub("[^a-z0-9]+", "-", " ".join(lines).lower()).strip("-")
    if a.color:
        if a.color not in cfg["colors"]:
            parser.error("unknown colour %r (config has: %s)" % (a.color, ", ".join(sorted(cfg["colors"]))))
        cfg = dict(cfg, colors={a.color: cfg["colors"][a.color]})
    color = pick_color(cfg, slug)
    browser = not a.no_browser
    if a.cmd == "compose":
        with open(a.photo, "rb") as f:
            photo = f.read()
        result = dict(file=compose(photo, lines, cfg, color, a.out, a.plain_backdrop, a.ai, browser), stage="photo", notes=[])
    elif a.cmd == "card":
        result = dict(file=card(lines, cfg, color, a.out, browser), stage="card", notes=[])
    else:
        spec = dict(title=lines, scene=clean_scene(a.scene), slug=slug)
        if not spec["scene"]:
            parser.error("empty scene")
        result = chain(Context(cfg, spec, a.out, a.seconds, browser), spec)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
