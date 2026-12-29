import os,json,requests
from http.server import BaseHTTPRequestHandler,HTTPServer
TOKEN=os.environ['TELEGRAM_TOKEN']; SITE='https://www.vitadafurese.it'
ANS={'orari':f'Orari aggiornati: {SITE}/ . Urgenze +39 388 834 2406','consegna':'Consegna a domicilio in diverse località del Salento; costi/zone dal CAP in checkout.','spedizione':'Spedizione in tutta Italia: standard e Fresco Garantito in temperatura controllata.','contatti':'Telefono/WhatsApp +39 388 834 2406\nEmail vitadafurese@gmail.com\nSito '+SITE,'ordini':f'Ordina su {SITE}/negozio . Assistenza +39 388 834 2406','ingrosso':'Ingrosso/rivenditori: frutta e verdura da 5 kg, olio, conserve, semi. +39 388 834 2406','ristoranti':'Forniture ristoranti/agriturismi locali. +39 388 834 2406','podcast':f'Podcast: {SITE}/podcast/','giochi':f'Giochi: {SITE}/mercato-dei-furesi/ e {SITE}/gioca/'}
def products(q='',page=1):
 try:
  items=[];pg=1
  while True:
   params={'per_page':100,'page':pg}
   if q:params['search']=q
   r=requests.get(f'{SITE}/wp-json/wc/store/v1/products',params=params,timeout=20);r.raise_for_status();batch=r.json()
   items += [x for x in batch if (x.get('stock_availability') or {}).get('class')=='in-stock']
   if pg>=int(r.headers.get('X-WP-TotalPages',1)):break
   pg+=1
  total=len(items);pages=max(1,(total+29)//30);page=min(page,pages);chunk=items[(page-1)*30:page*30]
  if not chunk:return 'Nessun prodotto disponibile trovato. Catalogo: '+SITE+'/negozio',None
  lines=[f'Prodotti disponibili pagina {page}/{pages} ({total} totali)']
  for p in chunk:
   pr=p.get('prices',{});price=pr.get('price');cur=pr.get('currency_code','EUR');minor=int(pr.get('currency_minor_unit',2))
   val=f"{int(price)/10**minor:.2f} {cur}" if price else ''
   lines.append(f"🟢 {p['name']} {val}".strip())
  buttons=[]
  if page>1:buttons.append({'text':'⬅️ Indietro','callback_data':f'prod:{page-1}:{q}'})
  if page<pages:buttons.append({'text':'Avanti ➡️','callback_data':f'prod:{page+1}:{q}'})
  return '\n'.join(lines),({'inline_keyboard':[buttons]} if buttons else None)
 except Exception:return f'Catalogo: {SITE}/negozio',None
class H(BaseHTTPRequestHandler):
 def do_GET(self):self.send_response(200);self.end_headers();self.wfile.write(b'ok')
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or b'{}');cb=data.get('callback_query') or {};m=data.get('message') or (cb.get('message') or {});chat=(m.get('chat') or {}).get('id');text=(m.get('text') or '').lower();markup=None
  if chat:
   reply='Ciao! Bot info Vita da Furese. Scrivi: orari, consegna, spedizione, prodotti, ordini, contatti, ingrosso, ristoranti, podcast, giochi.'
   if cb.get('data','').startswith('prod:'):
    _,pg,q=cb['data'].split(':',2);reply,markup=products(q,int(pg))
   elif 'prodotti' in text:reply,markup=products(text.replace('prodotti','').strip())
   else:
    for k,v in ANS.items():
     if k in text:reply=v;break
   payload={'chat_id':chat,'text':reply};
   if markup:payload['reply_markup']=markup
   requests.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage',json=payload,timeout=15)
  self.send_response(200);self.end_headers();self.wfile.write(b'ok')
HTTPServer(('0.0.0.0',int(os.environ.get('PORT',10000))),H).serve_forever()
