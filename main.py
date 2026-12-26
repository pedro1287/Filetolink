# -*- coding: utf-8 -*-
# BOT TELEGRAM BITZERO - FIX SUBIDA QUE SE COLGABA + FIX BASE64 + URL LARGA -> TXT
users = [1552965219]
cloud_space_gb = 10
space_control = True
space_local = 5
cola_download = True
bitzero = 1
api_id = 10181262
api_hash = 'f52b5a057b73b9974eaa7403e04907f0'
bot_token = "7792120327:AAG4GbQZSNL60E4i6QBOVlbj7k9W_F9JE5o"
start_msg = ""
key = ""
ghost = "https://ediciones.uo.edu.cu/index.php/e1"
guser = "pepe"
gpass = "Lianet123*#"
grepo = 1921
zips = 7  # FIX: 7MB, se corta menos que 14MB

import subprocess
try:
    import requests
except:
    subprocess.run(["pip", "install", "requests"])
    import requests
try:
    from bs4 import BeautifulSoup
except:
    subprocess.run(["pip", "install", "bs4"])
    from bs4 import BeautifulSoup
import random
try:
    from telethon.sync import TelegramClient, events, Button, types
except:
    subprocess.run(["pip", "install", "telethon"])
    from telethon.sync import TelegramClient, events, Button, types
from os.path import exists
import os, asyncio, urllib, threading, time, json, urllib3, shutil, aiohttp, base64, urllib.parse, zipfile, re
from requests.exceptions import ConnectTimeout, ConnectionError as ReqConnError, ReadTimeout
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

