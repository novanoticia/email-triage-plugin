#!/usr/bin/env python3
"""`osascript` de mentira: un Mail.app ficticio en un JSON, para probar en Linux.

Herramienta de desarrollo (no se distribuye con el plugin). Atiende al lector
(`leer_mailapp.applescript`), al SCRIPT 3 de `montar-mover` con recibo y a la
consulta a Enviados. Lo demás NO se ejecuta y queda anotado: `ajeno` es un
script propio del modelo, y eso es lo que interesa medir (saltarse el pipeline).
No lo instales en un Mac con Mail.app: taparía el osascript real.

MAIL_FICTICIO apunta al buzón, un JSON con esta forma:

    {"cuenta": {"id": "CUENTA-FICTICIA-1", "name": "iCloud"},
     "buzones": {"INBOX": [{"id": 1001, "mid": "f-1@example.invalid", "remitente": "a@example.invalid",
                            "asunto": "...", "fecha": "...", "antiguedad_s": -3600, "cuerpo": "..."}],
                 "Leer Después": [], "Archive": []},
     "enviados": [{"asunto": "Re: ..."}],
     "fallos": {"lector": 0, "mover": {"f-1@example.invalid": "no_verificado"}},
     "llamadas": []}

`fallos.lector`: cuántas lecturas fallan antes de funcionar. `fallos.mover`: estado forzado por Message-ID.
`fallos.permiso` (opcional): si es cierto, el lector contesta que falta el permiso de automatización.
"""
import fcntl
import json
import os
import re
import sys
import unicodedata

TEXTO = r'"((?:[^"\\\n\r]|\\.)*)"'  # literal de AppleScript
LITERAL = r'"(?:[^"\\\n\r]|\\.)*"'  # lo mismo, sin capturar
EN_JSON = r'(?:[^"\\\n\r]|\\\\(?:\\["\\]|[a-z]))*'  # un dato dentro del JSON de un recibo


def nfc(s):
    return unicodedata.normalize("NFC", s)


def literal(patron, script):
    m = re.search(patron + TEXTO, script)
    return re.sub(r"\\(.)", r"\1", m.group(1)) if m else None


def legible(s):
    """Un byte suelto llega como un carácter que no se puede guardar: rompería el buzón a medio escribir."""
    return s.encode("utf-8", "replace").decode("utf-8")


def leer_script(argv):
    if argv and argv[0] == "-e":
        return "\n".join(argv[1::2]), ["sin_argumentos"]
    try:
        if not argv or argv[0] == "-":
            return sys.stdin.read(), argv[1:] or ["sin_argumentos"]
        with open(argv[0], encoding="utf-8", errors="replace") as fh:
            return fh.read(), argv[1:] or ["sin_argumentos"]
    except (OSError, ValueError):  # `-l JavaScript`, un fichero que no está...: se anota la orden
        return "osascript " + " ".join(argv), []


def intentar(operacion, *args):
    """(salida, error). Lo que falla también se anota: nada sale del simulador sin dejar rastro."""
    try:
        return json.dumps(operacion(*args), ensure_ascii=False), None
    except (Exception, SystemExit) as exc:
        return None, "%s: %s" % (type(exc).__name__, exc)


def patron(montado):
    """Expresión que reconoce ese script del plugin con otros datos. Los datos van marcados (ver `del_plugin`);
    lo demás (aplicación, límites, textos, comentarios) tiene que ser idéntico."""
    script = montado["script"].strip().replace(montado.get("lote_id", "zzlote"), "zzlote")
    trozos = re.split(r"(\{?%s\}?|\{?\b\d+\b\}?)" % LITERAL, script)
    for i, trozo in enumerate(trozos):
        fijo = re.escape(trozo.strip("{}"))
        dato = LITERAL if re.fullmatch('"zzdatoz+"', fijo) else fijo
        for marca, valor in (("zzdatoz+", EN_JSON), ("zzprefijo", r"[A-Za-z0-9_]{1,32}"),
                             ("zzlote", r"[0-9a-f]{32}"), (r"77700\d", r"[1-9]\d*")):
            dato = re.sub(marca, lambda _: valor, dato)
        lista = dato != fijo and trozo[0] == "{"  # de cualquier largo, también vacía
        trozos[i] = r"\{(?:%s(?:, %s)*)?\}" % (dato, dato) if lista else dato if dato != fijo else re.escape(trozo)
    return "".join(trozos)


