"""Escribe equivalentes.json: número de mutante -> motivo."""
import json
G = {
 "20 21 26 27": "valor por defecto de getattr(os, 'O_…'): el atributo existe en macOS y Linux",
 "43": "rmdir rechaza una carpeta que no está vacía",
 "62 63": "sin dirección o sin dominio ninguna entrada del filtro casa: any() ya da falso",
 "71 617": "el llamador solo pasa diccionarios internos, o trata [] y None igual",
 "84 85": "el centinela -1 se compara con m.end(), siempre mayor que 1",
 "187": "_cabecera nunca devuelve menos que su línea inicial, que ya es i+1",
 "191 192": "campos 0, 1 o -1: los tres quedan por debajo de 2",
 "205 221": "la línea es toda de «_» o empieza por «De:»; el segundo carácter decide lo mismo",
 "138": "i nunca es negativo: i < 0 e i < -1 son falsos",
 "155": "«cabecera» solo queda si no hay cita debajo, así que la segunda condición ya decide",
 "356 362 366": "lista de un solo elemento: [0] y [-1] son el mismo",
 "433 434 437 438 449 453 458 459 461 462 463 465": "con ancla o eco más cortos que el tramo, la comparación de tramos o la regla anterior ya decide lo mismo",
 "508 512": "solo evita repetir una pasada que no cambia nada, o reescribe un valor que ya era True",
 "574 580 587 592": "conteo booleano ya filtrado antes; con penalización ≥ 0 la atenuación devuelve el mismo valor",
 "721 755 760 776 782": "la rama reasigna el mismo tier, o la lista solo se llena con remitente de lectura",
 "922 947 991": "resultado nunca es None; sin lote el cierre previo no se usa; _valida_cierre ya rechazó el recibo inválido",
 "993 1019": "json.dumps ya escapa \\r y \\n",
 "1006": "os.close suelta el flock",
 "1079 1096 1098 1111 1125": "0 se sustituye por 0; la línea vacía falla igual en json.loads; faltan>0 implica registrados≠esperados",
 "1243": "estado-log siempre devuelve la ruta cuando va bien",
 "1271 1274 1280": "el filtro de controles posterior convierte igual \\r y \\n en espacio; el espacio vuelve a espacio",
 "840": "P2_CAUSAS es una tupla de textos: lo que no es texto nunca está en ella",
 "1393": "si reply se mueve, la lista ya se validó antes",
}
M = {int(x["id"].rsplit(":", 1)[1]): x["id"] for x in json.load(open("mutantes.json"))}
json.dump({M[int(n)]: t for k, t in G.items() for n in k.split()}, open("equivalentes.json", "w"), ensure_ascii=False, indent=1)
