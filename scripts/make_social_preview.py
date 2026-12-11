"""Render the 1280x640 GitHub social preview from an app screenshot.

pip install playwright   # uses the installed Google Chrome
python scripts/make_social_preview.py <repo-name> docs/assets/app_overview.png docs/assets/social_preview.png
"""

import base64
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

repo, shot, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
img = base64.b64encode(shot.read_bytes()).decode()
chips = "".join(f'<span class="chip">{t}</span>' for t in ["Python", "SQL · DuckDB", "pandas", "Plotly", "Streamlit"])
html = f"""<!doctype html><html><head><style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1280px; height:640px; background:#0d1117; font-family:'Segoe UI', Inter, Helvetica, Arial, sans-serif; overflow:hidden; position:relative; }}
.left {{ position:absolute; left:64px; top:64px; width:500px; }}
.repo {{ font-family:Consolas, 'Cascadia Mono', monospace; color:#8b949e; font-size:19px; white-space:nowrap; }}
h1 {{ color:#f0f3f6; font-size:66px; line-height:1.08; font-weight:700; margin-top:26px; letter-spacing:-0.5px; }}
p {{ color:#9da7b3; font-size:25px; line-height:1.45; margin-top:24px; }}
.chips {{ position:absolute; left:64px; top:432px; width:520px; display:flex; flex-wrap:wrap; gap:12px; }}
.chip {{ background:#152238; color:#58a6ff; font-size:20px; font-weight:600; padding:9px 18px; border-radius:22px; }}
.author {{ position:absolute; left:64px; top:561px; color:#8b949e; font-size:20px; }}
.frame {{ position:absolute; left:600px; top:64px; width:760px; height:640px; border-radius:16px; overflow:hidden; background:#fff; }}
.frame img {{ width:1000px; margin-left:-232px; margin-top:-40px; }}
</style></head><body>
<div class="left"><div class="repo">marcoagalvao / {repo}</div>
<h1>Cyclistic<br>Bike-Share</h1>
<p>Which casual riders already ride like members? 6.2M trips, a SQL pipeline and a live dashboard.</p></div>
<div class="chips">{chips}</div>
<div class="author">Marco Galvão · marcogalvao.com.br</div>
<div class="frame"><img src="data:image/png;base64,{img}"></div>
</body></html>"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
    page.set_content(html)
    page.wait_for_timeout(500)
    page.screenshot(path=out)
    b.close()
print("ok")
