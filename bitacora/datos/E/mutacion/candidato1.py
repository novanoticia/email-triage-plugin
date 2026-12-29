"""Candidato: escritura corta en registrar. Uso: EMAIL_TRIAGE_HOME=$(mktemp -d) python candidato1.py RAIZ_DEL_REPO"""
import os, resource, signal, sys
sys.path.insert(0, os.path.join(sys.argv[1], "plugins/email-triage/skills/email-triage/scripts"))
import triage_helpers as th
log = os.path.join(th.base_estado(), "session_log.jsonl")
fila = lambda n: {"session_id": "2026-12-29_1000", "message_id": "m%d@example.invalid" % n, "to_folder": "Revisar",
                  "score": 3, "modo_scoring": "determinista"}
print("1º", th.cmd_registrar(log, fila(1)))
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)          # disco lleno simulado: caben 60 bytes más
viejo = resource.getrlimit(resource.RLIMIT_FSIZE)
resource.setrlimit(resource.RLIMIT_FSIZE, (os.path.getsize(log) + 60, viejo[1]))
print("2º (escritura corta)", th.cmd_registrar(log, fila(2)))
resource.setrlimit(resource.RLIMIT_FSIZE, viejo)
print("3º (ya hay sitio)", th.cmd_registrar(log, fila(3)))
print(open(log).read())
v = th.cmd_verificar_sesion({"session_id": "2026-12-29_1000", "esperados": 3, "ruta": log})
print(v["registrados"], v["message_ids"])
