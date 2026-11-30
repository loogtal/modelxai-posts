"""Render posts.json into 1080x1350 IG images. Usage: python3 render.py posts.json out_dir"""
import html, json, pathlib, subprocess, sys
from string import Template

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# pillar -> (background, text, accent, corner label)
THEMES = {
    "A": ("#1c1718", "#fbf8f7", "#e0939f", "นางแบบ × AI"),
    "B": ("#fbf8f7", "#1c1718", "#9e4f5c", "เซฟไว้ใช้"),
    "C": ("#f3e4e4", "#1c1718", "#9e4f5c", "ผลงาน"),
    "D": ("#9e4f5c", "#fbf8f7", "#f3e4e4", "บริการ"),
}
PAGE = Template("""<meta charset="utf-8"><style>
html,body{margin:0;width:1080px;height:1350px;background:$bg;color:$fg;font-family:"Sukhumvit Set","Thonburi",sans-serif}
.p{box-sizing:border-box;height:100%;padding:96px;display:flex;flex-direction:column;justify-content:space-between}
.top,.bot{display:flex;justify-content:space-between;font-size:30px;font-weight:600}
.top span:first-child{letter-spacing:.12em}.top span:last-child,.bot span:last-child{color:$ac}
h1{font-size:${size}px;line-height:1.22;margin:0 0 36px;font-weight:700}
p{font-size:44px;line-height:1.45;margin:0;color:$ac;font-weight:600}
</style><div class="p"><div class="top"><span>MODEL × AI STUDIO</span><span>$label</span></div>
<div><h1>$hook</h1><p>$sub</p></div><div class="bot"><span>@modelxai.studio</span><span>$date</span></div></div>""")

posts = json.loads(pathlib.Path(sys.argv[1]).read_text())
out = pathlib.Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True)
tmp = out / "_page.html"
for p in posts:
    bg, fg, ac, label = THEMES[p["pillar"]]
    longest = max(len(line) for line in p["hook"].split("\n"))
    size = 120 if longest <= 14 else 100 if longest <= 20 else 84  # ponytail: char-count heuristic, Thai marks inflate counts slightly
    d = p["date"].split("-")
    tmp.write_text(PAGE.substitute(bg=bg, fg=fg, ac=ac, label=label, size=size,
        hook=html.escape(p["hook"]).replace("\n", "<br>"), sub=html.escape(p["sub"]),
        date=f"{int(d[2])}.{int(d[1])}"), encoding="utf-8")
    png = out / f"{p['date']}.png"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=1080,1350",
                    f"--screenshot={png}", tmp.as_uri()], capture_output=True, check=True)
    assert png.stat().st_size > 10_000, f"blank render: {png}"
tmp.unlink()
print(f"rendered {len(posts)} images to {out}")
