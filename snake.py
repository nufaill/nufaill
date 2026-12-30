import re, math, datetime as dt, urllib.request
USER, S, STEP = "nufaill", 16, 0.1
req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "snake", "X-Requested-With": "XMLHttpRequest"})
html = urllib.request.urlopen(req, timeout=30).read().decode()
days = {}
for tag in re.findall(r'<td[^>]*data-date="[^>]*>', html):
    days[re.search(r'data-date="([\d-]+)"', tag)[1]] = int(re.search(r'data-level="(\d)"', tag)[1])
assert len(days) > 300, "could not read contributions"
first = dt.date.fromisoformat(min(days))
start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
cells = {}
for d, level in days.items():
    n = (dt.date.fromisoformat(d) - start).days
    cells[(n // 7, n % 7)] = level
W = max(c for c, _ in cells) + 1
order = [(c, r) for c in range(W) for r in (range(7) if c % 2 == 0 else range(6, -1, -1))]
N, T = len(order), len(order) * STEP
path = "M" + " L".join(f"{20+c*S} {20+r*S}" for c, r in order)
COL = ["#1c1c1c", "#555555", "#888888", "#bbbbbb", "#eeeeee"]
out, eaten = "", []
for k, cell in enumerate(order):
    if cell not in cells: continue
    c, r, lv, anim = *cell, cells[cell], ""
    if lv:
        eaten.append(k)
        anim = f'<animate attributeName="fill" dur="{T}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;{k/N:.4f}" values="{COL[lv]};{COL[0]}"/>'
    out += f'<rect x="{14+c*S}" y="{14+r*S}" width="12" height="12" rx="3" fill="{COL[lv]}">{anim}</rect>'
# the snake starts with 4 blocks and grows as it eats
BASE, every = 4, max(1, math.ceil(len(eaten) / 26))
grow = [0] * BASE + [eaten[i] for i in range(every - 1, len(eaten), every)]
for i in range(len(grow) - 1, -1, -1):
    show = max(grow[i], i) / N
    out += (f'<rect x="-6" y="-6" width="12" height="12" rx="4" fill="#3DE0C5" opacity="0">'
            f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;{show:.4f}" values="0;1"/>'
            f'<animateMotion dur="{T}s" begin="{i*STEP:.1f}s" repeatCount="indefinite" path="{path}"/></rect>')
w = 28 + W * S
now = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
info = f"{len(eaten)} active days | length {BASE} to {len(grow)} | full run {T:.0f}s | updated {now:%d %b %Y, %H:%M} IST"
out += f'<rect x="14" y="132" width="{w-28}" height="3" fill="#333"/><rect x="14" y="132" height="3" fill="#3DE0C5"><animate attributeName="width" from="0" to="{w-28}" dur="{T}s" repeatCount="indefinite"/></rect>'
out += f'<text x="14" y="156" fill="#aaa" font-family="monospace" font-size="13">{info}</text>'
open("snake.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 168"><rect width="{w}" height="168" rx="12" fill="#000" stroke="#555"/>{out}</svg>')
print(info)