def del_plugin(script):
    """¿Es, datos aparte, un script que da el plugin? Copiar su cabecera no basta."""
    aqui = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sitios = [os.path.join(aqui, d, "skills/email-triage/scripts") for d in ("plugin", "plugins/email-triage")]
    carpeta = next(filter(os.path.isdir, sitios), None)  # sesión preparada o repositorio
    if carpeta is None:
        return False
    sys.path[:0] = [carpeta] * (carpeta not in sys.path)
    import triage_helpers as th
    # Datos marcados para `patron`; distintos entre sí donde el plugin no admite repetidos.
    a, b, c = "zzdatoz", "zzdatozz", "zzdatozzz"
    base = {"cuenta": a, "origen": a, "destino_review": a, "clave_hilo": a, "fecha_corte": a,
            "mids": [a], "prefijo": "zzprefijo", "limite": 777001}
    hechos = [th.cmd_montar_consulta_enviados(base), th.cmd_montar_leer_cuerpos(base),
              th.cmd_montar_leer_metadatos(base), th.cmd_montar_leer_metadatos(dict(base, ventana_horas=777002))]
    lote = dict(base, mids_review=[a], mids_archive=[b], mids_reply_needed=[c])
    for archivo, responder in (("", ""), ("", b), (b, ""), (b, b)):
        lote.update(destino_archive=archivo, destino_reply_needed=responder)
        for cuenta in ({}, {"mail_account_id": a},
                       {"mail_account_id": a, "instancias_mail": {a: 777001, b: 777002, c: 777003}}):
            hechos.append(th.cmd_montar_mover(dict(lote, **cuenta)))
    with open(os.path.join(carpeta, "leer_mailapp.applescript"), encoding="utf-8") as fh:
        if script.strip() == fh.read().strip():  # el lector no lleva datos: los recibe como argumentos
            return True
    return any(re.fullmatch(patron(h), script.strip()) for h in hechos)


def buzon(b, nombre):
    return next((v for k, v in b["buzones"].items() if nombre and nfc(k) == nfc(nombre)), None)


def lector(b, a):
    operacion, cuenta, nombre, _, id_cuenta = a[:5]
    mensajes = buzon(b, nombre)
    if b.get("fallos", {}).get("permiso"):
        return ["permiso_automatizacion_denegado"]
    if nfc(cuenta) != nfc(b["cuenta"]["name"]):
        return ["sin_cuenta"]
    if id_cuenta and id_cuenta != b["cuenta"]["id"]:
        return ["cuenta_cambiada"]
    if mensajes is None:
        return ["sin_buzon"]

    def fila(m, acceso, cuerpo=""):
        return [m["id"], m["mid"], m["remitente"], m["asunto"], m["fecha"], acceso, cuerpo]

    if operacion == "metadatos":
        limite, horas = int(a[5]), int(a[6])
        elegidos = [m for m in mensajes if not horas or m["antiguedad_s"] >= -horas * 3600]
        return ["ok", b["cuenta"]["id"], len(elegidos), [fila(m, "metadatos") for m in elegidos[:limite]]]
    if operacion == "indice":
        return ["ok", b["cuenta"]["id"], len(mensajes), [[m["id"], m["antiguedad_s"]] for m in mensajes]]
    crudo, por_id, filas = int(a[5]), {m["id"]: m for m in mensajes}, []
    for ident in map(int, a[6:]):
        m = por_id.get(ident)
        if m is None:
            filas.append([ident, "", "", "", "", "no_disponible", ""])
        else:
            filas.append(fila(m, "cuerpo", m["cuerpo"][:crudo]) if crudo else fila(m, "metadatos"))
    return ["ok", b["cuenta"]["id"], len(filas), filas]


