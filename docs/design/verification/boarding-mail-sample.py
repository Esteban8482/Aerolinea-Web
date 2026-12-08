"""Extract only the latest synthetic boarding attachment; never export raw console mail."""
import email
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[3]
log = subprocess.check_output(['docker', 'compose', 'logs', '--no-color', 'worker'], cwd=root, text=True)
log = re.sub(r'^.*?\| ?', '', log, flags=re.M)
attachments = []
for part in re.split(r'^-{30,}\s*$', log, flags=re.M):
    start = re.search(r'^Content-Type:', part, re.M)
    if not start:
        continue
    message = email.message_from_string(part[start.start():])
    if (message.get('Subject') != 'Pasabordo'
            or 'qa.boarding.domestic@example.invalid' not in message.get('To', '')):
        continue
    for item in message.walk():
        if item.get_content_type() == 'application/pdf':
            data = item.get_payload(decode=True)
            if b'/Subtype /Image' in data and b'566.9291 255.1181' in data:
                attachments.append(data)
assert attachments, 'No branded synthetic boarding attachment observed yet.'
(root/'docs/qa/evidence/boarding-email.pdf').write_bytes(attachments[-1])
print('Branded real console email PDF attachment extracted; no raw body or token exported.')