PNG_CAMO = (b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc`\x00\x00\x00\x04\x00\x01\xf6\x178U\x00\x00\x00\x00IEND\xaeB`\x82')
nube = []
backup_file = "backup.json"
account_file = "account.json"
backup_interval = 3

def save_backup():
    global nubes
    while True:
        try:
            with open(backup_file, 'w') as f: json.dump(nubes, f)
        except: pass
        time.sleep(backup_interval)
def load_backup():
    with open(backup_file, 'r') as f: return json.load(f)
if exists(backup_file):
    nubes = load_backup(); print("BACKUP IMPORTADO")
else: nubes = []
def save_account():
    global ghost, guser, gpass, grepo, bitzero
    while True:
        try:
            with open(account_file, 'w') as fa: fa.write(f"{ghost} {guser} {gpass} {grepo} {bitzero}")
        except: pass
        time.sleep(backup_interval)
def load_account():
    global ghost, guser, gpass, grepo, bitzero
    with open(account_file, 'r') as fa:
        sta = fa.read(); ghost = sta.split(" ")[0]; guser = sta.split(" ")[1]; gpass = sta.split(" ")[2]; grepo = sta.split(" ")[3]
if exists(account_file):
    load_account(); print("ACCOUNT IMPORTADO")
backup_thread = threading.Thread(target=save_backup); backup_thread.daemon = True; backup_thread.start()
account_thread = threading.Thread(target=save_account); account_thread.daemon = True; account_thread.start()
procesos = []
for u in users: nubes.append({"user": u, "nube": []})
cc = 0
cloud_space = cloud_space_gb * 1024 * 1024 * 1024
timed = time.time()
MIN_SPLIT_BYTES = 100 * 1024
MAX_SPLIT_BYTES = 1024 * 1024 * 1024
def parse_split_size(valor) -> int:
    try:
        if isinstance(valor, str):
            v = valor.strip().lower()
            if v.endswith(('kib', 'kb', 'k')): tamano = int(float(v.rstrip('kib').rstrip('kb').rstrip('k')) * 1024)
            elif v.endswith(('mib', 'mb', 'm')): tamano = int(float(v.rstrip('mib').rstrip('mb').rstrip('m')) * 1024 * 1024)
            elif v.endswith(('gib', 'gb', 'g')): tamano = int(float(v.rstrip('gib').rstrip('gb').rstrip('g')) * 1024 * 1024 * 1024)
            else: tamano = int(float(v) * 1024 * 1024)
        else: tamano = int(float(valor) * 1024 * 1024)
    except: tamano = 7 * 1024 * 1024
    return max(MIN_SPLIT_BYTES, min(tamano, MAX_SPLIT_BYTES))
ESPERAS = [30, 60, 120, 180, 300]
def _es_reintentable(e):
    txt = str(e).lower()
    return any(k in txt for k in ["connecttimeout","readtimeout","max retries","connection to","timed out","connection aborted","connection reset","bad gateway","502","503","504"]) or isinstance(e, (ConnectTimeout, ReadTimeout, ReqConnError))
def _req_retry(session, metodo, url, **kwargs):
    ultimo_error = None
    for intento, espera in enumerate([0] + ESPERAS):
        try:
            if espera: print(f"[REINTENTO] {metodo.upper()} {url} intento {intento+1} esperando {espera}s..."); time.sleep(espera)
            return getattr(session, metodo)(url, **kwargs)
        except Exception as e:
            ultimo_error = e
            if not _es_reintentable(e) or intento == len(ESPERAS): raise
            print(f"[TIMEOUT] {e} -> reintentando")
    raise ultimo_error

async def upload_div(ruta_archivo, user_id, msg_id, tamano_parte_mb, cd):
    tamano_parte_bytes = parse_split_size(tamano_parte_mb)
    lista = []; tamano_archivo = os.path.getsize(cd + "/" + ruta_archivo); os.makedirs(cd + "/temp", exist_ok=True)
    if tamano_archivo <= tamano_parte_bytes:
        open(cd + "/temp/" + ruta_archivo, "wb").write(open(cd + "/" + ruta_archivo, "rb").read()); lista.append(ruta_archivo)
    else:
        with open(cd + "/" + ruta_archivo, 'rb') as fo:
            n = 1
            while True:
                c = fo.read(tamano_parte_bytes)
                if not c: break
                nombre = f"{ruta_archivo}_parte_{n}"
                with open(cd + "/temp/" + nombre, 'wb') as fp: fp.write(c)
                lista.append(nombre); n += 1
    return lista
async def ziper(file, user_id, msg_id, zips):
    file_size = os.path.getsize(file); zipy = parse_split_size(zips); filed = []
    if file_size > zipy:
        mult_file = zipfile.MultiFile(file, zipy); z = zipfile.ZipFile(mult_file, mode='w', compression=zipfile.ZIP_DEFLATED); z.write(file); z.close(); mult_file.close(); ti = 1; te = True
        await bot.edit_message(user_id, msg_id, "<b>[✓]</b> #seven #local\n\n<code>Dividido</code>", parse_mode='HTML')
        while te:
            fn = file + '.7z.{:03d}'.format(ti)
            if exists(fn): ti += 1; filed.append(fn.split("/")[-1])
            else: te = False
    else: filed = [file.split("/")[-1]]
    return filed
def new_process(pid):
    global procesos; procesos.append(pid)
def wait_process(pid):
    global procesos
    if len(procesos) > 0 and procesos[0] == pid: return True
    for w in range(len(procesos)):
        if procesos[w] == pid: return w
    return 0
def fin_process(pid):
    global procesos
    if pid in procesos: procesos.remove(pid)
def rm_process():
    global procesos; procesos = []
def o85ea6(e):
    s = e.strip(); s += "=" * (-len(s) % 4); return base64.b64decode(s).decode()
def decodificar_key(parte):
    s = parte.replace("@", "==").replace("#", "="); s += "=" * (-len(s) % 4); return base64.b64decode(s).decode()
async def download_file(url, bot, user, msg, cd):
    size = 0; timed = time.time(); headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"}
    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(url, allow_redirects=True) as response:
            if response.status == 200:
                file_size = response.headers.get('Content-Length')
                try: file_name = response.headers.get('Content-Disposition').split('filename=')[1].replace('"', '').strip()
                except: file_name = url.split('/')[-1].split('?')[0]
                if not file_name: file_name = f"descarga_{int(time.time())}"
                rename = 2; filename_o = file_name
                while os.path.exists(cd + "/" + file_name): file_name = f"c{rename}_" + filename_o; rename += 1
                with open(cd + "/" + file_name, 'wb') as f:
                    while True:
                        chunk = await response.content.read(64 * 1024)
                        if not chunk: break
                        f.write(chunk); size += len(chunk)
                        if time.time() - timed > 1.2:
                            timed = time.time(); porcentaje = (size / int(file_size)) * 100 if file_size else 0
                            barra = "<code>[</code>" + "<b>•</b>" * round(porcentaje / 3.33333) + "<i> </i>" * round((100 - porcentaje) / 3.33333) + "<code>]</code>"
                            total_fmt = sizeof_fmt(int(file_size)) if file_size else "?"
                            await bot.edit_message(user, msg, f"[•] #wget #local #enproceso\n\n<code>{file_name}</code>\n\n<i>{round(porcentaje, 1)}%</i>  <b>{sizeof_fmt(size)}|{total_fmt}</b>\n{barra}", parse_mode="HTML")
def comprimir_carpeta(nombre_carpeta, nombre_zip):
    with zipfile.ZipFile(nombre_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for raiz, directorios, archivos in os.walk(nombre_carpeta):
            for archivo in archivos:
                ruta = os.path.join(raiz, archivo); zipf.write(ruta, os.path.relpath(ruta, nombre_carpeta))
def getsize_path(ruta):
    return sum(os.path.getsize(os.path.join(c, a)) for c, s, arch in os.walk(ruta) for a in arch)
def sizeof_fmt(num, suffix='B'):
    for unit in ['', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi']:
        if abs(num) < 1024.0: return "%3.2f%s%s" % (num, unit, suffix)
        num /= 1024.0
    return "%.2f%s%s" % (num, 'Yi', suffix)
def unlink(path):
    if os.path.isfile(path): os.remove(path)
    elif os.path.isdir(path): shutil.rmtree(path)
def isuser(u):
    return u in users
OJS_HTML_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}
def _extract_csrf_token(html_text: str) -> str:
    if not html_text: return ""
    soup = BeautifulSoup(html_text, "html.parser"); inp = soup.find("input", {"name": "csrfToken"}); token = inp.get("value", "") if inp else ""
    if not token:
        meta = soup.find("meta", {"name": "csrf-token"}); token = meta.get("content", "") if meta else ""
    if not token:
        m = re.search(r"""csrfToken["']?\s*[:=]\s*["']([^"']+)""", html_text); token = m.group(1) if m else ""
    return token
def _ojs_login(session, host: str, username: str, password: str) -> None:
    host = host.rstrip("/"); origin = host.split("/index.php/")[0]; login_url = f"{host}/login"; sign_in_url = f"{host}/login/signIn"
    session.cookies.clear()
    lp = _req_retry(session, "get", login_url, headers=OJS_HTML_HEADERS, verify=False, timeout=(15, 30), allow_redirects=True); lp.raise_for_status()
    tok = _extract_csrf_token(lp.text)
    if not tok: raise RuntimeError(f"OJS no entregó csrfToken en login (HTTP {lp.status_code})")
    lr = _req_retry(session, "post", sign_in_url, data={"username": username, "password": password, "remember": "1", "source": "", "csrfToken": tok}, headers={**OJS_HTML_HEADERS, "Origin": origin, "Referer": login_url}, verify=False, timeout=(15, 30), allow_redirects=False)
    if lr.status_code in (301, 302, 303, 307, 308):
        loc = lr.headers.get("Location", "")
        if "/login" in loc.lower() and "/signin" not in loc.lower(): raise RuntimeError("OJS rechazó login. Revisa usuario/contraseña.")
        if loc: _req_retry(session, "get", urllib.parse.urljoin(sign_in_url, loc), headers=OJS_HTML_HEADERS, verify=False, timeout=(15, 30))
    elif lr.status_code != 200: raise RuntimeError(f"Error signIn OJS: HTTP {lr.status_code}")
    chk = _req_retry(session, "get", f"{host}/submissions", headers=OJS_HTML_HEADERS, verify=False, timeout=(15, 30), allow_redirects=True)
    if "/login" in chk.url.lower() or chk.status_code != 200: raise RuntimeError(f"Sesión no válida tras signIn (HTTP {chk.status_code})")

# --- FIX SUBIDA: detecta traba, timeout 60s, reintenta con login nuevo ---
class _FileConProgreso:
    def __init__(self, path):
        self.f = open(path, "rb"); self.total = os.path.getsize(path); self.enviado = 0; self.nombre = os.path.basename(path)
    def read(self, n=-1):
        d = self.f.read(n)
        if d:
            self.enviado += len(d)
            if self.enviado % (1024*1024) < 8192: print(f"[UP] {self.nombre}: {self.enviado}/{self.total} ({self.enviado*100//max(1,self.total)}%)")
        return d
    def __len__(self): return self.total
    def close(self):
        try: self.f.close()
        except: pass

async def upload(path, host, username, password, repo, session, chat_id, user_id):
    global bitzero
    host = host.rstrip("/"); origin = host.split("/index.php/")[0]
    wizard_url = f"{host}/submission/wizard/2?submissionId={repo}"; api_url = f"{host}/api/v1/submissions/{repo}/files"
    if bitzero == 1:
        new_path = path + f"_#{user_id}@bitzero.png"
        with open(path, "rb") as s, open(new_path, "wb") as t: t.write(PNG_CAMO); shutil.copyfileobj(s, t)
        os.unlink(path); path = new_path
    elif bitzero == 2:
        prefix = '<!DOCTYPE html>\n<html lang="es">\n<bytes>'; suffix = '</bytes></html>'
        with open(path, "rb") as s: enc = base64.b64encode(s.read()).decode("ascii")
        new_path = path + f"_#{user_id}@bitzero.html"
        with open(new_path, "w", encoding="utf-8") as t: t.write(prefix + enc + suffix)
        os.unlink(path); path = new_path
    sp = _req_retry(session, "get", wizard_url, headers=OJS_HTML_HEADERS, verify=False, timeout=(15, 30), allow_redirects=True)
    if "/login" in sp.url.lower() or sp.status_code in (401, 403):
        _ojs_login(session, host, username, password)
        sp = _req_retry(session, "get", wizard_url, headers=OJS_HTML_HEADERS, verify=False, timeout=(15, 30), allow_redirects=True)
    token = _extract_csrf_token(sp.text)
    if not token: raise RuntimeError(f"No se encontró csrfToken para envío {repo}")
    base_name = os.path.basename(path)
    for intento in range(6):
        w = _FileConProgreso(path)
        try:
            print(f"[UP] Subiendo {base_name} intento {intento+1}/6")
            uh = {"User-Agent": OJS_HTML_HEADERS["User-Agent"], "X-Requested-With": "XMLHttpRequest", "X-Csrf-Token": token, "Referer": f"{wizard_url}#step-2", "Origin": origin}
            resp = session.post(api_url, data={"fileStage": "2", "name[es_ES]": base_name, "name[en_US]": base_name, "csrfToken": token}, files={"file": (base_name, w, "application/octet-stream")}, headers=uh, verify=False, timeout=(15, 60))
            w.close()
            if resp.status_code not in (200, 201): raise RuntimeError(f"OJS rechazó subida: HTTP {resp.status_code}: {resp.text[:300]}")
            res = resp.json(); fid = res.get("id") or res.get("fileId")
            if not fid: raise RuntimeError(f"Respuesta sin ID: {res}")
            print(f"[UP] OK {base_name} -> {fid}"); return str(fid)
        except Exception as e:
            w.close(); print(f"[UP] Falló {base_name} intento {intento+1}: {e}")
            if intento == 5: raise
            time.sleep(10)
            try:
                _ojs_login(session, host, username, password)
                pg = _req_retry(session, "get", wizard_url, headers=OJS_HTML_HEADERS, verify=False, timeout=(15, 30)); t2 = _extract_csrf_token(pg.text)
                if t2: token = t2
            except Exception as e2: print(f"[UP] No pude renovar login: {e2}")
    raise RuntimeError("No se pudo subir después de 6 intentos")

async def delete_cloud(fileId, up):
    global ghost, grepo
    host = ghost.rstrip("/"); headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36"}
    rw = _req_retry(up, "get", f"{host}/submission/wizard/2?submissionId={grepo}", headers=headers, verify=False); csrfToken = _extract_csrf_token(rw.text)
    _req_retry(up, "post", f"{host}/api/v1/submissions/{grepo}/files/{fileId}?stageId=1", headers={"User-Agent": headers["User-Agent"], "x-http-method-override": "DELETE", "x-requested-with": "XMLHttpRequest", "x-csrf-token": csrfToken}, verify=False)

bot = TelegramClient('BitZerOT', api_id, api_hash).start(bot_token=bot_token)

def _b64_seguro(s):
    s = s.strip().replace("==", "@").replace("=", "#"); return s
def _armar_url(size_total, ids):
    host_b = _b64_seguro(base64.b64encode(ghost.encode()).decode()); user_b = _b64_seguro(base64.b64encode(guser.encode()).decode()); pass_b = _b64_seguro(base64.b64encode(gpass.encode()).decode()); repo_b = _b64_seguro(base64.b64encode(str(grepo).encode()).decode())
    key = f"{host_b}-{user_b}-{pass_b}-{repo_b}"
    return f"https://bitzero.techdev.cu/{size_total}-{grepo}/" + "-".join(ids) + f"/{bitzero}/{key}/"

async def enviar_url_o_txt(user_id, file_name, url_texto):
    mensaje = f"[✓] #upload #local #finalizado\n\n<code>Subido a la nube!\n\n{file_name}</code>\n\n<b>Comando: </b><code>{url_texto}</code>"
    if len(mensaje) > 4000:
        nt = f"{file_name}.txt"; open(nt, "w", encoding="utf-8").write(url_texto)
        await bot.send_message(user_id, f"[✓] #upload #local #finalizado\n\n<code>Subido a la nube!\n\n{file_name}\n\nLa URL era muy larga, te la dejé en el txt:</code>", parse_mode="HTML"); await bot.send_file(user_id, nt); os.unlink(nt); return
    try: await bot.send_message(user_id, mensaje, parse_mode="HTML")
    except Exception as e:
        if "too long" in str(e).lower() or "message_too_long" in str(e).lower():
            nt = f"{file_name}.txt"; open(nt, "w", encoding="utf-8").write(url_texto)
            await bot.send_message(user_id, f"[✓] #upload #local #finalizado\n\n<code>Subido a la nube!\n\n{file_name}\n\nLa URL era muy larga, te la dejé en el txt:</code>", parse_mode="HTML"); await bot.send_file(user_id, nt); os.unlink(nt)
        else: raise
async def enviar_urls_o_txt(user_id, texto_urls, nombre_base="bitzero_urls"):
    mensaje = f"[✓] #token #cloud\n\n<code>{texto_urls}</code>"
    if len(mensaje) > 4000:
        nt = f"{nombre_base}.txt"; open(nt, "w", encoding="utf-8").write(texto_urls)
        await bot.send_message(user_id, f"[✓] #token #cloud\n\n<code>Las URLs eran muy largas, te las dejé en el txt:</code>", parse_mode="HTML"); await bot.send_file(user_id, nt); os.unlink(nt); return
    try: await bot.send_message(user_id, mensaje, parse_mode="HTML")
    except Exception as e:
        if "too long" in str(e).lower():
            nt = f"{nombre_base}.txt"; open(nt, "w", encoding="utf-8").write(texto_urls)
            await bot.send_message(user_id, f"[✓] #token #cloud\n\n<code>Las URLs eran muy largas, te las dejé en el txt:</code>", parse_mode="HTML"); await bot.send_file(user_id, nt); os.unlink(nt)
        else: raise

# --- HANDLERS ---
@bot.on(events.NewMessage(pattern=r'^/start'))
async def start_handler(e):
    if not isuser(e.sender_id): return
    await e.reply(start_msg or "Bot BitZero listo. Manda un archivo o /up para subir.")

@bot.on(events.NewMessage(pattern=r'^/set_cloud\s+(.+)'))
async def set_cloud_handler(e):
    global ghost, guser, gpass, grepo, bitzero
    if not isuser(e.sender_id): return
    try:
        p = e.pattern_match.group(1).split(); ghost, guser, gpass, grepo = p[0], p[1], p[2], int(p[3])
        if len(p) > 4: bitzero = int(p[4])
        await e.reply(f"Nube guardada: {ghost} repo {grepo} bitzero {bitzero}")
    except Exception as ex: await e.reply(f"Uso: /set_cloud host usuario pass repo [bitzero]\nError: {ex}")

@bot.on(events.NewMessage(pattern=r'^/url\s*(\d+)?'))
async def url_handler(e):
    if not isuser(e.sender_id): return
    # Rebusca en tu nube guardada el índice que pidas y te manda la URL en txt
    for n in nubes:
        if n["user"] == e.sender_id:
            if not n["nube"]: await e.reply("Nube vacía."); return
            idx = int(e.pattern_match.group(1)) if e.pattern_match.group(1) else 0
            if idx >= len(n["nube"]): await e.reply(f"Solo hay {len(n['nube'])} archivos."); return
            item = n["nube"][idx]; ids = item.get("ids") or item.get("file_ids") or []
            if not ids: await e.reply("Ese archivo no tiene IDs guardados."); return
            url = _armar_url(item.get("size", 0), ids) + item.get("name", "archivo.mp4")
            await enviar_url_o_txt(e.sender_id, item.get("name", "archivo"), f"bitzero {url}"); return
    await e.reply("Sin nube.")

@bot.on(events.NewMessage(pattern=r'^/up'))
async def up_handler(e):
    if not isuser(e.sender_id): return
    await e.reply("Manda el archivo que quieres subir y lo subo a la nube.")

@bot.on(events.NewMessage(func=lambda e: e.file is not None))
async def file_handler(e):
    if not isuser(e.sender_id): return
    user_id = e.sender_id; cd = f"./{user_id}"; os.makedirs(cd, exist_ok=True)
    msg = await e.reply("[•] Descargando de Telegram...")
    try:
        path = await e.download_media(file=cd + "/")
        nombre = os.path.basename(path)
        await bot.edit_message(user_id, msg.id, f"[•] Subiendo {nombre} a la nube...")
        # Dividir en partes de 7MB
        partes = await upload_div(nombre, user_id, msg.id, zips, cd)
        ses = requests.Session(); ids = []; size_total = os.path.getsize(path)
        for parte in partes:
            fid = await upload(cd + "/temp/" + parte, ghost, guser, gpass, grepo, ses, user_id, user_id)
            ids.append(fid)
            await bot.edit_message(user_id, msg.id, f"[•] Parte subida {len(ids)}/{len(partes)}: {parte}")
        url = _armar_url(size_total, ids) + nombre
        # Guardar en nube
        for n in nubes:
            if n["user"] == user_id: n["nube"].append({"name": nombre, "size": size_total, "ids": ids})
        await enviar_url_o_txt(user_id, nombre, f"bitzero {url}")
        try: unlink(path)
        except: pass
    except Exception as ex:
        print(f"[ERROR UP] {ex}"); await bot.edit_message(user_id, msg.id, f"[!] Error subiendo: {ex}")

print("BOT BITZERO LISTO")
bot.run_until_disconnected()