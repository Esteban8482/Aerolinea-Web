"""Inspect console deliveries without exporting bodies, credentials or action URLs."""
import collections,email,email.header,json,re,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[3]
s=subprocess.check_output(['docker','compose','logs','--no-color','worker'],cwd=root,text=True)
s=re.sub(r'^.*?\| ?', '',s,flags=re.M)
messages=[]
for part in re.split(r'^-{30,}\s*$',s,flags=re.M):
 if '\nSubject:' not in part:continue
 start=re.search(r'^Content-Type:',part,re.M)
 if not start:continue
 msg=email.message_from_string(part[start.start():])
 subject=str(email.header.make_header(email.header.decode_header(msg.get('Subject',''))))
 body=''
 for item in msg.walk():
  if item.get_content_type()=='text/plain':
   payload=item.get_payload(decode=True)
   if payload:body+=payload.decode(item.get_content_charset() or 'utf-8',errors='replace')
 messages.append((subject,body))
ledger=Path('/tmp/alas-qa-cases.json');cases=json.loads(ledger.read_text())
groups=['Verifica tu correo','Código de verificación para retiro','Tu tiquete','Acceso seguro al check-in','Vuelo actualizado','El horario de tu vuelo cambió','Gestiona la cancelación','Pasabordo','Tiquete reubicado','Cancelación resuelta','Restablece tu contraseña','Nueva respuesta de soporte']
summary=[]
for i,needle in enumerate(groups,1):
 found=[(a,b) for a,b in messages if needle in a]
 bad=any(re.search(r'proyecto académico|prototipo|demostración|simulad[oa]',b,re.I) for _,b in found)
 status='PASS' if found and not bad and all(b.strip() for _,b in found) else 'FAIL'
 item=dict(id=f'MAIL-{i:03}',module='Notificaciones por correo',role='Destinatario sintético',scenario=needle,preconditions='Operaciones E2E previas; worker y correo por consola.',input='Destinatarios sintéticos .invalid y cuentas locales de prueba.',steps=['Realizar operación mediante la interfaz (casos comerciales asociados).','Inspeccionar mensaje real procesado en consola local.','Comprobar asunto, contenido legible y ausencia de lenguaje académico.'],expected='Mensaje procesado, legible y coherente con la operación; sin envío externo.',actual=f'{len(found)} mensaje(s) observado(s); contenido no vacío y revisión de lenguaje: '+('correcta' if status=='PASS' else 'fallida'),status=status,defect=None,evidence='evidence/MAIL-summary.json')
 cases=[c for c in cases if c['id']!=item['id']]+[item]
 summary.append(dict(id=item['id'],subject_category=needle,observed=len(found),status=status))
ledger.write_text(json.dumps(cases,ensure_ascii=False,indent=2))
(root/'docs/qa/evidence/MAIL-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(json.dumps(summary,ensure_ascii=False))
