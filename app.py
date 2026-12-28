import os,json,requests
from http.server import BaseHTTPRequestHandler,HTTPServer
TOKEN=os.environ['TELEGRAM_TOKEN']; SITE='https://www.vitadafurese.it'
ANS={'orari':f'Orari aggiornati: {SITE}/ . Urgenze +39 388 834 2406','consegna':'Consegna a domicilio in diverse località del Salento; costi/zone dal CAP in checkout.','spedizione':'Spedizione in tutta Italia: standard e Fresco Garantito in temperatura controllata.','contatti':'Telefono/WhatsApp +39 388 834 2406\nEmail vitadafurese@gmail.com\nSito '+SITE,'ordini':f'Ordina su {SITE}/negozio . Assistenza +39 388 834 2406','ingrosso':'Ingrosso/rivenditori: frutta e verdura da 5 kg, olio, conserve, semi. +39 388 834 2406','ristoranti':'Forniture ristoranti/agriturismi locali. +39 388 834 2406','podcast':f'Podcast: {SITE}/podcast/','giochi':f'Giochi: {SITE}/mercato-dei-furesi/ e {SITE}/gioca/'}
def products():
 try:
  r=requests.get(f'{SITE}/wp-json/wc/store/v1/products',params={'per_page':10},timeout=15);r.raise_for_status();return '\n'.join('- '+p['name'] for p in r.json())
 except Exception:return f'Catalogo: {SITE}/negozio'
class H(BaseHTTPRequestHandler):
 def do_GET(self):self.send_response(200);self.end_headers();self.wfile.write(b'ok')
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or b'{}');m=data.get('message') or {};chat=(m.get('chat') or {}).get('id');text=(m.get('text') or '').lower()
  if chat:
   reply='Ciao! Bot info Vita da Furese. Scrivi: orari, consegna, spedizione, prodotti, ordini, contatti, ingrosso, ristoranti, podcast, giochi.'
   if 'prodotti' in text:reply=products()
   else:
    for k,v in ANS.items():
     if k in text:reply=v;break
   requests.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage',json={'chat_id':chat,'text':reply},timeout=15)
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
HTTPServer(('0.0.0.0',int(os.environ.get('PORT',10000))),H).serve_forever()
