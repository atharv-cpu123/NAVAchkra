from pathlib import Path
import base64
root = Path(__file__).resolve().parent
src = root / "src"
html = (src / "template.html").read_text(encoding="utf-8")
html = html.replace("FONTDATA", base64.b64encode((src / "font.woff2").read_bytes()).decode())
html = html.replace("ICONDATA", (src / "lucide.min.js").read_text(encoding="utf-8"))
(root / "public" / "index.html").write_text(html, encoding="utf-8")
print("Built public/index.html")
