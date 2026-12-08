"""Read only the synthetic first-class attachment from local console delivery."""

import email
import json
import re
import subprocess
from pathlib import Path

import pymupdf

root = Path(__file__).resolve().parents[3]
fixtures = json.loads(Path("/tmp/alas-cabin-fixtures.json").read_text())
expected = fixtures["purchases"]["first"]["tiquetes"][0]["silla"]["codigo_silla"]
log = subprocess.check_output(
    ["docker", "compose", "logs", "--no-color", "worker"], cwd=root, text=True
)
log = re.sub(r"^.*?\| ?", "", log, flags=re.M)
attachment = None
for part in re.split(r"^-{30,}\s*$", log, flags=re.M):
    start = re.search(r"^Content-Type:", part, re.M)
    if not start:
        continue
    message = email.message_from_string(part[start.start() :])
    if message.get("Subject") != "Pasabordo" or "qa.cabin.first@example.invalid" not in message.get(
        "To", ""
    ):
        continue
    for item in message.walk():
        if item.get_content_type() == "application/pdf":
            attachment = item.get_payload(decode=True)
assert attachment, "Local synthetic attachment not observed yet."
mailed = pymupdf.open(stream=attachment, filetype="pdf")
downloaded = pymupdf.open(root / "docs/qa/evidence/cabin-first-boarding.pdf")
assert len(mailed) == len(downloaded) == 1
assert mailed[0].get_text() == downloaded[0].get_text()
assert f"SILLA\n{expected}\n" in mailed[0].get_text()
assert mailed[0].get_images()
mailed[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(
    root / "docs/qa/evidence/cabin-first-boarding.png"
)
results_file = Path("/tmp/alas-cabin-results.json")
results = json.loads(results_file.read_text())
item = dict(
    id="CAB-024",
    scenario="Primera clase: descarga y adjunto real comparten código y contenido",
    status="PASS",
    actual=(
        "Check-in por UI; PDF descargado y adjunto real de consola equivalentes: "
        f"silla {expected}, marca Alas y una página. Sin correo externo."
    ),
    evidence="evidence/cabin-first-boarding.pdf",
)
results_file.write_text(
    json.dumps([r for r in results if r["id"] != item["id"]] + [item], ensure_ascii=False, indent=2)
)
print("CAB-024 PASS: first-class UI PDF and actual console attachment agree, seat", expected)