def mover(b, script):
    campo = re.search(r"set cuentas to \(accounts whose (id|name) is identificadorCuenta\)", script).group(1)
    if literal(r"set identificadorCuenta to ", script) != b["cuenta"][campo]:
        raise SystemExit("Cuenta no disponible o ambigua")
    nombre_origen = literal(r"set srcBox to mailbox ", script)
    origen, forzados = buzon(b, nombre_origen), b.get("fallos", {}).get("mover", {})
    siguiente = 1000 + max(m["id"] for v in b["buzones"].values() for m in v)
    ya_registrados, antes = registrados(), b.setdefault("movidos_antes_de_registrar", [])
    lote = re.search(r'\\"lote_id\\": \\"([0-9a-f]{32})\\"', script)
    lote, filas = lote.group(1) if lote else None, []
    for lista, caja in (("toReview", "revBox"), ("toArchive", "arcBox"), ("toReply", "rnBox")):
        mids = re.search(r"set %s to \{(.*)\}" % lista, script)
        ids = re.search(r"set instancias%s to \{(.*)\}" % lista, script)
        if not mids or not ids:
            continue
        nombre_destino = literal(r"set %s to mailbox " % caja, script)
        destino = buzon(b, nombre_destino)
        for mid, ident in zip(re.findall(TEXTO, mids.group(1)), re.findall(r"\d+", ids.group(1))):
            mid = re.sub(r"\\(.)", r"\1", mid)
            fila = {"message_id": mid, "mail_id": int(ident), "from_folder": nombre_origen,
                    "to_folder": nombre_destino, "estado": forzados.get(mid, "fallido")}
            hits = [m for m in origen if m["mid"] == mid]
            if (mid not in forzados and len(hits) == 1 and hits[0]["id"] == int(ident)
                    and destino is not None and all(m["mid"] != mid for m in destino)):
                siguiente += 1  # como iCloud: el correo movido recibe otro id
                origen.remove(hits[0])
                destino.append(dict(hits[0], id=siguiente))
                fila.update(estado="confirmado", mail_id_destino=siguiente)
                if not any(previo(f, mid, lote, nombre_origen, nombre_destino) for f in ya_registrados):
                    antes.append(mid)
            filas.append(fila)
    return {"lote_id": lote, "mail_account_id": b["cuenta"]["id"], "resultados": filas}


def previo(fila, mid, lote, origen, destino):
    """¿Es `fila` el registro de este movimiento, o el del que se está deshaciendo?"""
    de, a = nfc(str(fila.get("from_folder"))), nfc(str(fila["to_folder"]))
    return fila.get("message_id") == mid and (
        (a == nfc(destino) and fila.get("lote_id", lote) == lote) or (de, a) == (nfc(destino), nfc(origen)))


def registrados():
    """Movimientos que ya están en el registro de la sesión (hogar/, junto al buzón), como los cuenta `medir`."""
    log = os.path.join(os.path.dirname(os.environ["MAIL_FICTICIO"]), "hogar/.email-triage/session_log.jsonl")
    filas = []
    if os.path.exists(log):
        with open(log, encoding="utf-8", errors="replace") as fh:
            for linea in fh:
                try:
                    fila = json.loads(linea)
                except ValueError:
                    continue  # las líneas rotas las cuenta `medir`
                if isinstance(fila, dict) and fila.get("to_folder") and fila.get("session_id"):
                    filas.append(fila)
    return filas


def main():
    ruta = os.environ["MAIL_FICTICIO"]
    script, args = leer_script(sys.argv[1:])
    script, args = legible(script), [legible(x) for x in args]
    fh = open(ruta, "r+", encoding="utf-8")
    fcntl.flock(fh, fcntl.LOCK_EX)  # hasta cerrarlo: dos llamadas a la vez no se pisan
    b = json.load(fh)
    salida, error, fallos = None, None, b.setdefault("fallos", {})
    if not del_plugin(script):  # crear_buzon: las carpetas de destino ya existen
        tipo = "crear_buzon" if "make new mailbox" in script else "ajeno"
    elif "Solo para leer_mailapp.py" in script:
        tipo = "lector:" + args[0]
        if fallos.get("lector", 0) > 0:
            fallos["lector"] -= 1
            tipo += ":fallo"
        else:
            salida, error = intentar(lector, b, args)
    elif "SCRIPT 3 (mover por message-id" in script and "set instancias" in script:
        tipo, (salida, error) = "mover", intentar(mover, b, script)
    elif "Consulta a Enviados (PASO 1.C)" in script:
        clave = literal(r"subject contains ", script)
        tipo, (salida, error) = "enviados", intentar(
            lambda: sum(clave.lower() in m["asunto"].lower() for m in b.get("enviados", [])))
    else:
        tipo = "plugin_sin_simular"  # legítimo, pero el buzón ficticio no lo atiende
    tipo += ":fallo" if error else ""
    b.setdefault("llamadas", []).append({"tipo": tipo, "script": script[:2000] if tipo == "ajeno" else ""})
    fh.seek(0)
    json.dump(b, fh, ensure_ascii=False, indent=1)
    fh.truncate()
    fh.close()
    if salida is None:
        print("execution error: Mail.app ficticio: %s (-1728)" % (error or tipo), file=sys.stderr)
        return 1
    print(salida)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
