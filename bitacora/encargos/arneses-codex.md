# Encargo — tres hallazgos de Codex en los arneses (PR pequeño, antes de G)

El revisor automático dejó tres hallazgos en el PR 245, ya fusionado, y el
mantenedor los ha reproducido. Quiere un PR nuevo y pequeño, sin subir
versión, con cada arreglo acompañado de un test que falle antes.

Copia de trabajo: `/home/user/workspace/campana/wt-arn2`, rama
`perplexity/arneses-codex`, que sale de `main` (`843a57e`). Sin push.

1. **`scripts/medir_delegado.py`**: `exportar --ids 5-1` exporta el banco
   entero en vez de dar error. `range()` da una lista vacía y `preparar()` la
   toma por «sin selección»; guarda `ids: []` y la importación evalúa también
   el banco entero. Rechaza el rango descendente (y cualquier selección que
   quede vacía) antes de generar los encargos.
2. **`scripts/osascript_ficticio.py`**: acepta el nombre de la cuenta donde el
   script exige su id. Con `mail_account_id: "iCloud"` y un buzón cuyo id es
   `CUENTA-FICTICIA-1`, mueve el correo, devuelve `estado: "confirmado"` y el
   recibo sustituye el valor incorrecto por el id real. El script generado usa
   `accounts whose id is …`: Mail.app lo rechazaría. Comprueba el campo que
   selecciona el script (`id` o `name`), no los dos.
3. **`scripts/osascript_ficticio.py`**: `del_plugin` borra también las
   constantes. Cambiar `tell application "Mail"` por `"Finder"`, o el límite
   del bucle de comprobación de 3 a 0, sigue dando `del_plugin=True`, y el
   simulador puede devolver un movimiento confirmado sin contar ningún script
   ajeno. Normaliza solo los campos variables del generador y conserva las
   constantes que determinan el comportamiento.

Cómo:
- Para cada uno: primero reproduce el fallo con una orden, luego un commit con
  el test en rojo y otro con el arreglo. Mira si `sesion_ficticia.py` tiene el
  mismo defecto que el 1 (`preparar --ids`) y dilo.
- No renombres ni quites campos de la salida de `medir`. No toques `plugins/`.
- Los tests que ya hay no se cambian. Si alguno dependía del defecto, para y
  dímelo.
- En el 3, cuidado con lo contrario: que un script legítimo del plugin (todas
  las variantes de `montar-mover`, los cuatro de la plantilla consolidada, con
  datos con comillas, barras y tildes) siga saliendo `del_plugin=True`. Añade
  esa comprobación al test.
- Suite con Python 3.13 y 3.9, e `i18n_validar.py`.

Entrega: informe en `/home/user/workspace/campana/informes/arneses-codex.md`
(30 líneas): por hallazgo, orden que lo reproduce, rojo, verde y efecto sobre
mediciones ya guardadas. Un mensaje de ocho líneas a `/root`.
