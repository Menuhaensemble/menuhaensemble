#!/usr/bin/env python3
"""메누하 인스타 2026-12 1주차 이미지 생성기 (HTML -> headless Chrome -> JPEG)."""
import os, subprocess, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "out"; HTML = ROOT / "html"
OUT.mkdir(exist_ok=True); HTML.mkdir(exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

NAVY, GOLD, SAND, IVORY, ORANGE, CREAM = "#18193A", "#8F7350", "#CBB594", "#F8F7F4", "#E4572E", "#F5EDD8"

HEAD = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Instrument+Serif:ital@0;1&family=Noto+Serif+KR:wght@500;700;900&display=block" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%(w)dpx;height:%(h)dpx;overflow:hidden}
body{background:%(bg)s;color:#18193A;font-family:Pretendard,sans-serif;position:relative}
.anton{font-family:Anton,sans-serif;letter-spacing:1px;line-height:.92;text-transform:uppercase}
.serif{font-family:'Instrument Serif',serif}
.kr{font-family:'Noto Serif KR',serif}
.abs{position:absolute}
.ticket{background:#E4572E;color:#F5EDD8;border-radius:22px;position:relative;display:flex;align-items:stretch}
.ticket .stub{border-left:4px dashed rgba(245,237,216,.75)}
.ticket:before,.ticket:after{content:"";position:absolute;width:44px;height:44px;border-radius:50%%;background:%(bg)s;right:280px}
.ticket:before{top:-22px}.ticket:after{bottom:-22px}
.bubble{background:#fff;border:4px solid #18193A;border-radius:40px;padding:22px 34px;font-weight:700;position:absolute}
.bubble:after{content:"";position:absolute;left:60px;bottom:-30px;border:15px solid transparent;border-top:18px solid #18193A}
.foot{position:absolute;left:80px;right:80px;bottom:60px;display:flex;justify-content:space-between;font-size:26px;font-weight:600;letter-spacing:1px}
.comma{font-family:'Instrument Serif',serif;color:#8F7350}
</style></head><body>"""

def violin(color=GOLD, sw=5, w=300):
    # 메누하 쉼표 로고 (웹사이트 og.svg 와 같은 모양). 이전 바이올린 라인 드로잉 대체
    cw = round(w * 0.5)
    return f"""<svg width="{cw}" viewBox="0 0 24 34" fill="{GOLD}" stroke="{GOLD}"><circle cx="11" cy="10" r="8" stroke="none"/><path d="M18.4 12.6C17.6 21 13.4 27.4 6 31.4" fill="none" stroke-width="3.6" stroke-linecap="round"/></svg>"""

def bow(color=ORANGE, sw=5, w=420):
    return f"""<svg width="{w}" viewBox="0 0 420 60" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"><path d="M10 40 L400 14"/><path d="M14 52 L398 24" stroke-width="2"/><path d="M398 10 L404 28"/></svg>"""

def render(name, body, w=1080, h=1350, bg=CREAM):
    html = HEAD % {"w": w, "h": h, "bg": bg} + body + "</body></html>"
    hp = HTML / f"{name}.html"; hp.write_text(html, encoding="utf-8")
    png = HTML / f"{name}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w},{h+200}", "--force-device-scale-factor=1",
                    "--virtual-time-budget=8000", f"--screenshot={png}", hp.as_uri()],
                   check=True, capture_output=True)
    im = Image.open(png).convert("RGB").crop((0, 0, w, h))
    im.save(OUT / f"{name}.jpg", "JPEG", quality=92, optimize=True)
    print("ok", name, im.size)

def foot(color=NAVY):
    return f'<div class="foot" style="color:{color}"><span>menuhaensemble.com</span><span>@menuha_ensemble_official</span></div>'

def logo(x=80, y=70, color=NAVY):
    return f'<div class="abs" style="left:{x}px;top:{y}px;display:flex;align-items:baseline;gap:6px"><span class="serif" style="font-size:44px;color:{color}">MENUHA</span><span class="comma" style="font-size:70px;line-height:0">,</span></div>'

def ticket(date, dow, label, venue, width=920, big=150):
    return f"""<div class="ticket" style="width:{width}px;height:250px">
<div style="flex:1;padding:36px 44px;display:flex;flex-direction:column;justify-content:center">
<div style="font-size:30px;font-weight:700;letter-spacing:3px;opacity:.9">{label}</div>
<div class="kr" style="font-size:40px;font-weight:700;margin-top:14px;line-height:1.25">{venue}</div></div>
<div class="stub" style="width:300px;display:flex;flex-direction:column;align-items:center;justify-content:center">
<div class="anton" style="font-size:{big}px">{date}</div><div style="font-size:30px;font-weight:800;letter-spacing:6px;margin-top:6px">{dow}</div></div></div>"""

def notch(x, y):  # ticket 절취선 위아래 홈
    return ""

# ---------- P1: MENUHA IN DECEMBER 카루셀 (5장: 공식 포스터 + 공연별 3장 + 저장) ----------
def card(pid, n, tag, date, dow, title_ko, title_en, venue_ko, venue_en, addr, extra, bubble=None, dark=False):
    fg = CREAM if dark else NAVY; sub = SAND if dark else GOLD
    bg = f'<div class="abs" style="inset:0;background:{NAVY}"></div>' if dark else ""
    b = f'<div class="bubble kr" style="right:80px;top:515px;font-size:30px;color:{NAVY};transform:rotate(-2deg)">{bubble}</div>' if bubble else ""
    v = "" if bubble else f'<div class="abs" style="right:70px;top:250px">{violin(w=180)}</div>'
    render(f"{pid}-{n}", f"""{bg}
{logo(color=IVORY if dark else NAVY)}
<div class="abs" style="left:80px;top:190px;font-size:30px;font-weight:700;letter-spacing:6px;color:{ORANGE}">{tag}</div>
<div class="abs anton" style="left:76px;top:245px;font-size:260px;color:{fg}">{date}</div>
<div class="abs" style="left:84px;top:520px;font-size:40px;font-weight:800;letter-spacing:6px;color:{ORANGE}">{dow}</div>
<div class="abs kr" style="left:84px;top:610px;right:80px;font-size:56px;font-weight:900;line-height:1.3;color:{fg}">{title_ko}</div>
<div class="abs serif" style="left:86px;top:{770 if '<br>' not in title_ko else 840}px;font-size:44px;font-style:italic;color:{sub}">{title_en}</div>
<div class="abs" style="left:84px;top:930px;right:80px;color:{fg}">
<div class="kr" style="font-size:38px;font-weight:700">{venue_ko}</div>
<div class="serif" style="font-size:42px;margin-top:6px">{venue_en}</div>
<div style="font-size:30px;margin-top:18px;opacity:.85">{addr}</div>
<div style="font-size:30px;margin-top:10px;color:{sub};font-weight:600">{extra}</div></div>
{b}{v}
{foot(CREAM if dark else NAVY)}""", bg=NAVY if dark else CREAM)

def p1():
    pid = "2026-12-01-1"
    # 1) 공식 포스터 (1080x1440) -> 4:5 캔버스에 맞춤
    im = Image.open(ROOT / "src" / "poster_final_v2.png").convert("RGB")
    bgc = im.getpixel((5, 5))
    h = 1350; w = round(im.width * h / im.height)
    canvas = Image.new("RGB", (1080, 1350), bgc)
    canvas.paste(im.resize((w, h), Image.LANCZOS), ((1080 - w) // 2, 0))
    canvas.save(OUT / f"{pid}-6.jpg", "JPEG", quality=92, optimize=True); print("ok", pid + "-6")
    card(pid, 2, "01 · CHRISTMAS CONCERT", "12.6", "SUN · 5:00 PM", "이웃과 함께하는<br>성탄 음악회", "Christmas Concert Together",
         "뉴게이트교회", "New Gate Church of New York", "285 Morris Ave, Rockville Centre, NY", "음악회 후 저녁식사 · Dinner to follow",
         bubble="저녁도 있습니다 (중요)")
    card(pid, 3, "02 · MUSIC + THEATRE", "12.12", "SAT · 7:30 PM", "「낯선 땅, 거룩한 밤」", "Strange Land, Holy Night",
         "뉴욕충신교회 · 이웃초청 음악회", "Choongshin Church of New York", "153-11 Barclay Ave, Flushing, NY 11355", "음악 + 연극 · Music &amp; Theatre",
         bubble="이번엔 대사도 합니다 (진짜로요)", dark=True)
    card(pid, 4, "03 · WITH ROSLYN GLORIA CHOIR", "12.20", "SUN · 6:30 PM", "로즐린<br>크리스마스 음악회", "Strange Land, Holy Night",
         "로즐린한인교회", "Roslyn Korean Methodist Church", "108 Warner Ave, Roslyn Heights, NY", "공연 후 다과 · Refreshments to follow")
    render(f"{pid}-5", f"""
{logo()}
<div class="abs anton" style="left:80px;top:230px;font-size:210px;color:{NAVY}">Save<br>&amp; Send</div>
<div class="abs kr" style="left:84px;top:690px;font-size:52px;font-weight:700;line-height:1.45">저장해 두고,<br>같이 갈 사람에게 보내 주세요.</div>
<div class="abs" style="left:84px;top:900px;font-size:32px;color:{GOLD};font-weight:600;line-height:1.6">한 명이면 충분하고, 두 명이면 더 좋습니다.</div>
<div class="abs" style="left:84px;top:1010px;font-size:34px;font-weight:800;color:{ORANGE}">입장 무료 · 누구나 환영 · Free admission</div>
<div class="abs" style="left:84px;top:1110px;font-size:30px;font-weight:600;color:{NAVY}">다음 장에 한 장 요약이 있어요 &nbsp;→</div>
<div class="abs" style="right:60px;top:180px">{violin(w=170)}</div>
{foot()}""")

# ---------- P2: 낯선 땅 리허설 비하인드 릴스 커버 (9:16) ----------
def p2():
    pid = "2026-12-03-1"
    render(f"{pid}-cover", f"""
<div class="abs" style="inset:0;background:{NAVY}"></div>
{logo(80, 90, IVORY)}
<div class="abs" style="left:80px;top:420px;font-size:34px;font-weight:700;letter-spacing:6px;color:{ORANGE}">BEHIND THE STAGE</div>
<div class="abs kr" style="left:76px;top:490px;font-size:118px;font-weight:900;line-height:1.2;color:{CREAM}">악보는<br>익숙한데,</div>
<div class="abs kr" style="left:76px;top:800px;font-size:118px;font-weight:900;line-height:1.2;color:{SAND}">대사는<br>낯선 사람들</div>
<div class="abs serif" style="left:82px;top:1140px;font-size:58px;font-style:italic;color:{CREAM}">「낯선 땅, 거룩한 밤」 rehearsal</div>
<div class="abs" style="right:70px;top:1180px">{violin(color=ORANGE, w=200)}</div>
<div class="abs" style="left:82px;bottom:200px;font-size:36px;font-weight:700;color:{CREAM}">12.12 SAT 7:30 PM · Choongshin Church of New York</div>
{foot(CREAM)}""", w=1080, h=1920, bg=NAVY)

# ---------- P3: 12/6 출연진 소개 카루셀 (6장) ----------
MEMBERS = [
    ("진은애", "Eunae Jin", "Cello", "첼로", "eunae-jin.jpg"),
    ("진요셉", "Joseph Jin", "Violin", "바이올린", "joseph-jin.jpg"),
    ("진찬희", "Chanhee Jin", "Violin", "바이올린", "chanhee-jin.jpg"),
    ("양지혜", "Jihye Yang", "Piano", "피아노", "jihye-yang.jpg"),
    ("송가은", "Gaeun Song", "Soprano", "소프라노", "gaeun-song.jpg"),
]
def p3():
    pid = "2026-12-04-1"
    render(f"{pid}-1", f"""
{logo()}
<div class="abs" style="left:80px;top:200px;font-size:30px;font-weight:700;letter-spacing:6px;color:{ORANGE}">MEET THE MUSICIANS</div>
<div class="abs kr" style="left:76px;top:260px;font-size:96px;font-weight:900;line-height:1.25">12월 6일,<br>무대에 서는<br>사람들</div>
<div class="abs" style="left:80px;top:700px">{ticket("12.6","SUN 5PM","성탄 음악회 · CONCERT","New Gate Church<br>of New York", width=760, big=120)}</div>
<div class="abs" style="left:84px;top:1020px;font-size:32px;font-weight:600;line-height:1.7">넘겨서 한 명씩 만나 보세요.<br><span style="color:{GOLD}">무대 위에선 더 반갑게 인사할게요.</span></div>
<div class="abs" style="right:90px;top:280px">{violin(w=220)}</div>
{foot()}""")
    for i, (ko, en, part, partko, img) in enumerate(MEMBERS, start=2):
        src = ROOT / "src" / img
        if src.exists():
            photo = f'<div class="abs" style="left:80px;top:170px;width:920px;height:840px;border-radius:28px;background:url({src.as_uri()}) center 25%/cover"></div>'
        else:
            photo = f'<div class="abs" style="left:80px;top:170px;width:920px;height:840px;border-radius:28px;border:4px dashed {GOLD};display:flex;align-items:center;justify-content:center;font-size:34px;color:{GOLD}">[사진: {img}]</div>'
        render(f"{pid}-{i}", f"""
{logo(80, 60)}
<div class="abs" style="right:80px;top:78px;font-size:28px;font-weight:700;letter-spacing:4px;color:{ORANGE}">0{i-1} / 05</div>
{photo}
<div class="abs" style="left:80px;top:1050px;display:flex;align-items:baseline;gap:26px">
<span class="kr" style="font-size:88px;font-weight:900">{ko}</span>
<span class="serif" style="font-size:56px;color:{GOLD}">{en}</span></div>
<div class="abs" style="left:84px;top:1172px;font-size:36px;font-weight:700;letter-spacing:4px">{partko} · {part.upper()}</div>
<div class="abs" style="left:80px;right:80px;bottom:60px;height:3px;background:{ORANGE}"></div>""")

# ---------- 스토리: D-1, 당일 (9:16) ----------
def stories():
    render("2026-12-05-S1", f"""
{logo(80, 90)}
<div class="abs kr" style="left:76px;top:330px;font-size:150px;font-weight:900">내일입니다.</div>
<div class="abs" style="left:80px;top:610px">{ticket("12.6","SUN 5PM","성탄 음악회 · CONCERT","New Gate Church<br>of New York", width=920, big=130)}</div>
<div class="abs" style="left:84px;top:920px;font-size:46px;font-weight:700">오후 5시 · 이웃과 함께하는 성탄 음악회</div>
<div class="abs" style="left:84px;top:1010px;font-size:32px;color:{GOLD};font-weight:600">285 Morris Ave, Rockville Centre · 음악회 후 저녁식사<br><br>알람 맞춰 두세요. 저희도 맞춰 뒀습니다.</div>
<div class="abs" style="right:80px;top:1180px">{violin(w=260)}</div>
{foot()}""", w=1080, h=1920)
    render("2026-12-06-S1", f"""
<div class="abs" style="inset:0;background:{NAVY}"></div>
{logo(80, 90, IVORY)}
<div class="abs anton" style="left:76px;top:330px;font-size:330px;color:{CREAM}">Today</div>
<div class="abs kr" style="left:84px;top:720px;font-size:64px;font-weight:900;color:{CREAM};line-height:1.35">오늘 오후 5시,<br>New Gate Church에서<br>만나요.</div>
<div class="abs" style="left:84px;top:1060px;font-size:34px;color:{SAND};font-weight:600">285 Morris Ave, Rockville Centre · 입장 무료 · 저녁식사 있어요</div>
<div class="abs" style="right:80px;top:1220px">{violin(w=250)}</div>
{foot(CREAM)}""", w=1080, h=1920, bg=NAVY)

# ---------- P1 표지 (큰 글씨, 그리드용) ----------
def p1cover():
    pid = "2026-12-01-1"
    chip = lambda d, w, c: f'<div style="flex:1;background:{ORANGE};color:{CREAM};border-radius:22px;padding:26px 0 22px;text-align:center"><div class="anton" style="font-size:100px">{d}</div><div style="font-size:28px;font-weight:800;letter-spacing:5px;margin-top:10px">{w}</div><div class="kr" style="font-size:26px;font-weight:700;margin-top:8px;opacity:.95">{c}</div></div>'
    render(f"{pid}-1", f"""
{logo()}
<div class="abs anton" style="left:76px;top:165px;font-size:236px;color:{NAVY}">Menuha<br>in<br>December</div>
<div class="abs" style="right:130px;top:350px">{violin(w=280)}</div>
<div class="abs kr" style="left:84px;top:900px;font-size:44px;font-weight:700">12월, 메누하가 세 번 찾아갑니다. <span style="color:#8F7350;font-size:34px">(악기 들고요)</span></div>
<div class="abs" style="left:80px;right:80px;top:975px;display:flex;gap:22px">{chip("12.6","SUN","성탄 음악회")}{chip("12.12","SAT","낯선 땅")}{chip("12.20","SUN","로즐린")}</div>
<div class="bubble kr" style="right:80px;top:820px;font-size:28px;color:{NAVY};transform:rotate(3deg);display:none"></div>
{foot()}""")

if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["p1", "p2", "p3", "stories"]
    for fn in which: globals()[fn]()

