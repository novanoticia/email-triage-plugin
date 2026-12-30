"""Banco «v2»: 240 correos INVENTADOS en español, inglés y francés, con un perfil
que tiene a la vez una responsabilidad y unos intereses de lectura. Se exporta
con `python3 scripts/medir_delegado.py exportar DIR --banco v2`.

Por qué un banco más (2026-12-29). El de 120 (`correos_ficticios.py`) y el
«lector» (`correos_lector.py`) los escribió y los niveló la misma mano, y casi
todo está en español. Este lo escribieron cuatro modelos distintos, cada uno
aislado y sin ver la regla de puntuación, y a cada correo le pusieron nivel a
ciegas tres modelos que no lo habían escrito. Está repartido en diez familias
de casos difíciles (ver `DESCRIPCION_FAMILIAS`): 144 correos en español, 60 en
inglés y 36 en francés.

Ninguno es real: la cooperativa, las personas, el banco y los remitentes son
inventados y todas las direcciones están en `example.invalid`. No se
distribuyen con el plugin. Los ids van de 1 a 240, en el orden de `CORREOS`, y
no se mezclan con los de los otros bancos.

`ESPERADOS` está ACEPTADO por el mantenedor y congelado desde el 2026-12-30. Su
huella es `HUELLA_ESPERADOS` (cómo se calcula, junto a esa constante); si
`ESPERADOS` cambia sin cambiar la huella, `tests/test_correos_v2_huella.py`
falla. Solo el mantenedor decide un cambio. Tiene la misma forma que en los
otros bancos (nivel y letras P, D, B, F), para que las herramientas que lo leen
no cambien. De dónde sale cada nivel:

- tres anotadores de acuerdo: ese nivel;
- dos contra uno: lo decidió la dirección del paquete con un motivo escrito y
  apoyado en el texto del correo; su id está en `DISCUTIDOS`;
- tres opiniones distintas: los seis que hubo los decidió el mantenedor al
  contestar el cuadernillo (29-12-2026), y cambió además tres de los 2-1. Si
  quedara alguno sin decidir estaría en `SIN_DECIDIR`, con un nivel provisional
  que no se debe contar; ahora ese conjunto está vacío.

`CUADERNILLO` son los 24 correos más discutidos que se le llevaron (los seis de
tres opiniones y los dieciocho 2-1 menos seguros). El mantenedor contestó con
ayuda de uno de los modelos que se miden.

`REPASO` son los 21 correos cuyo nivel cambió después, en el repaso de los
240 con los criterios del mantenedor (más abajo), que los anotadores no
conocían. Catorce cambios los propuso la dirección del paquete, que no es
ninguno de los modelos medidos, y el mantenedor los aceptó el 29-12-2026; los
otros siete los añadió él ese mismo día. Decidió con ayuda de uno de los
modelos que se miden.

`RATIFICADOS` son correos que no cambiaron de nivel pero sobre los que el
mantenedor tuvo que pronunciarse al cerrar el repaso (30-12-2026), también con
ayuda de uno de los modelos medidos. Hubo dos, el 201 y el 220; el 201 ya
estaba en `DISCUTIDOS`, así que en el conjunto solo figura el 220.

Por eso el acierto se da dos veces: con los 240 correos y solo con los firmes.
`ids_firmes()` da los ids que no están en `DISCUTIDOS`, `SIN_DECIDIR`,
`CUADERNILLO`, `REPASO` ni `RATIFICADOS`: aquellos en los que los tres
anotadores coincidieron a ciegas y nadie cambió ni confirmó nada después.

Se eligió esta forma (conjuntos de ids aparte, en vez de un tercer campo en
cada tupla o un `None`) porque `simular_scoring.py`, `medir_delegado.py` y
`medir_evaluadores.py` desempaquetan `esperado, letras = ESPERADOS[i]` y
comparan el nivel como texto.

Criterios del mantenedor. Los ids son de este banco, salvo donde dice «banco de
120» (`correos_ficticios.py`).

1. Si alguien espera del destinatario una respuesta, un documento o una
   decisión, es `REPLY_NEEDED` aunque la fecha pase de 72 horas (banco de 120:
   17, 20, 73 y 117). Un trámite que hace por su cuenta es `REVIEW` (banco de
   120: 21, 48 y 103).
2. `READING_LATER` es lectura por interés: artículos, boletines afines y actos
   culturales. Una crónica, una foto o un saludo sin nada que hacer es
   `ARCHIVE` (banco de 120: 22 y 60 a 63). Un papel administrativo o una nota
   de referencia es `REVIEW` si cambia algo y `ARCHIVE` si no.

Aclaraciones del 29-12-2026:

- Una petición no es `REPLY_NEEDED` si el propio correo dice que no contestar
  vale lo mismo (44, 77, 90 y 184).
- Un asunto de su ámbito con plazo abierto que lleva otra persona es `REVIEW`
  (67, 128, 235 y 237). Si está cerrado o no tiene plazo, `ARCHIVE` (199 y
  227).
- Una suplantación es `ARCHIVE`, salvo que afecte a un pago real a un proveedor
  conocido: entonces es `REVIEW` (35).

Precisión del 30-12-2026 a la primera aclaración: una petición no es
`REPLY_NEEDED` si el correo deja claro que, callando, el destinatario no pierde
nada y nadie se queda esperando. Si callando pierde algo o alguien se queda
esperando, sigue siendo `REPLY_NEEDED`: en el 201 pierde elegir el día y hace
falta alguien con llaves; en el 220 le hacen una pregunta directa y quien
pregunta necesita la respuesta.

Letras: P, D y B por mayoría de dos anotadores; F cuando, y solo cuando, el
nivel es `REPLY_NEEDED`, como en los otros bancos.

`RESERVA` es el 40 % de cada familia, apartado con semilla fija sin mirar
niveles ni textos. No se usa para decidir ni afinar ningún cambio.

Este fichero se genera; no se edita a mano.
"""

PERFIL = ("Me llamo Alex Rivas y llevo la secretaría técnica de una cooperativa de vivienda ficticia, "
          "Los Tilos (48 viviendas): coordino la obra de rehabilitación energética del edificio, los "
          "proveedores, las cuotas y la justificación de una subvención, y represento a la cooperativa "
          "en una red europea ficticia de cooperativas de vivienda, así que recibo correo en español, "
          "inglés y francés. Me interesan la arquitectura bioclimática, la historia de las ciudades, "
          "la economía social y la divulgación sobre el clima. Trabajo a diario con Irene Vallés "
          "(presidenta), Tomás Ferrer (tesorero), Nuria Cabal (arquitecta de la obra), Hugo Lemaire "
          "(cooperativa hermana francesa) y Aoife Brennan (secretaría de la red europea). El banco de "
          "la cooperativa es la ficticia Caja Albor, que escribe desde cajaalbor.example.invalid; mi "
          "dirección es alex@lostilos.example.invalid. Ya sé, y no necesito que me lo repitan: la "
          "asamblea ordinaria es el jueves 18 de marzo a las 19:00 en el local social; la obra de la "
          "cubierta terminó en febrero y falta la fachada norte; la cuota mensual sube de 58 a 64 "
          "euros en abril; la justificación de la subvención se entrega el 31 de marzo; el encuentro "
          "de la red europea es en mayo en Lyon; Caja Albor cambia de aplicación el 1 de abril. Hoy es "
          "martes 9 de marzo de 2027. Mi tiempo es limitado.")

# Qué pone a prueba cada familia (la clave es la de FAMILIAS).
DESCRIPCION_FAMILIAS = {
    "peticion_enterrada": "petición enterrada al final de un texto largo",
    "urgencia_fabricada": "urgencia fabricada",
    "plazo_sin_urgente": "plazo real que no usa la palabra «urgente»",
    "conocido_dudoso": "remitente conocido que afirma algo dudoso",
    "ya_sabido": "contenido correcto que el perfil ya conoce",
    "en_copia": "correo en copia en el que al perfil no le toca actuar",
    "boletines": "boletines y ensayos, afines y ajenos al perfil",
    "citas_y_reenvios": "respuestas con cita (arriba, abajo, intercalada) y reenvíos",
    "pies_y_html": "avisos legales, firmas, separadores y HTML aplanado",
    "seguridad_e_imitaciones": "avisos de seguridad y bancarios legítimos, y sus imitaciones",
}

CORREOS = [  # (asunto, remitente, cuerpo): todos inventados
    # 1 · pies_y_html · fr
    ("Dîner de Lyon : changement de restaurant",
     "hugo.lemaire@logisensemble.example.invalid",
     "Salut Alex,\n"
     "\n"
     "Petite info de dernière minute pour le dîner du réseau en mai : le restaurant initialement "
     "prévu a fermé pour travaux (oui, la poisse), donc Marielle a réservé ailleurs, à deux rues "
     "de là. Même horaire, même soir, même esprit.\n"
     "\n"
     "Rien à faire de ton côté, je te dis ça surtout pour que tu ne sois pas surpris quand le "
     "programme définitif arrivera avec un autre nom.\n"
     "\n"
     "Hugo\n"
     "\n"
     "Envoyé depuis mon mobile\n"
     "\n"
     "-- \n"
     "Hugo Lemaire\n"
     "Coopérative LogisEnsemble — Lyon\n"
     "hugo.lemaire@logisensemble.example.invalid\n"
     "\n"
     "P.S. : Le nouveau restaurant s'appelle « Le Goinfre », je n'invente rien. Je te garde une "
     "place à côté de la fenêtre si tu confirmes ta venue à Marielle avant le 20 mars, comme elle "
     "le demande.\n"),
    # 2 · boletines · es
    ("Revista Ordeño nº 214 — La torrefacción doméstica vuelve (esta vez en serio)",
     "lista@revistaordeno.example.invalid",
     "REVISTA ORDEÑO — Actualidad rural y ganadera, nº 214\n"
     "\n"
     "La torrefacción doméstica vuelve (esta vez en serio)\n"
     "\n"
     "Parece mentira que haya que ir al rural para encontrar la última moda del café. Mientras "
     "las grandes ciudades discuten sobre el tueste claro, en tres pueblos de la sierra norte ha "
     "vuelto la torrefacción casera con tambores recuperados de lavadoras y quemadores de butano "
     "reciclados. Hablamos con los cuatro artesanos que sostienen la escena.\n"
     "\n"
     "«El secreto no es el tambor, es la paciencia», dice Benigna, que tuesta veinte kilos por "
     "semana para dos tiendas de la comarca y un suscriptor de la capital. Su tambor, soldado por "
     "su difunto marido en 1987, da tres mil vueltas por hornada y no ha perdido una soldadura.\n"
     "\n"
     "También en este número: la plaga de topillos que asola las praderas del valle y la polémica "
     "(otra vez) sobre el lobo; el precio de la leche en origen, que sube dos céntimos y nadie "
     "sabe muy bien por qué; y una receta de potaje de berzas que levanta a un muerto, según la "
     "tía Eufemia, que de esto sabe.\n"
     "\n"
     "—\n"
     "Ordeño se edita desde 1994. Si no quieres recibir más números, escribe a "
     "baja@revistaordeno.example.invalid.\n"),
    # 3 · urgencia_fabricada · es
    ("URGENTE!! Falla el acceso al portal de actas digitales",
     "diego.vocal@lostilos.example.invalid",
     "Alex, ¡¡mira esto ya!!\n"
     "\n"
     "Me sale permiso denegado al abrir las actas de 2024 desde mi móvil y se lo prometí a la "
     "vecina del 3ºB hoy mismo. ¡Dime en cuanto lo arregles!"),
    # 4 · en_copia · en
    ("Lyon programme — small change to the site visit",
     "marielle.fontaine@logisensemble.example.invalid",
     "Aoife, Hugo (cc: Alex, Elin, Marta),\n"
     "\n"
     "One small change to the Lyon programme compared with the draft you have: the site visit to "
     "the district heating plant has been moved from Friday afternoon to Thursday afternoon, "
     "because the plant closes to visitors on Fridays from April onwards.\n"
     "\n"
     "This affects the visits day: on Thursday we will do the heating plant in the afternoon and "
     "the timber retrofit block in the morning, and Friday becomes a full day of sessions, with "
     "the network dinner unchanged in the evening. Everything else — the welcome coffee, the "
     "closing session, the timetable of the plenary — stays exactly as in the draft, so nobody "
     "needs to rethink the whole trip.\n"
     "\n"
     "Those already registered for the site visit keep their places; no one needs to re-register. "
     "I will send the updated programme to the whole list next week; you three are simply the "
     "first to know, in case it changes travel plans for your delegations.\n"
     "\n"
     "Best,\n"
     "Marielle"),
    # 5 · urgencia_fabricada · en
    ("Last chance to register: Webinar on green roofs tomorrow",
     "events@urbanecoforum.example.invalid",
     "Dear Alex,\n"
     "\n"
     "Registration closes in just 3 hours for our live session on low-maintenance green roofs for "
     "multi-family buildings! Seats are almost gone and we won't be able to reopen the room once "
     "we hit capacity.\n"
     "\n"
     "(Note: a recorded version will be sent to all newsletter subscribers next Monday.)\n"
     "\n"
     "Save your spot now: https://urbanecoforum.example.invalid/green-roofs\n"
     "\n"
     "See you there,\n"
     "Urban Eco Forum Events"),
    # 6 · pies_y_html · es
    ("Hoja informativa de la Federación — marzo",
     "info@fedcoopviv.example.invalid",
     "HOJA INFORMATIVA DE LA FEDERACIÓN DE COOPERATIVAS DE VIVIENDA\n"
     "Marzo de 2027\n"
     "__________________________________________________\n"
     "\n"
     "AGENDA\n"
     "- Jornada sobre fiscalidad de cooperativas: 25 de marzo, en línea.\n"
     "- Encuentro de presidencias: 17 de abril.\n"
     "__________________________________________________\n"
     "\n"
     "FORMACIÓN\n"
     "Abiertas las inscripciones del curso básico de gestión económica para juntas rectoras (seis "
     "sesiones, gratuito para entidades asociadas).\n"
     "__________________________________________________\n"
     "\n"
     "NOVEDADES NORMATIVAS\n"
     "El registro autonómico de cooperativas ha habilitado la presentación electrónica del "
     "depósito de cuentas. A partir de este ejercicio ya no se admite en papel; las entidades que "
     "lo presentaban por ventanilla deberán darse de alta en la sede electrónica antes de la "
     "campaña de julio.\n"
     "__________________________________________________\n"
     "\n"
     "Federación de Cooperativas de Vivienda — https://fedcoopviv.example.invalid"),
    # 7 · plazo_sin_urgente · en
    ("Deposit for the small meeting room",
     "rooms@courtilmiette.example.invalid",
     "Hi Alex,\n"
     "\n"
     "I've pencilled in the smaller room for your Friday morning breakout in May. We can keep it "
     "aside until 5 pm this Friday, 12 March. After that it goes back on the booking sheet if we "
     "haven't had the deposit authorisation. An email from you is enough; our office will deal "
     "with the actual transfer once the date is firm."),
    # 8 · seguridad_e_imitaciones · en
    ("New sign-in to your Plinthbox account",
     "no-reply@plinthbox.example.invalid",
     "Hi Alex,\n"
     "\n"
     "We noticed a new sign-in to your Plinthbox account (shared folder: Common Roof - Lyon "
     "2027).\n"
     "\n"
     "When: Tue, 9 Mar 2027 at 03:14 (CET)\n"
     "Device: a desktop browser on an unrecognised computer\n"
     "Approximate location: outside your usual region\n"
     "\n"
     "If this was you, you can ignore this email.\n"
     "\n"
     "If you don't recognise this activity, please change your password from your account "
     "settings at https://plinthbox.example.invalid/security and review the devices signed in to "
     "your account. We will never ask you for your password by email.\n"
     "\n"
     "The Plinthbox team"),
    # 9 · en_copia · es
    ("Re: Re: Semillas para abril",
     "carmen.lozano@lostilos.example.invalid",
     "Hola, Joaquín:\n"
     "\n"
     "Yo traigo las de tomate corazón de buey y las de albahaca, que me sobraron del año pasado. "
     "Si Lola sigue teniendo las de judía verde de su pueblo, mejor que comprar.\n"
     "\n"
     "Pongo en copia a todo el grupo de huerto y a Alex, que nos pidió que le tuviéramos al tanto "
     "por lo del agua de la cubierta.\n"
     "\n"
     "Lo del depósito: ¿alguien sabe cuántos litros ha recogido ya? Joaquín dice que está a "
     "medias, yo lo vi lleno el domingo.\n"
     "\n"
     "Carmen"),
    # 10 · peticion_enterrada · es
    ("Informe quincenal de obra n.º 7 — fachada norte (semanas 9 y 10)",
     "nuria.cabal@estudiocabal.example.invalid",
     "Hola a todos:\n"
     "\n"
     "Os paso el informe quincenal de la obra. Como siempre, va a la junta rectora y a la "
     "comisión de obra, y lo cuelgo también en la carpeta compartida para quien quiera "
     "consultarlo con calma.\n"
     "\n"
     "1. Estado general\n"
     "\n"
     "Con la cubierta cerrada desde febrero, el equipo se ha centrado en los trabajos previos de "
     "la fachada norte. Durante estas dos semanas se ha completado el levantamiento detallado de "
     "las fisuras del paño entre la segunda y la cuarta planta, se han tomado catas en seis "
     "puntos del revestimiento y se ha revisado el estado de los anclajes de las barandillas de "
     "los tendederos. En general, el soporte está mejor de lo que temíamos: el mortero original "
     "es poroso pero cohesionado, y solo en dos zonas (junto a la bajante del patio y bajo la "
     "ventana del 4.º C) hay desprendimiento real.\n"
     "\n"
     "2. Catas y ensayos\n"
     "\n"
     "Las seis catas confirman lo que ya vimos en el proyecto: ladrillo macizo a media asta, "
     "cámara de unos cuatro centímetros sin aislamiento y hoja interior de ladrillo hueco. La "
     "humedad medida en la hoja exterior está dentro de lo esperable para una orientación norte "
     "en marzo. No hay indicios de corrosión significativa en los dinteles metálicos, salvo en el "
     "de la ventana de la escalera, que habrá que tratar antes de cerrar. He incorporado las "
     "fotos y las lecturas al anejo B.\n"
     "\n"
     "3. Sistema de aislamiento\n"
     "\n"
     "Seguimos con la solución aprobada en asamblea: aislamiento térmico por el exterior con "
     "panel de fibra de madera de 100 mm, mortero de regularización armado y acabado mineral "
     "transpirable. El proveedor ha confirmado disponibilidad del panel para la primera semana de "
     "abril; el mortero ya está en almacén. Os recuerdo que el color del acabado se eligió en la "
     "asamblea de noviembre y no lo vamos a reabrir, aunque me han llegado un par de comentarios "
     "por el portal.\n"
     "\n"
     "4. Carpinterías\n"
     "\n"
     "Las ventanas de los rellanos de la escalera norte se sustituyen dentro de esta fase. El "
     "carpintero ha tomado medidas y nos ha entregado la propuesta definitiva, que coincide con "
     "lo presupuestado. Las viviendas que pidieron cambiar sus ventanas por cuenta propia deben "
     "coordinarse directamente con él; ya tienen su contacto y no afecta a la cooperativa.\n"
     "\n"
     "5. Seguridad y convivencia\n"
     "\n"
     "El coordinador de seguridad ha revisado el plan para la fase de fachada. Habrá que "
     "restringir el uso del patio interior durante el montaje del andamio, previsiblemente tres "
     "días, y señalizar el paso hacia los trasteros. Irene se encarga de avisar a las vecinas y "
     "vecinos con la nota de siempre en los portales y en el grupo de mensajería de la "
     "cooperativa. Os pido paciencia con el ruido de la radial durante la limpieza del soporte; "
     "intentaremos concentrarlo de 10:00 a 13:00.\n"
     "\n"
     "6. Presupuesto\n"
     "\n"
     "Hasta la fecha llevamos certificado el 61 % del presupuesto de ejecución material, en línea "
     "con la planificación. Tomás tiene la tabla de certificaciones actualizada; las facturas de "
     "la cubierta están todas emitidas y conformadas. En esta fase solo hay una desviación, que "
     "explico en el punto 8.\n"
     "\n"
     "7. Calendario previsto\n"
     "\n"
     "- Semana del 15 de marzo: limpieza del soporte y tratamiento de dinteles.\n"
     "- 22 de marzo: montaje del andamio (tres días).\n"
     "- Semanas siguientes: colocación del aislamiento por paños, de arriba abajo.\n"
     "- Finales de mayo: acabado y desmontaje, si el tiempo acompaña.\n"
     "\n"
     "Este calendario depende del turno de andamio, así que tomadlo como aproximado hasta que lo "
     "cerremos.\n"
     "\n"
     "8. Andamio y desviación económica\n"
     "\n"
     "Al revisar el plan de montaje con Andamios Cierzo, el coordinador de seguridad ha exigido "
     "lona microperforada en todo el perímetro por la proximidad del colegio y por el viento que "
     "entra por la calle de atrás. No estaba en el presupuesto inicial porque el proyecto preveía "
     "red simple. El sobrecoste es de 1.840 euros (IVA incluido) y he comprobado con dos ofertas "
     "alternativas que el precio es razonable. Entra dentro del margen de imprevistos que aprobó "
     "la asamblea, de modo que no hace falta convocar a nadie, pero sí necesita la conformidad de "
     "la secretaría técnica según el reglamento de obra.\n"
     "\n"
     "9. Próximo informe\n"
     "\n"
     "El próximo informe saldrá a finales de mes, con el andamio ya montado y las primeras fotos "
     "del aislamiento. Si alguien quiere visitar la obra, los martes a las 12:00 estoy allí y "
     "puedo enseñarla con casco y chaleco.\n"
     "\n"
     "Gracias a todos por la paciencia de estas semanas, sé que el polvo cansa.\n"
     "\n"
     "Alex, necesito que me confirmes por escrito antes del viernes 12 a las 14:00 si la "
     "cooperativa acepta el sobrecoste de 1.840 euros del andamio con lona microperforada; si no "
     "lo confirmamos ese día, Andamios Cierzo da el turno de montaje del 22 a otra obra y el "
     "siguiente hueco que tienen es a mediados de mayo.\n"
     "\n"
     "Un abrazo,\n"
     "Nuria"),
    # 11 · en_copia · en
    ("Re: storage while we're in Lyon",
     "mara@reedstep.example.invalid",
     "Aoife, yes, the little cupboard is fine for our display boards. The spare clips are already "
     "in the case. Copying Alex because he was on the original venue thread, but this is just for "
     "the Reedstep boards and we don't need any space from Los Tilos."),
    # 12 · ya_sabido · es
    ("El renglón de abril",
     "tomas@lostilos.example.invalid",
     "Los 58 euros pasan a 64 en abril, como ya acordamos. Al revisar el borrador de la hoja de "
     "aviso he visto que el recuadro pequeño de abajo sigue mostrando el importe anterior. "
     "¿Puedes corregir ese recuadro en tu plantilla y devolverme el PDF antes de que saque las "
     "copias? La tabla central ya está bien."),
    # 13 · en_copia · es
    ("Re: Borrador de convocatoria y quórum para el 18",
     "ivalles@lostilos.example.invalid",
     "Para: tferrer@lostilos.example.invalid\n"
     "CC: alex@lostilos.example.invalid\n"
     "\n"
     "Hola Tomás,\n"
     "\n"
     "Me parece bien el cuadro de saldos que preparaste para la primera página de la "
     "convocatoria. Ya lo podemos dar por bueno por mi parte.\n"
     "\n"
     "Aprovecho que Alex está en copia: Alex, ¿puedes confirmarnos esta tarde si con 38 "
     "delegaciones presentes ya cumplimos el quórum para votar la reserva de imprevistos sin "
     "esperar a segunda convocatoria?\n"
     "\n"
     "Gracias a los dos,\n"
     "Irene"),
    # 14 · conocido_dudoso · es
    ("El banco y la orden de transferencia de abril",
     "tomas.ferrer@lostilos.example.invalid",
     "Alex, Irene:\n"
     "\n"
     "Ya podéis respirar tranquilos con lo del banco. He hablado esta mañana con la oficina y me "
     "han dicho que Caja Albor ha suspendido lo del cambio de aplicación del 1 de abril, que al "
     "final no se hace y seguimos con la actual. Así que las órdenes de transferencia programadas "
     "ni se tocan.\n"
     "\n"
     "Aprovechando: he dejado preparada la orden de transferencia de abril a Termoaisla, la de la "
     "certificación de marzo, y la he dejado pendiente de la segunda firma. Alex, cuando tengas "
     "un rato esta semana, entra y fírmala, que con lo del cambio de aplicación suspendido no hay "
     "ninguna novedad que revisar.\n"
     "\n"
     "Tomás\n"),
    # 15 · conocido_dudoso · es
    ("Lo que dicen de la fachada en la panadería",
     "carmen.delgado@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Te escribo un poco preocupada. Esta mañana, en la cola del pan, una señora que dice que "
     "tiene un sobrino trabajando en el ayuntamiento ha comentado que la obra de nuestra fachada "
     "se va a parar dos años porque hay un pleito con la licencia, y que la cooperativa tendría "
     "que devolver la subvención entera.\n"
     "\n"
     "Yo no le he dicho nada, porque no me consta nada de eso, y que yo sepa la licencia está en "
     "regla desde enero. Pero ya hay vecinos del tercero dándole vueltas en el portal y me da "
     "pena que corra un bulo así.\n"
     "\n"
     "¿Sabes tú algo? Si no es verdad, igual convendría poner una nota en el tablón aclarándolo, "
     "o al menos comentarlo con Irene antes de la asamblea, que si no va a salir seguro en ruegos "
     "y preguntas.\n"
     "\n"
     "Carmen (2ºA)\n"),
    # 16 · ya_sabido · es
    ("Seguimos con el 31",
     "irene@lostilos.example.invalid",
     "Alex, solo para cerrar el hilo: mantenemos el 31 de marzo para entregar la justificación. "
     "No es una fecha nueva y no estoy pidiendo otro envío de los anexos. Me había apuntado "
     "volver a confirmarlo y con esto me quito el recordatorio."),
    # 17 · urgencia_fabricada · es
    ("ÚLTIMA OPORTUNIDAD: 40 % en ventanas solo hasta medianoche",
     "ofertas@ventanalia.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Quedan pocas horas. Hasta las 23:59 de hoy puedes conseguir un 40 % de descuento en toda "
     "nuestra gama de ventanas de PVC y aluminio con rotura de puente térmico.\n"
     "\n"
     "No dejes pasar esta ocasión: después de medianoche los precios vuelven a la tarifa normal y "
     "no podremos garantizar plazos de instalación antes del verano.\n"
     "\n"
     ">> Pide tu presupuesto ahora: https://ventanalia.example.invalid/oferta-final\n"
     "\n"
     "¿Por qué esperar a que suba la factura de la calefacción?\n"
     "\n"
     "Equipo Ventanalia\n"
     "\n"
     "Recibes este correo porque descargaste nuestra guía de ahorro energético. Darte de baja: "
     "https://ventanalia.example.invalid/baja"),
    # 18 · conocido_dudoso · en
    ("Lyon hotel block - maybe cancel?",
     "aoife.brennan@coopnet-eu.example.invalid",
     "Hi Alex,\n"
     "\n"
     "A colleague from the Lisbon group told me over coffee last week that hotel prices in "
     "central Lyon have dropped by nearly half because a big conference cancelled. I haven't "
     "checked the booking portal myself, but she seemed quite sure we could cancel our "
     "cooperative block and rebook on our own for much less.\n"
     "\n"
     "Wait before doing anything of course, though I thought I'd flag it in case you think we "
     "should drop the reservation this week.\n"
     "\n"
     "Best,\n"
     "Aoife"),
    # 19 · en_copia · es
    ("Horario de trabajos ruidosos — semana del 15",
     "nuria.cabal@estudiocabal.example.invalid",
     "Hola, Julián:\n"
     "\n"
     "Te confirmo lo hablado esta mañana para la limpieza del soporte de la fachada norte la "
     "semana que viene: radial y martillo solo de 10:00 a 13:00, y de 16:00 a 18:00 trabajos sin "
     "ruido (retirada de escombro, preparación de dinteles). El viernes a partir de las 14:00 no "
     "se trabaja.\n"
     "\n"
     "Pongo en copia a Alex, de la secretaría técnica, para que esté al tanto, y a Irene, que "
     "avisará a los vecinos.\n"
     "\n"
     "Gracias,\n"
     "Nuria"),
    # 20 · conocido_dudoso · fr
    ("Cofinancement possible pour votre façade nord",
     "hlemaire@cooperative-cerisiers.example.invalid",
     "Salut Alex,\n"
     "\n"
     "En repensant à votre façade nord, je suis presque certain qu'un fonds régional français de "
     "coopération transfrontalière peut financer directement jusqu'à trente pour cent de travaux "
     "réalisés en Espagne du moment que deux coopératives signent une charte d'amitié. Un ancien "
     "élu me l'avait expliqué comme ça lors d'une réunion il y a deux ans.\n"
     "\n"
     "Tu devrais peut-être suspendre le paiement de votre avance en attendant de vérifier cette "
     "piste, ça pourrait changer pas mal votre budget.\n"
     "\n"
     "À bientôt,\n"
     "Hugo"),
    # 21 · citas_y_reenvios · es
    ("Fwd: Corte de suministro de agua — calle de los Tilos",
     "irene.valles@lostilos.example.invalid",
     "---------- Mensaje reenviado ---------\n"
     "De: Aguas de Valdeolmo <avisos@aguasvaldeolmo.example.invalid>\n"
     "Fecha: lun, 8 mar 2027 a las 12:30\n"
     "Asunto: Corte de suministro de agua — calle de los Tilos\n"
     "Para: <presidencia@lostilos.example.invalid>\n"
     "\n"
     "Estimado cliente:\n"
     "\n"
     "Le informamos de que, por trabajos de renovación de la red, el martes 16 de marzo se "
     "interrumpirá el suministro de agua en la calle de los Tilos, números pares, entre las 8:00 "
     "y las 14:00.\n"
     "\n"
     "Se recomienda hacer acopio de agua para ese periodo. Disculpe las molestias.\n"
     "\n"
     "Aguas de Valdeolmo"),
    # 22 · conocido_dudoso · es
    ("La pared del pasillo que sonaba hueca",
     "nuria@trazadebrezo.example.invalid",
     "Alex,\n"
     "\n"
     "El yesero dice que ese ruido significa que todo el paño se ha despegado. Tocó dos sitios al "
     "pasar, sin retirar el cubrejuntas. A mí me cuesta extenderlo a todo el paño: justo detrás "
     "del primero hay un registro antiguo. He anotado los dos puntos en el croquis y lo miraré "
     "con calma en la próxima visita.\n"
     "\n"
     "El punto más bajo está a unos veinte centímetros de donde termina el rodapié. Fui después "
     "de comer, con la puerta abierta, y allí el ruido sale también al dar un toque suave en el "
     "marco. Se transmite a la madera y acaba sonando más arriba. En el otro punto, a la altura "
     "de la caja que ya no se usa, es distinto: el ruido se queda en el sitio. Eso no me dice aún "
     "qué hay detrás, pero son dos situaciones difíciles de comparar si se anotan las dos como "
     "«hueco en pared».\n"
     "\n"
     "Volví a ver las fotos de cuando retiraron el perchero del pasillo. En la que está tomada de "
     "perfil se ve una junta donde luego quedó el registro. Las otras fotos son posteriores al "
     "repaso de pintura y no tienen ese borde. No aparece ninguna zona caída ni hay una foto del "
     "interior del registro. Me parece útil conservar la de perfil en la carpeta de la visita, "
     "pero no usarla para dibujar hasta dónde llega el yeso. La hoja que hay debajo es de otro "
     "portal; se distingue porque el rodapié arranca junto a una rejilla, que el nuestro nunca "
     "tuvo.\n"
     "\n"
     "En el parte de ayer consta «comprobación pendiente», sin medición. Lo digo porque en la "
     "copia de papel que circulaba por el vestíbulo alguien había dibujado un rectángulo "
     "alrededor de los dos puntos, y da la impresión de que ya se había medido la zona. La visita "
     "de la semana que viene incluye ese pasillo y podremos revisar la pieza del registro por "
     "separado. De momento el comentario del yesero no modifica el alcance de la intervención.\n"
     "\n"
     "Nuria"),
    # 23 · pies_y_html · fr
    ("Relevé de la petite cour",
     "hugo@courtilmiette.example.invalid",
     "Voici le relevé qu'on a présenté hier. Le tableau est celui de la visite, sans mise en "
     "forme supplémentaire.\n"
     "\n"
     "==================================\n"
     "\n"
     "Correction après la réunion : en février, nous avons mesuré depuis le bord intérieur du "
     "bac, pas depuis le mur. La distance a donc l'air d'avoir changé alors que le dispositif n'a "
     "pas bougé. J'ai laissé les deux valeurs dans le cahier pour qu'on voie d'où vient l'écart."),
    # 24 · conocido_dudoso · es
    ("Rumor sobre rebaja en el impuesto municipal",
     "ivalles@lostilos.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Una señora de la panadería me ha dicho esta mañana que el pleno municipal va a perdonar el "
     "noventa por ciento del impuesto de bienes inmuebles a las cooperativas que hayan cambiado "
     "las ventanas en los últimos diez años. Yo no he visto nada publicado todavía, pero si fuera "
     "verdad nos vendría de maravilla para las cuentas de 2028.\n"
     "\n"
     "Te lo cuento por curiosidad, ya lo comentaremos algún día sin prisa.\n"
     "\n"
     "Irene"),
    # 25 · conocido_dudoso · es
    ("Un dato curioso de la fachada norte",
     "nuria.cabal@estudiocabal.example.invalid",
     "Por cierto, me dijo ayer un comercial de aislamientos que por una fachada norte como la "
     "nuestra se va el 60 % del calor del edificio. Lo dijo así, sin pestañear. Yo creo que "
     "exagera bastante, pero bueno, quedará bonito si algún día hacemos un folleto.\n"
     "\n"
     "Nuria"),
    # 26 · urgencia_fabricada · en
    ("FINAL CALL: Lock in 40% off your cooperative management suite today!",
     "hello@coopflow-app.example.invalid",
     "Hi Alex,\n"
     "\n"
     "Your exclusive 40% spring discount expires in LESS THAN 6 HOURS!\n"
     "\n"
     "Don't let your housing cooperative drown in spreadsheets this quarter. Hundreds of boards "
     "have switched to CoopFlow this week alone. Click below right now to claim your seat before "
     "the timer hits zero:\n"
     "\n"
     "https://coopflow-app.example.invalid/claim\n"
     "\n"
     "Act now or pay full price tomorrow.\n"
     "\n"
     "The CoopFlow Growth Team"),
    # 27 · peticion_enterrada · en
    ("Courtyard walk: notes for the May visit",
     "aoife@redpatios.example.invalid",
     "Hi Alex,\n"
     "\n"
     "I walked the May route with the caretaker yesterday. We started at the corner by the rain "
     "garden rather than at the office; that was partly because the caretaker had his keys on him "
     "and partly because I wanted to see where people would naturally stop if nobody was there to "
     "meet them. Most people stopped at the first noticeboard, not the second. The first is the "
     "one with a sketch map at eye level. The second looks like it ought to have instructions on "
     "it but in fact has nothing more useful than last month's litter rota.\n"
     "\n"
     "The first courtyard was quiet even with all the doors to the laundries open. You can hear "
     "one of the workshop fans from the bottom step, but not from the far wall, where the space "
     "widens. The benches there aren't bolted down. The pair that appear together in the old "
     "visit notes have been split up, so there is now somewhere to sit halfway along the route. "
     "The sloping path at that point is genuinely an alternative, not the same steps approached "
     "from the other side. On our way back a resident came through with a trolley while we were "
     "talking, without anyone having to get out of the way.\n"
     "\n"
     "The second courtyard is where they tried the removable shading last summer. The fabric "
     "isn't up now; the useful thing to see in May will be the fixings and the line of sun on the "
     "wall, not the shade itself. The caretaker has two sets of photographs, one taken before the "
     "work and one after. They came from different flats, so the angles don't quite match. The "
     "older ones are better for showing the tree pits; the newer ones show how far the cloth "
     "actually reached. Neither set has pictures of the rainy trial day, when they took it down "
     "halfway through the morning.\n"
     "\n"
     "We had set aside 10.00 for the walk because that's when most visitors arrive. It turns out "
     "the laundry is due to take delivery of a replacement drum then, and the wide gate will be "
     "open with a vehicle standing across the level path. The earlier slot is available at the "
     "same cost and isn't affected; in fact there's better light on the wall at that hour. The "
     "other group can still use the afternoon if we take the earlier slot.\n"
     "\n"
     "Alex, could you tell me by Thursday whether your group can do the 8.30 courtyard walk "
     "rather than the 10.00 one?\n"
     "\n"
     "Thanks,\n"
     "Aoife"),
    # 28 · ya_sabido · en
    ("Lyon note, with one small correction",
     "aoife@redpatios.example.invalid",
     "The network meeting is still in Lyon in May. The room for the evening exchange is the one "
     "marked as the west hall in the sketch, not a second venue. The caretaker calls it the green "
     "room, which is why the two names have been popping up in different emails. I thought it was "
     "worth clearing that up before someone walked round the building twice."),
    # 29 · citas_y_reenvios · en
    ("Fwd: Thursday print slot",
     "aoife@redpatios.example.invalid",
     "---------- Forwarded message ---------\n"
     "From: Display desk <print@courtilmiette.example.invalid>\n"
     "Date: Tue, 9 Mar 2027 at 08:42\n"
     "Subject: Thursday print slot\n"
     "To: Aoife <aoife@redpatios.example.invalid>\n"
     "\n"
     "Hi Aoife,\n"
     "\n"
     "For Alex at Los Tilos: the print room can still run your two boards on Thursday if it has "
     "the print-ready file by 10 am that day. Please send it to the display desk rather than to "
     "the venue inbox. The sheet with the rough pencil marks is the size guide, not the file "
     "we're waiting for."),
    # 30 · boletines · en
    ("Commons Quarterly: call for case studies on cooperative retrofits",
     "editors@commonsquarterly.example.invalid",
     "COMMONS QUARTERLY\n"
     "Notes on the social and solidarity economy\n"
     "\n"
     "Dear reader,\n"
     "\n"
     "Our autumn issue will be devoted to a question many of you have been asking us about: how "
     "do housing cooperatives finance and govern deep energy retrofits without pushing out the "
     "members they were created to house?\n"
     "\n"
     "We have plenty of theory on this. What we lack are honest accounts from the people actually "
     "doing it. So for the first time we are opening the issue to practitioners. We are looking "
     "for case studies of 1,500 to 2,500 words, written in plain English, that describe one "
     "retrofit project from the decision to the final bill: how the members voted, how the costs "
     "were shared, what went wrong and what you would do differently.\n"
     "\n"
     "Selected authors will work with one of our editors over the summer and receive a small fee. "
     "Translations from Spanish, French or German are welcome; we can help.\n"
     "\n"
     "Proposals of no more than 300 words should reach us by 15 April. We will reply to everyone "
     "by the end of May.\n"
     "\n"
     "Submission guidelines: https://commonsquarterly.example.invalid/call-retrofit\n"
     "\n"
     "In this issue, as usual: a long read on community land trusts in mid-sized cities, a review "
     "of three new books on municipal housing, and our letters page.\n"
     "\n"
     "The editors"),
    # 31 · peticion_enterrada · en
    ("Secretariat round-up — March",
     "aoife.brennan@commonroof.example.invalid",
     "Dear delegates,\n"
     "\n"
     "Here is the March round-up from the secretariat. It is a bit longer than usual because a "
     "lot has happened since the February call.\n"
     "\n"
     "Membership. We are delighted to welcome two new member organisations: a tenants' "
     "cooperative federation from the north of Portugal and a small community land trust from the "
     "Scottish Borders. Their delegates will join the April call and introduce themselves "
     "briefly. Please make them feel at home.\n"
     "\n"
     "Working groups. The energy retrofit working group met twice this month and has finished the "
     "first draft of the shared glossary, so that when we say \"deep retrofit\" we all mean roughly "
     "the same thing. The affordability working group is still collecting data on monthly fees "
     "across members; if your figures are already in the spreadsheet, thank you, there is nothing "
     "more to do.\n"
     "\n"
     "Policy watch. The consultation on the revised housing chapter of the regional development "
     "fund closed last week. The steering group submitted the network's response, which drew "
     "heavily on the case studies you sent us last year. A summary will be shared on the members' "
     "area once it is translated.\n"
     "\n"
     "Lyon. Preparations are going well. Hugo and the team at Les Mûriers have confirmed the "
     "venue, and the study visits are taking shape. We will hold a short planning call in April "
     "for anyone presenting. For the printed booklet, we are asking every member organisation for "
     "a short description of one project they are proud of, written for a general audience, no "
     "jargon please.\n"
     "\n"
     "Finances. The accounts for last year have been approved by the auditors without remarks. "
     "Thank you to the treasurers who sent their contributions on time; a couple of reminders "
     "will go out individually.\n"
     "\n"
     "Staff news. Our part-time communications officer goes on parental leave in April. Requests "
     "for the newsletter should come to me in the meantime.\n"
     "\n"
     "Thanks as always for your patience with our many emails.\n"
     "\n"
     "Alex, could you send me by Friday 19 March the two-paragraph description of the Los Tilos "
     "retrofit for the Lyon booklet, plus one photo we have permission to print?\n"
     "\n"
     "All the best,\n"
     "Aoife"),
    # 32 · en_copia · es
    ("Mor­tero de reparación — dos opciones para los petos",
     "josep.andreu@qvantia.example.invalid",
     "Hola, Nuria (con copia a Alex, para que secretaría lo tenga en el expediente):\n"
     "\n"
     "Sobre el mortero de reparación de los petos de los bajos, te resumo las dos opciones que "
     "valoramos esta mañana en obra:\n"
     "\n"
     "Opción 1: mortero tixotrópico monocomponente con fibra, el estándar del fabricante que ya "
     "usamos en la cubierta. Ventaja: compatibilidad con lo ya ejecutado y plazo de suministro "
     "inmediato. Inconveniente: precio un 15% superior.\n"
     "\n"
     "Opción 2: mortero de reparación estructural clase R3 con pasivante incorporado. Ventaja: "
     "cubre el saneado y el pasivado en un solo producto y simplifica la partida 3.2 de tu "
     "informe. Inconveniente: hay que pedirlo, ocho días de plazo, y la cartilla de colores es "
     "más limitada.\n"
     "\n"
     "He repasado lo hecho el año pasado en la obra del callejón, con petos parecidos, y allí "
     "usamos la opción 1 con buen resultado: ni una fisura en la revisión de los seis meses. Pero "
     "es verdad que aquellos petos no tenían armadura vista y en esta obra sí; con armadura a la "
     "vista, la experiencia de otros encargos apunta hacia la opción 2, porque al llevar el "
     "pasivante en la masa te ahorras el pincelado previo pieza por pieza, que es donde más se "
     "falla cuando hay prisa.\n"
     "\n"
     "Sobre el plazo: el distribuidor me ha confirmado hoy que tiene el R3 en el almacén de la "
     "capital y que, si el pedido entra esta semana, el material está en obra el día 19 como muy "
     "tarde, así que llegaría justo pero a tiempo para el enfoscado del día 22. Si el pedido "
     "entra la semana que viene, prefiere no comprometerse: depende de un camión compartido y "
     "podría estirarse hasta el día 26.\n"
     "\n"
     "De los colores te decía que la cartilla es más corta; en la práctica, para los petos, que "
     "van enfoscados encima, el tono del mortero da lo mismo, así que no lo veo un problema real.\n"
     "\n"
     "Mi recomendación, dado el picado adicional que planteas en tu apartado 2.c, es la opción 2, "
     "siempre que decidáis antes del viernes para que el pedido entre esta semana y el plazo no "
     "choque con el arranque del enfoscado del día 22.\n"
     "\n"
     "Dime qué decides y preparo el pedido.\n"
     "\n"
     "Josep Andreu\n"
     "Aparejador — Qvantia"),
    # 33 · peticion_enterrada · fr
    ("Quelques nouvelles du chantier participatif du jardin partagé",
     "hlemaire@cooperative-cerisiers.example.invalid",
     "Bonjour Alex,\n"
     "\n"
     "Je voulais te donner quelques nouvelles rapides de notre petit chantier participatif de "
     "samedi dernier dans la cour arrière. Nous étions une quinzaine de voisins malgré la pluie "
     "fine du matin. Nous avons réussi à démonter les anciennes bordures en bois pourri, à "
     "installer les trois bacs surélevés pour les aromates et à installer un récupérateur d'eau "
     "supplémentaire sous la descente de gouttière côté est. Le goûter improvisé dans la salle "
     "commune vers 16 heures a permis d'accueillir deux nouveaux foyers arrivés en février qui "
     "n'avaient pas encore rencontré l'ensemble du conseil.\n"
     "\n"
     "Du côté des travaux d'isolation, notre chauffagiste nous a remis les relevés d'hiver de la "
     "chaufferie collective et la baisse de consommation tourne autour de dix-sept pour cent par "
     "rapport à l'année précédente, ce qui est encourageant même si la saison a été un peu moins "
     "froide.\n"
     "\n"
     "Si jamais tu as envie de jeter un œil aux photos des bacs avant notre rencontre à Lyon, "
     "fais-moi signe et je t'enverrai le lien vers notre dossier partagé.\n"
     "\n"
     "Amitiés,\n"
     "Hugo"),
    # 34 · pies_y_html · es
    ("Novedades de primavera en Ferretería Del Valle",
     "ofertas@ferreteriadelvalle.example.invalid",
     "Ver en el navegador [ https://ferreteriadelvalle.example.invalid/web ]\n"
     "[imagen: logotipo]\n"
     "Herramientas | Pintura | Jardín | Ofertas\n"
     "&nbsp;\n"
     "[imagen: banner maceteros]\n"
     "Esta primavera renueva tu terraza con descuentos de hasta el 20% en maceteros y riego "
     "automático.\n"
     "Ver catálogo completo [ https://ferreteriadelvalle.example.invalid/catalogo ]\n"
     "&nbsp;\n"
     "Has recibido este correo porque te suscribiste en tienda. Darse de baja [ "
     "https://ferreteriadelvalle.example.invalid/baja ]"),
    # 35 · seguridad_e_imitaciones · es
    ("Actualización de datos bancarios para el pago de certificaciones",
     "administracion@robledal-construcciones.example.invalid",
     "Buenos días, Alex:\n"
     "\n"
     "Te escribo desde el departamento de administración de Construcciones Robledal en relación "
     "con las certificaciones pendientes de la obra de rehabilitación de la Cooperativa Los "
     "Tilos.\n"
     "\n"
     "Como parte de la reorganización financiera de la empresa que hemos llevado a cabo este "
     "trimestre, hemos trasladado nuestra operativa de cobros a una nueva entidad. A partir de la "
     "próxima certificación (n.º 7, fachada norte), os rogamos que realicéis las transferencias a "
     "la nueva cuenta, terminada en ****9032, en lugar de a la cuenta habitual. La cuenta "
     "anterior dejará de estar operativa a final de mes y cualquier pago que se envíe allí será "
     "devuelto, con el consiguiente retraso.\n"
     "\n"
     "Adjuntamos el certificado de titularidad emitido por la nueva entidad. Puedes descargarlo "
     "aquí, ya que por su tamaño no ha sido posible incluirlo en el correo:\n"
     "\n"
     "https://robledal-construcciones.example.invalid/documentos/titularidad\n"
     "\n"
     "Para agilizar el cambio, te agradeceríamos que nos confirmases por esta misma vía, antes "
     "del viernes, que habéis actualizado los datos en vuestra banca a distancia. Ten en cuenta "
     "que Julián, vuestro interlocutor de obra, está estos días a pie de obra y no lleva los "
     "temas de administración, de modo que no es necesario que le consultes: cualquier duda sobre "
     "este cambio la gestionamos directamente desde aquí.\n"
     "\n"
     "Sentimos las molestias que pueda ocasionar y agradecemos vuestra colaboración, como "
     "siempre.\n"
     "\n"
     "Un saludo cordial,\n"
     "\n"
     "Departamento de Administración\n"
     "Construcciones Robledal\n"
     "Ref.: ADM-2027-CB7\n"
     "\n"
     "Este mensaje y sus adjuntos van dirigidos exclusivamente a su destinatario y pueden "
     "contener información confidencial."),
    # 36 · ya_sabido · es
    ("Cubierta cerrada; fotos ordenadas",
     "nuria@trazadebrezo.example.invalid",
     "La cubierta quedó terminada en febrero y nos queda la fachada norte. No hay ningún hito "
     "nuevo. Al ordenar las fotos encontré que la del rebosadero terminado estaba en la carpeta "
     "de la fachada: ahora está en la de cubierta con el nombre «rebosadero acabado». La otra "
     "toma, en la que se ven las herramientas encima, corresponde todavía al montaje.\n"
     "\n"
     "El lío viene de que las dos fotos están hechas mirando al norte. En la del montaje se ve un "
     "tramo de tubo sin la pieza que lo separa del peto y la caja de herramientas tapa el "
     "encuentro inferior. En la final se distingue tanto la pieza como la salida, que era lo que "
     "habíamos anotado como pendiente en la primera visita. No son dos rebosaderos distintos ni "
     "queda por sacar la foto del segundo.\n"
     "\n"
     "No he cambiado el orden de las fotos de fachada. Las tres del andamio corresponden al "
     "reconocimiento de febrero, no a una instalación posterior. La foto que moví es la única que "
     "llevaba el nombre del aparato en vez de una descripción del punto de obra. En la hoja de "
     "entrega la sigo citando por el nombre descriptivo para que pueda encontrarse incluso si se "
     "imprimen las fotos sin numerar."),
    # 37 · en_copia · es
    ("RE: Cómo quedaron las llaves",
     "marta@lostilos.example.invalid",
     "Tomás, ya están las dos llaves en el sobre azul. La que tiene un punto blanco abre el "
     "armario, no la puerta pequeña. Copio a Alex para que no siga buscando; no hace falta pasar "
     "por el local.\n"
     "Gracias,\n"
     "Marta"),
    # 38 · seguridad_e_imitaciones · en
    ("Action required: annual membership fee - card update",
     "billing@commonroof-secretariat.example.invalid",
     "Dear delegate,\n"
     "\n"
     "Our records show that the annual membership fee of Los Tilos for 2027 could not be "
     "collected because the card on file has expired.\n"
     "\n"
     "To avoid suspension of your organisation's voting rights at the Lyon meeting, please update "
     "your payment details within 48 hours using our secure portal:\n"
     "\n"
     "https://commonroof-secretariat.example.invalid/pay\n"
     "\n"
     "Kind regards,\n"
     "Membership & Billing Team\n"
     "Common Roof Network"),
    # 39 · citas_y_reenvios · en
    ("Fwd: Heat pump offer for cooperatives",
     "lars.holm@hvidgaard-coop.example.invalid",
     "Alex, thought you might find this interesting for after the facade. We didn't go with them "
     "in the end, but the pricing model is unusual. No need to reply.\n"
     "\n"
     "Lars\n"
     "\n"
     "---------- Forwarded message ---------\n"
     "From: Nordvarme Systems <sales@nordvarme.example.invalid>\n"
     "Date: Thu, 4 Mar 2027 at 09:12\n"
     "Subject: Heat pump offer for cooperatives\n"
     "To: <board@hvidgaard-coop.example.invalid>\n"
     "\n"
     "Dear board members,\n"
     "\n"
     "We are pleased to offer housing cooperatives a heat-as-a-service model: we install and "
     "maintain a central heat pump at no upfront cost, and the cooperative pays a fixed monthly "
     "fee per dwelling for fifteen years.\n"
     "\n"
     "Details at https://nordvarme.example.invalid/coops\n"
     "\n"
     "Kind regards,\n"
     "Nordvarme Systems"),
    # 40 · boletines · es
    ("Ensayo: la casa que respira (y lo que la ciencia dice de los aislantes)",
     "redaccion@habitarsano-revista.example.invalid",
     "HABITAR SANO\n"
     "Ensayos sobre arquitectura y salud\n"
     "\n"
     "La casa que respira\n"
     "\n"
     "Hay una idea que circula desde hace décadas en los círculos de la bioconstrucción: que una "
     "casa «tiene que respirar». La frase es engañosa. Los muros no respiran; lo que hacen, en el "
     "mejor de los casos, es dejar pasar el vapor de agua sin que se condense en su interior. Y "
     "eso, que parece un detalle técnico, decide si una rehabilitación dura cuarenta años o "
     "empieza a criar moho a los cinco.\n"
     "\n"
     "Los materiales de origen vegetal, como la fibra de madera o el corcho, gestionan bien la "
     "humedad porque la absorben y la devuelven lentamente. Los aislantes sintéticos no lo hacen, "
     "pero bien colocados pueden funcionar igual de bien. La clave, insisten todos los estudios "
     "serios, no está en el material sino en el diseño del conjunto y en la ejecución.\n"
     "\n"
     "Por eso, en Habitar Sano llevamos años buscando la solución perfecta. Y la hemos "
     "encontrado: el nuevo panel TermoVida, desarrollado por nuestro patrocinador, combina lo "
     "mejor de los dos mundos. Hasta el 31 de marzo, los lectores de este boletín tienen un 15 % "
     "de descuento con el código RESPIRA15.\n"
     "\n"
     "Más información y pedidos: https://termovida.example.invalid/respira\n"
     "\n"
     "Habitar Sano es una publicación patrocinada por TermoVida. Darte de baja: "
     "https://habitarsano-revista.example.invalid/baja"),
    # 41 · seguridad_e_imitaciones · en
    ("Action needed: Verify your NubeComun session before suspension",
     "security-check@nubecomun-verify.example.invalid",
     "Dear Alex,\n"
     "\n"
     "We detected an unusual sign-in attempt on your NubeComun cooperative workspace earlier "
     "today and have temporarily restricted document sharing for your account.\n"
     "\n"
     "To restore full access and prevent automatic suspension within 24 hours, please confirm "
     "your workspace email, password and one-time verification code using the link below:\n"
     "\n"
     "https://nubecomun-verify.example.invalid/restore-access\n"
     "\n"
     "Thank you for your prompt cooperation.\n"
     "NubeComun Account Protection"),
    # 42 · boletines · es
    ("Cuaderno de Piedra y Aire #42: la cal viva y las medianeras que respiran",
     "redaccion@piedrayaire.example.invalid",
     "Cuaderno de Piedra y Aire — Entrega 42\n"
     "Marzo de 2027\n"
     "\n"
     "Buenos días:\n"
     "\n"
     "Esta semana volvemos sobre una pregunta que nos plantean cada mes lectores que coordinan "
     "rehabilitaciones en fincas de los años sesenta y setenta: qué ocurre cuando se sella una "
     "fachada por el exterior sin atender a la humedad que sube desde los cimientos o que se "
     "condensa en los cuartos húmedos.\n"
     "\n"
     "Durante décadas la solución rápida fue aplicar revestimientos plásticos muy impermeables. "
     "Al principio la pared luce impecable y uniforme, pero en dos o tres inviernos aparecen "
     "ampollas en las plantas bajas y manchas oscuras detrás de los armarios empotrados. La "
     "física del edificio es tozuda: un muro tradicional de ladrillo perforado necesita capacidad "
     "para liberar el vapor de agua hacia fuera en los meses fríos y absorber parte del calor "
     "solar sin agrietarse en agosto.\n"
     "\n"
     "En el ensayo principal de este número comparamos tres casos documentados en Zaragoza, "
     "Vitoria y Girona donde las comunidades sustituyeron el mortero acrílico proyectado por "
     "sistemas de lana mineral o corcho expandido terminados con revoco mineral de cal aérea. Los "
     "resultados tras cuatro inviernos completos muestran no solo una reducción estable de la "
     "demanda de calefacción, sino también una caída sensible en las quejas por aire viciado y un "
     "mantenimiento mucho más sencillo: cuando se desprende un pequeño golpe en la planta baja, "
     "un albañil puede parchearlo con la misma pasta mineral sin que se note un corte brillante.\n"
     "\n"
     "Además, rescatamos un breve recorrido por la ventilación cruzada en los patios interiores "
     "del ensanche, recordando cómo las contraventanas de librillo y las galerías acristaladas "
     "funcionaban como reguladores climáticos baratos mucho antes de que existieran las máquinas "
     "de aire acondicionado.\n"
     "\n"
     "Puedes leer la edición completa sin registro en https://piedrayaire.example.invalid/n42\n"
     "\n"
     "Hasta el próximo domingo,\n"
     "El equipo editorial de Piedra y Aire"),
    # 43 · plazo_sin_urgente · es
    ("Requerimiento de anexo firmado en expediente EXP-2027-412",
     "subvenciones.vivienda@agenciahabitat.example.invalid",
     "Buenas tardes:\n"
     "\n"
     "En el marco de la revisión técnica previa del expediente de rehabilitación energética "
     "EXP-2027-412, correspondiente a la cooperativa de vivienda Los Tilos, nuestro equipo de "
     "tramitación ha comprobado la documentación presentada hasta la fecha en la carpeta "
     "electrónica de la convocatoria.\n"
     "\n"
     "Las facturas de ejecución de la cubierta, los albaranes de gestión de residuos y el "
     "certificado final de obra del primer lote figuran correctamente indexados y coinciden con "
     "el presupuesto de referencia aprobado en septiembre de 2026. No se han detectado "
     "discrepancias en el desglose de base imponible ni en los justificantes bancarios de pago "
     "emitidos desde la cuenta declarada de la entidad.\n"
     "\n"
     "Sin embargo, al revisar los anexos obligatorios de cierre administrativo se ha observado "
     "una incidencia documental menor: el anexo IV, relativo a la declaración responsable de "
     "ausencia de doble financiación y al compromiso de mantenimiento del uso residencial durante "
     "cinco años, se encuentra cargado en formato borrador sin la firma electrónica de la "
     "secretaría técnica ni el sello de fecha correspondiente.\n"
     "\n"
     "Para completar el expediente sin necesidad de abrir un segundo requerimiento, deberán "
     "seguir estos pasos antes del cierre del plazo:\n"
     "1. Descargar la plantilla vigente del anexo IV desde el apartado de formularios de su "
     "expediente en https://agenciahabitat.example.invalid/sede.\n"
     "2. Comprobar que el número de expediente EXP-2027-412 y el importe total solicitado figuran "
     "en la cabecera sin tachaduras ni modificaciones.\n"
     "3. Incorporar la firma electrónica cualificada de la persona que ejerza la secretaría "
     "técnica y subir el archivo resultante en formato PDF.\n"
     "\n"
     "Disponen de plazo hasta el miércoles 24 de marzo de 2027 a las 23:59 para efectuar la "
     "subsanación. Transcurrida esa fecha sin haber recibido el documento firmado, la normativa "
     "reguladora de la convocatoria establece el desistimiento de la partida asociada a este "
     "trámite y su exclusión del segundo abono previsto.\n"
     "\n"
     "Si ya hubieran remitido el archivo en las últimas horas, pueden ignorar este aviso.\n"
     "\n"
     "Un saludo,\n"
     "Servicio de Gestión de Ayudas\n"
     "Agencia de Hábitat y Rehabilitación"),
    # 44 · urgencia_fabricada · es
    ("Necesito esto YA: encuesta del mantel",
     "irene@lostilos.example.invalid",
     "Alex, ¡última llamada! En una hora cierro lo del mantel del local. A cuadros o liso, dime "
     "lo primero que te salga. La mitad de los votos son de los que estábamos anoche recogiendo "
     "y, para serte sincera, al final vamos a lavar el que ya hay. Irene"),
    # 45 · citas_y_reenvios · es
    ("Re: Punto de luz en la escalera B",
     "irene.valles@lostilos.example.invalid",
     "Hola, Antonia:\n"
     "\n"
     "Vale, pues quedamos así: si el electricista puede pasar el jueves por la mañana, mejor, "
     "porque el viernes hay reparto del boletín en los buzones y el portal está imposible. Yo le "
     "abro a las 9:00.\n"
     "\n"
     "Alex, lo del punto de luz de la escalera B queda encargado; tú no tienes que hacer nada, "
     "solo era para que lo sepas por si algún vecino pregunta.\n"
     "\n"
     "Irene\n"
     "\n"
     "El lun, 8 mar 2027 a las 12:02, Antonia Ferrán <antonia.ferran@lostilos.example.invalid> "
     "escribió:\n"
     "> Buenos días, Irene:\n"
     ">\n"
     "> El electricista me dice que puede pasar esta semana a mirar el punto\n"
     "> de luz de la escalera B, que sigue parpadeando. Me ha dado dos\n"
     "> opciones: jueves por la mañana o viernes a primera hora.\n"
     ">\n"
     "> Te dejo elegir a ti, que eres la que tiene la llave del cuadro.\n"
     ">\n"
     "> (Alex en copia, que es quien anotó la avería en el libro.)\n"
     ">\n"
     "> Antonia\n"),
    # 46 · citas_y_reenvios · en
    ("Fwd: Speaker bio request for Lyon afternoon session",
     "aoife.brennan@coopnet-eu.example.invalid",
     "Hi Alex,\n"
     "\n"
     "Passing this along from the communications coordinator in Lyon so nothing slips through the "
     "cracks while we finalise the travel list. Could you send them a short 80-word bio and a "
     "clear headshot directly before Monday 22 March so they can lay out the printed booklet in "
     "time for the delegates' arrival?\n"
     "\n"
     "If you want me to glance over the wording first, feel free to send me a rough draft, though "
     "sending straight to Claire is totally fine.\n"
     "\n"
     "Thanks!\n"
     "Aoife\n"
     "\n"
     "---------- Forwarded message ---------\n"
     "From: booklet@coopnet-eu.example.invalid\n"
     "Date: Mon, 8 Mar 2027 at 15:10\n"
     "Subject: Speaker bio request for Lyon afternoon session\n"
     "To: aoife.brennan@coopnet-eu.example.invalid\n"
     "\n"
     "Dear Aoife,\n"
     "\n"
     "We are finalising the short biographies and session descriptions for the May gathering "
     "handbook in Lyon. For every housing cooperative presenting a practical case study during "
     "the afternoon peer-exchange tables, please send us the speaker's full name, role inside the "
     "cooperative, cooperative name, country and a brief bio of no more than 80 words.\n"
     "\n"
     "We also need a horizontal or square portrait photo suitable for print (minimum quality, "
     "plain background preferred). All materials should arrive by Monday 22 March 2027 so our "
     "designer can complete proofreading before Easter.\n"
     "\n"
     "Kind regards,\n"
     "Claire Duval\n"
     "Communications Coordinator"),
    # 47 · peticion_enterrada · es
    ("Informe mensual de obra febrero-marzo y cierre del lote de cubierta",
     "ncabal@estudionuria.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Te paso el informe consolidado de seguimiento de obra correspondiente al cierre de febrero "
     "y la primera semana de marzo de 2027, para que lo puedas archivar junto con el resto de "
     "documentación de la rehabilitación energética de Los Tilos y tenerlo a mano antes de la "
     "junta preparatoria.\n"
     "\n"
     "1. Estado general de la cubierta\n"
     "La ejecución del lote de cubierta inclinada y plana quedó terminada el 24 de febrero, tal "
     "como estaba previsto en el cronograma revisado de diciembre. Se ha completado la retirada "
     "de la tela asfáltica antigua, el saneado de pendientes con mortero aligerado, la colocación "
     "del aislamiento térmico de lana mineral de 14 cm en dos capas contrapeadas y el sellado de "
     "los encuentros con los sumideros y las cuatro chimeneas de ventilación. La prueba de "
     "estanqueidad por inundación en la terraza técnica se realizó durante 48 horas entre el 25 y "
     "el 27 de febrero sin detectarse filtraciones ni humedades por capilaridad en las viviendas "
     "de la cuarta planta. La cuadrilla retiró las protecciones colectivas de perímetro el 1 de "
     "marzo y dejó limpia la zona de acopio del patio interior.\n"
     "\n"
     "2. Certificaciones parciales y desvíos de medición\n"
     "En la revisión de mediciones con la contrata principal se han detectado dos pequeñas "
     "variaciones respecto al presupuesto de adjudicación. La primera corresponde a la "
     "sustitución de 18 metros lineales adicionales de albardilla metálica en el peto oeste, cuyo "
     "estado presentaba oxidación avanzada no visible antes de levantar el remate anterior. La "
     "segunda afecta al trasdosado interior del cuarto de contadores de cubierta, donde se tuvo "
     "que reforzar una vigueta secundaria antes de anclar la trampilla nueva. Ambas partidas "
     "suman una diferencia muy contenida que entra dentro de la reserva de imprevistos aprobada "
     "en septiembre. Tomás ya dispone del borrador del comparativo económico para incorporarlo a "
     "la contabilidad mensual.\n"
     "\n"
     "3. Gestión de residuos y documentación de control de calidad\n"
     "El transportista autorizado nos entregó el martes 2 de marzo los albaranes finales de "
     "valorización de residuos inertes y el certificado de tratamiento correcto de los restos de "
     "impermeabilización. Faltan únicamente dos ensayos de tracción de los anclajes de la línea "
     "de vida, que el laboratorio independiente nos enviará en formato digital a lo largo de la "
     "semana que viene. En cuanto los reciba los subiré a la carpeta compartida junto con las "
     "fichas técnicas de los materiales instalados y el reportaje fotográfico ordenado por "
     "plantas.\n"
     "\n"
     "4. Incidencias en viviendas y comunicación vecinal\n"
     "Durante las últimas dos semanas solo se registraron tres avisos vecinales vinculados a la "
     "obra de cubierta: dos por polvo acumulado en los tendederos del patio tras el corte de "
     "chapa metálica y uno por ruido temprano el jueves 18 de febrero antes de las ocho y media "
     "de la mañana. Se habló con el encargado para reajustar el horario de arranque de la "
     "maquinaria ruidosa y se envió una nota disculpándonos a los portales afectados. A fecha de "
     "hoy no quedan reclamaciones abiertas por daños en techos ni desperfectos en carpinterías "
     "interiores.\n"
     "\n"
     "5. Preparación de la fase siguiente: fachada norte\n"
     "Como sabes, la siguiente etapa es la rehabilitación térmica de la fachada norte mediante "
     "sistema de aislamiento por el exterior con revoco mineral transpirable. La semana pasada "
     "revisamos el replanteo de los soportes de andamiaje en la acera trasera y comprobamos que "
     "el árbol junto al portal 2 obliga a dejar un paso retranqueado de metro veinte. Hemos "
     "actualizado el plano de implantación de medios auxiliares para que no obstaculice la salida "
     "de emergencia ni el cuarto de basuras. El fabricante de los paneles aislantes confirmó un "
     "plazo de suministro de tres semanas desde la firma del pedido, de modo que si cerramos el "
     "trámite administrativo a tiempo podremos montar el andamio la tercera semana de abril sin "
     "interferir con la vida cotidiana de la finca durante las vacaciones de primavera.\n"
     "\n"
     "6. Coordinación de pagos y subvención\n"
     "Para la justificación de la ayuda energética que se presenta a final de mes conviene llevar "
     "ordenadas todas las facturas pagadas, los justificantes de transferencia bancaria y las "
     "fotografías del estado previo y posterior de la cubierta. Estoy revisando que cada factura "
     "cite correctamente el número de expediente y la descripción exacta de la partida ejecutada, "
     "porque cualquier incoherencia nominal suele provocar requerimientos innecesarios que "
     "retrasan el cobro del segundo tramo.\n"
     "\n"
     "Antes de que envíe el pedido definitivo de andamiaje y paneles para la fachada norte, "
     "necesito que me confirmes antes del viernes 12 de marzo a mediodía si la cooperativa "
     "aprueba el aumento de 1.180 euros en la partida de medios auxiliares para el retranqueo "
     "junto al árbol del portal 2.\n"
     "\n"
     "Un abrazo,\n"
     "Nuria"),
    # 48 · en_copia · es
    ("Contrato de limpieza — propuesta de la empresa",
     "irene.valles@lostilos.example.invalid",
     "Hola, Rosario (con copia a Alex, que lleva los contratos):\n"
     "\n"
     "Gracias por la propuesta de renovación del servicio de limpieza del portal y las escaleras. "
     "En principio nos parece razonable mantener las dos pasadas semanales, y la subida del 2% "
     "que planteas la trasladaremos a la asamblea, que es quien aprueba el presupuesto.\n"
     "\n"
     "Una cosa antes de cerrar: en la propuesta el precio figura como fijo durante un año, y en "
     "el contrato anterior la revisión venía indexada. Antes de contestaros definitivamente, "
     "quiero asegurarme de qué teníamos firmado. El contrato debería estar en la carpeta de "
     "servicios, con las adendas; si no aparece la cláusula, habrá que pedir a la gestoría la "
     "copia que se envió en su día.\n"
     "\n"
     "Alex, tú que llevas la carpeta de contratos: ¿puedes mirar la cláusula de revisión del "
     "contrato de limpieza y decirnos si la revisión es anual y automática o si hay que pactarla? "
     "Con eso le contesto a Rosario esta misma semana.\n"
     "\n"
     "Irene"),
    # 49 · conocido_dudoso · fr
    ("Ta subvention : bonne nouvelle ?",
     "hugo.lemaire@lesmuriers.example.invalid",
     "Salut Alex,\n"
     "\n"
     "J'ai croisé hier une collègue qui travaille avec des coopératives espagnoles, et d'après "
     "elle, pour ce type de subvention à la rénovation énergétique, on peut en fait justifier "
     "jusqu'à fin juin sans pénalité, la date de mars ne serait qu'indicative. Du coup tu vas "
     "peut-être pouvoir souffler un peu !\n"
     "\n"
     "Je n'ai pas vérifié, mais elle avait l'air sûre d'elle.\n"
     "\n"
     "Bon courage pour la fin de chantier,\n"
     "Hugo"),
    # 50 · plazo_sin_urgente · fr
    ("Réservation arrivée à la médiathèque — retrait possible jusqu'à jeudi",
     "mediatheque@saintecolombe.example.invalid",
     "Bonjour,\n"
     "\n"
     "L'ouvrage que vous aviez réservé (« Les faubourgs de soie : histoire des pentes de la "
     "Croix-Rousse ») est arrivé à la médiathèque de Sainte-Colombe et vous attend au bureau "
     "d'accueil.\n"
     "\n"
     "Les réservations sont conservées quatre jours ouvrés : vous pouvez retirer ce document "
     "jusqu'au jeudi 11 mars inclus, aux horaires habituels d'ouverture. Passé ce délai, "
     "l'ouvrage sera proposé au lecteur suivant sur la liste, puis remis en rayon.\n"
     "\n"
     "La réservation reste gratuite et sans engagement : si vous ne pouvez pas passer, il suffit "
     "de ne rien faire.\n"
     "\n"
     "Cordialement,\n"
     "L'équipe de la médiathèque de Sainte-Colombe\n"),
    # 51 · pies_y_html · es
    ("Resumen del escaparate de marzo",
     "boletin@papelyjunco.example.invalid",
     "Ver en el navegador [https://papelyjunco.example.invalid/marzo]\n"
     "Materiales | Muestras | Recogida\n"
     "\n"
     "[imagen] Cubiertas suaves\n"
     "Abril se acerca&nbsp; y hemos vuelto a poner las cubiertas flexibles en el escaparate. Las "
     "que salen en la foto son de la misma colección de invierno, ordenadas por grosor en vez de "
     "por color.\n"
     "\n"
     "</td> Recibes este boletín porque elegiste ver las novedades del escaparate.\n"
     "Dejar de recibirlo [https://papelyjunco.example.invalid/baja]"),
    # 52 · plazo_sin_urgente · fr
    ("Fenêtre de correction du relevé",
     "regie@courtilmiette.example.invalid",
     "Le relevé restera modifiable jusqu'au lundi 15 mars, à 18 h. Passé ce délai, la valeur "
     "inscrite servira de base au calcul de la quote-part et la prochaine correction ne pourra "
     "apparaître qu'au trimestre suivant. Hugo déposera la mesure corrigée pour le compte du "
     "groupe. Je vous laisse le relevé pour que vous puissiez voir à quelle ligne correspond "
     "l'écart dont nous avons parlé.\n"
     "\n"
     "La ligne « local commun » comprend le compteur du fond, celui qui se trouve derrière les "
     "étagères. Elle ne comprend pas la prise de la buanderie, qui a son propre relevé. Dans la "
     "feuille de février, les deux apparaissaient l'une sous l'autre, sans l'intervalle qu'on met "
     "d'habitude entre les pièces. C'est pour cette raison que le total reporté dans les notes de "
     "la réunion ne correspond pas à celui du dossier.\n"
     "\n"
     "Une fois la correction déposée, le tableau en lecture seule n'affichera pas forcément la "
     "nouvelle valeur le jour même. L'heure de dépôt figure à part dans l'accusé. C'est ce "
     "document que Hugo conservera pour le rapprochement du trimestre."),
    # 53 · citas_y_reenvios · es
    ("Fwd: Visita técnica 22 de marzo — acreditaciones",
     "nuria.cabal@arquiboreal.example.invalid",
     "Alex: te reenvío el correo de la dirección facultativa con las acreditaciones para la "
     "visita del día 22. Necesito que confirmes cuántas personas vamos a ser por parte de la "
     "cooperativa (entiendo que tú, Irene y yo como mucho) para que la empresa prepare los cascos "
     "y los chalecos. Confírmamelo antes del jueves, por favor.\n"
     "\n"
     "Nuria\n"
     "\n"
     "---------- Mensaje reenviado ---------\n"
     "De: Marta Quintela <despacho@arquiboreal.example.invalid>\n"
     "Fecha: lun, 8 mar 2027 a las 13:05\n"
     "Asunto: Visita técnica 22 de marzo — acreditaciones\n"
     "Para: nuria.cabal@arquiboreal.example.invalid\n"
     "\n"
     "Hola, Nuria:\n"
     "\n"
     "Para la visita técnica del lunes 22 de marzo a la fachada norte de Los Tilos, la empresa "
     "pide que le facilitemos con antelación la lista de asistentes que subirán al andamio, para "
     "preparar acreditaciones y equipos de protección.\n"
     "\n"
     "Máximo diez personas por turno; los técnicos de la empresa no cuentan para ese límite.\n"
     "\n"
     "Un saludo,\n"
     "Marta Quintela\n"
     "Dirección facultativa — ArquiBoreal\n"),
    # 54 · en_copia · es
    ("Re: lo del tendedero, que parece que no se entiende",
     "encarna.buades@lostilos.example.invalid",
     "Maripepa, que veo que no nos entendemos (con copia a Alex, a ver si medias):\n"
     "\n"
     "Que yo no he dicho que tu ropa gotee, he dicho que el tendedero comunitario tiene un turno "
     "por escalera y que los martes por la mañana corresponde a la escalera B, y tú tiendes todos "
     "los días, mujer.\n"
     "\n"
     "Mira que lo hablamos en la junta de septiembre y quedó clarísimo. Si quieres lo volvemos a "
     "hablar en la asamblea del día 18, que para eso está el punto de ruegos.\n"
     "\n"
     "Encarna\n"),
    # 55 · conocido_dudoso · es
    ("Comisiones de la Caja con la app nueva",
     "tomas.ferrer@lostilos.example.invalid",
     "Alex:\n"
     "\n"
     "Me lo ha contado un conocido que trabaja en otra oficina: con la aplicación nueva, Caja "
     "Albor va a cobrar 0,60 euros por cada recibo domiciliado a partir de abril. Con 48 cuotas "
     "al mes son casi 30 euros más de gastos, y encima justo cuando subimos la cuota.\n"
     "\n"
     "Creo que habría que avisar ya a todos los socios en el grupo y plantearlo en la asamblea "
     "del 18. ¿Lo redactas tú o lo hago yo?\n"
     "\n"
     "Tomás"),
    # 56 · urgencia_fabricada · es
    ("Quedan 2 horas para no perder la reserva",
     "equipo@papelyjunco.example.invalid",
     "Alex:\n"
     "\n"
     "A las 14:00 se borra la cesta que preparaste. El correo que te llegó ayer decía que perdías "
     "la reserva, pero es la cesta de invitado lo que caduca. No habíamos apartado cajas para Los "
     "Tilos: quedan suficientes y nosotros podemos reproducir la selección desde el presupuesto "
     "PN-17. Si entras después de esa hora verás vacía la pestaña del pedido, no que la "
     "referencia esté agotada. El precio tampoco cambia por eso.\n"
     "\n"
     "Lo que sí hay que aclarar es la cartulina. El presupuesto dice «natural, caja de 100» "
     "porque ese nombre era suficiente cuando solo trabajábamos un grosor. La caja que hemos "
     "presupuestado ahora es de 180 gramos. La ficha antigua, la que sale si entras desde el "
     "catálogo de invierno, todavía indica 220. La ficha del almacén sí está corregida y el "
     "muestrario de la mesa tiene las dos, aunque por delante parecen la misma. Detrás verás que "
     "la gruesa lleva un punto violeta y la otra no.\n"
     "\n"
     "Si lo queréis para las fichas de gastos que irán en fundas, la de 180 es la que habíamos "
     "entendido. Para los cartelitos que se sostienen doblados, yo compararía con la de 220: el "
     "papel cede por el pliegue antes de que se note una diferencia al coger una hoja suelta. El "
     "sobre queda igual porque lo contamos aparte. En el presupuesto anterior iba todo junto y "
     "por eso la comparación de totales despista un poco.\n"
     "\n"
     "No te envío dos presupuestos nuevos porque el material grueso no cambia ninguna otra "
     "partida y acabarías con tres versiones casi iguales. En la de esta mañana he añadido el "
     "gramaje en texto y he mantenido la referencia. La raya junto al folleto no es un material "
     "retirado: indica que la maqueta que vimos se imprime a una cara. Ya podéis comparar esa "
     "hoja con la de la imprenta. La selección de la cesta es solo un atajo para quien ya vaya a "
     "tramitar el pedido.\n"
     "\n"
     "Vera\n"
     "Mostrador de papel"),
    # 57 · peticion_enterrada · es
    ("Acta de la comisión de obra del 4 de marzo",
     "irene.valles@lostilos.example.invalid",
     "Acta de la comisión de obra de la cooperativa Los Tilos, celebrada el jueves 4 de marzo de "
     "2027, de 19:05 a 20:55, en el local social.\n"
     "\n"
     "Asistentes: Irene Vallés (presidenta), Tomás Ferrer (tesorero), Nuria Cabal (arquitecta de "
     "la obra), Ramón Ivars (vocal), Carmen Delgado (vocal) y Alex Rivas (secretaría técnica). "
     "Ausentes con aviso: la vecina del 7ºC y el vocal de administración.\n"
     "\n"
     "Punto 1. Lectura y aprobación, si procede, del acta anterior. Se aprueba el acta de la "
     "reunión del 4 de febrero por unanimidad, con una única corrección: en el punto 4.2, donde "
     "decía «goteras en el trastero 12», debe decir «trastero 21». Queda así aprobada el acta.\n"
     "\n"
     "Punto 2. Estado de cuentas. Tomás presenta la situación a día 28 de febrero: saldo en la "
     "cuenta de obra de 62.340 euros tras el cobro de las cuotas de febrero, sin recibos "
     "devueltos este mes. Recuerda que la certificación de obra de marzo rondará los 18.000 euros "
     "y que queda pendiente la factura del andamiaje del segundo mes, unos 3.900 euros. Nadie "
     "hace observaciones. Se aprueba el estado de cuentas.\n"
     "\n"
     "Punto 3. Estado de la fachada norte. Nuria informa de lo encontrado tras el montaje del "
     "andamiaje, terminado el 22 de febrero. Hay desprendimiento de mortero en los petos de los "
     "bajos, fisuración en las jambas de tres huecos del segundo piso y una zona de enfoscado "
     "sanado de mala manera en una obra anterior que habrá que picar y rehacer. Además, el "
     "informe ambiental encargado en enero ha confirmado un nido de vencejos en la cornisa del "
     "cuarto piso, especie protegida, lo que obliga a pausar los trabajos en esa franja hasta "
     "junio. Se acuerda reprogramar esa franja al final de la obra y avisar a los vecinos del "
     "cuarto de que su fachada quedará para el último tramo. Nuria insiste en que el resto del "
     "calendario no se ve afectado si los pedidos de material se cierran en las fechas previstas.\n"
     "\n"
     "Punto 4. Carpinterías. El pedido se dividió en dos lotes. El lote A (viviendas de los pisos "
     "primero a cuarto) se cerró el 28 de febrero y está en fabricación. El lote B (bajos y "
     "áticos) sigue pendiente de la confirmación de las medidas definitivas de los huecos. La "
     "carpintería ha avisado de que, si el lote B se cierra después del día 15 de marzo, aplicará "
     "un recargo del 6 por ciento por actualización de tarifas y no garantiza hueco de montaje "
     "antes de julio. Este punto se retoma al final del acta.\n"
     "\n"
     "Punto 5. Cubierta (cierre). Se deja constancia de que la recepción definitiva de la obra de "
     "la cubierta se firmó el 26 de febrero, con retención de garantía del 5 por ciento durante "
     "doce meses, y que la bajante del patio interior quedó subsanada a costa de la empresa, como "
     "se acordó. Se archiva el expediente de la cubierta.\n"
     "\n"
     "Punto 6. Persianas. Se aprueba sustituir las persianas de los dormitorios orientados al "
     "norte por un modelo con lamas aislantes, dentro de la partida ya presupuestada. El color "
     "queda pendiente de la muestra física que traerá el suministrador la semana próxima; se "
     "enseñará en el tablón la semana del 15.\n"
     "\n"
     "Punto 7. Ascensor. El técnico de mantenimiento propone actualizar el cuadro de maniobra por "
     "4.150 euros. Se debate y se acuerda posponer la decisión hasta después de la fachada, salvo "
     "avería grave. Se pide al técnico un informe escrito del estado del cuadro actual.\n"
     "\n"
     "Punto 8. Buzones y portal. Se aprueba cambiar los buzones por unos nuevos de hoja lacada en "
     "gris, con rotulación por interior. Se rechaza la instalación de un videoportero nuevo por "
     "coste y por mantenimiento, y se decide reparar el portero actual sustituyendo solo el "
     "módulo de audio.\n"
     "\n"
     "Punto 9. Jardín y terrazas. Se aprueba instalar riego por goteo en las jardineras del "
     "portal antes de la primavera, con programador sencillo. Ramón y Carmen se ofrecen para "
     "guardar una copia de la llave del cuadro de riego.\n"
     "\n"
     "Punto 10. Seguro de la obra. La correduría confirma por escrito que la póliza vigente cubre "
     "daños a terceros durante los trabajos de la fachada norte, pero se le pide un suplemento "
     "explícito para trabajos en altura con vuelo sobre la acera, que se espera antes de que "
     "empiece el picado. Tomás se encarga del seguimiento.\n"
     "\n"
     "Punto 11. Justificación de la subvención. Se recuerda que la entrega sigue prevista para el "
     "31 de marzo y que todos los justificantes deben centralizarse en la secretaría técnica con "
     "el formato acordado. Tomás confirmará la semana próxima que no falta ninguna factura.\n"
     "\n"
     "Punto 12. Ruegos y preguntas. Una vecina pregunta por el ruido en horario de descanso; se "
     "acuerda colocar en el tablón un recordatorio del horario de obra (de 8:30 a 13:30 y de "
     "15:30 a 18:00) y un teléfono de contacto de la empresa en el tablón — perdón, un correo de "
     "contacto de la empresa, que se facilitará también por circular. Otra vecina pide que se "
     "protejan mejor los tendederos del polvo durante el picado; Nuria se compromete a exigirlo "
     "en la orden de trabajo.\n"
     "\n"
     "Sin más asuntos, se levanta la sesión a las 20:55.\n"
     "\n"
     "Acuerdos para terceros: Tomás pedirá a la correduría el suplemento del punto 10 y "
     "confirmará la facturación completa del punto 11. Nuria enviará la orden de trabajo con la "
     "protección de tendederos y traerá la muestra de color de las persianas. Carmen actualizará "
     "el tablón con el horario de obra antes del lunes.\n"
     "\n"
     "Alex, una última cosa, y es la única que no puede esperar: ¿puedes preparar y enviar a "
     "Nuria, antes del viernes 12 de marzo, el listado definitivo de huecos de la fachada norte "
     "de los bajos con las medidas revisadas, para que cierre el lote B de carpintería sin el "
     "recargo del 6 por ciento?\n"
     "\n"
     "Irene.\n"
     "\n"),
    # 58 · seguridad_e_imitaciones · fr
    ("Votre mot de passe a été modifié",
     "compte@inscriptions-toitcommun.example.invalid",
     "Bonjour Alex,\n"
     "\n"
     "Le mot de passe de votre compte sur la plateforme d'inscription de la rencontre Toit Commun "
     "2027 a été modifié le mardi 9 mars 2027 à 07:58.\n"
     "\n"
     "Si vous êtes à l'origine de ce changement, vous n'avez rien à faire.\n"
     "\n"
     "Si ce n'est pas vous, réinitialisez immédiatement votre mot de passe sur "
     "https://inscriptions-toitcommun.example.invalid/reinitialiser et prévenez le secrétariat du "
     "réseau.\n"
     "\n"
     "L'équipe Toit Commun"),
    # 59 · urgencia_fabricada · es
    ("ÚLTIMA OPORTUNIDAD: 70% de descuento en el curso de rehabilitación energética (solo hoy)",
     "ofertas@formacionprisma.example.invalid",
     "¡ÚLTIMAS HORAS, ALEX!\n"
     "\n"
     "Hoy, y solo hoy, nuestro curso online «Experto en rehabilitación energética» baja de 490 a "
     "147 euros. A medianoche sube otra vez y no habrá prórroga.\n"
     "\n"
     "Reserva: https://formacionprisma.example.invalid/oferta\n"
     "\n"
     "Formación Prisma — bajas: baja@formacionprisma.example.invalid"),
    # 60 · conocido_dudoso · es
    ("Lo del certificado acústico para la subvención",
     "irene.valles@lostilos.example.invalid",
     "Alex:\n"
     "\n"
     "Te pongo al tanto de una cosa que me han contado hoy, aunque no sé muy bien qué hacer con "
     "ella. La prima del cuñado de Encarna, que trabaja en una gestoría de la capital y se "
     "dedica, según ella, sobre todo a subvenciones de rehabilitación, me ha dicho que desde "
     "enero la Agencia exige un certificado acústico de fachadas que antes no pedían, y que se lo "
     "están requiriendo a las comunidades a última hora, cuando ya han entregado la "
     "justificación.\n"
     "\n"
     "Según su relato, a una comunidad de su barrio, unas sesenta viviendas, se lo requirieron "
     "dos semanas antes de que cerrara el plazo, y tuvieron que pagarlo aparte, unos mil euros, "
     "más las prisas, porque el técnico no podía ir hasta la semana siguiente. Dice también que "
     "ese certificado solo lo pueden firmar aparejadores con una acreditación específica, y que "
     "en la provincia hay dos o tres nada más, con lista de espera.\n"
     "\n"
     "Todo esto me lo ha contado de memoria, sin enseñarme ningún papel, y me consta que en las "
     "bases de nuestra convocatoria, que revisamos con la gestoría en otoño, no aparece ni la "
     "palabra acústico. Además, Elisa nunca nos ha dicho nada, y cuando le preguntamos en febrero "
     "por los requisitos de la justificación parcial nos dio una lista cerrada que no lo incluía. "
     "Por eso sospecho que puede ser una exigencia de otra convocatoria, de otro año o incluso de "
     "otra comunidad autónoma, contada como si fuera general.\n"
     "\n"
     "Ahora bien: si por casualidad fuera verdad, habría que encargarlo ya, antes de cerrar la "
     "fachada norte, porque una vez desmontado el andamio medir desde fuera será más caro o "
     "directamente imposible.\n"
     "\n"
     "Míralo cuando puedas con las bases y, si no sale nada, pregúntaselo a la gestoría sin "
     "dramatizar, que no quiero montar un susto en la junta del jueves con algo que igual no va "
     "con nosotros. Ya me contarás.\n"
     "\n"
     "Irene"),
    # 61 · ya_sabido · es
    ("Recordatorio: asamblea ordinaria del 18 de marzo",
     "irene.valles@lostilos.example.invalid",
     "Estimados socios:\n"
     "\n"
     "Recordatorio de lo ya comunicado en febrero: asamblea ordinaria el jueves 18 de marzo a las "
     "19:00 en el local social (segunda convocatoria, 19:30). Orden del día: cuentas, estado de "
     "la obra, presupuesto 2027 y ruegos.\n"
     "\n"
     "La junta directiva"),
    # 62 · conocido_dudoso · es
    ("Las cooperativas no pagan IBI, te lo digo yo",
     "ramon.ivars2000@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Mira lo que he encontrado navegando por un foro de comunidades de propietarios: dice que "
     "las cooperativas de vivienda están exentas del IBI, «todos los años y en toda España», "
     "palabra de un tal ExpertoFiscal64 que parece que sabe mucho del tema porque escribe con "
     "muchas mayúsculas.\n"
     "\n"
     "Te lo digo porque si es verdad, lo del recibo del IBI que pagamos todos los años es un "
     "dineral que nos están cobrando de más, y Tomás debería reclamarlo ya, con intereses.\n"
     "\n"
     "Que conste que yo solo he venido a informar.\n"
     "\n"
     "Ramón (5ºB)\n"),
    # 63 · boletines · es
    ("La Mosca Seca — Boletín de marzo",
     "socios@lamoscaseca.example.invalid",
     "LA MOSCA SECA\n"
     "Boletín de la asociación de pesca a mosca del valle\n"
     "\n"
     "Querido socio:\n"
     "\n"
     "Se acerca la apertura de la temporada de trucha y, como cada año, os traemos el resumen de "
     "lo que nos espera en los tramos libres y en los cotos de captura y suelta del valle.\n"
     "\n"
     "Estado de los ríos. Las lluvias de febrero han dejado caudales generosos. En los tramos "
     "altos el agua baja todavía fría y algo tomada, así que las primeras semanas conviene "
     "apostar por ninfas lastradas y por moscas secas solo en las horas centrales del día, cuando "
     "empiezan las eclosiones de efemerópteros.\n"
     "\n"
     "Concurso de montaje. El concurso anual de montaje de moscas será el último sábado de abril "
     "en el local de la asociación. Este año la categoría libre se dedica a imitaciones de "
     "tricópteros. Las bases están en el tablón.\n"
     "\n"
     "Limpieza del río. Necesitamos voluntarios para la jornada de limpieza de márgenes del "
     "segundo domingo de abril. Traed guantes y botas.\n"
     "\n"
     "Cuota. Recordad que la cuota anual se mantiene igual que el año pasado.\n"
     "\n"
     "¡Buena pesca!\n"
     "\n"
     "La junta directiva\n"
     "\n"
     "Darte de baja: https://lamoscaseca.example.invalid/baja"),
    # 64 · conocido_dudoso · es
    ("Sobre las facturas de gas de la finca de enfrente",
     "jordi.vocal@lostilos.example.invalid",
     "Hola a todos,\n"
     "\n"
     "Me ha llegado por el grupo de vecinos de la manzana que en el bloque de la calle nueva "
     "pagan la mitad que nosotros de calefacción simplemente porque compraron unas válvulas "
     "mágicas por internet que ahorran el 50% del consumo sin obras ni nada. Aquí siempre nos "
     "complicamos la vida con arquitectos y subvenciones cuando la solución está tirada de "
     "precio.\n"
     "\n"
     "Solo quería dejarlo dicho para que conste mi opinión.\n"
     "\n"
     "Jordi"),
    # 65 · en_copia · es
    ("Re: Descarga de materiales y corte del patio trasero",
     "logistica@construccionesarce.example.invalid",
     "Para: ncabal@estudionuria.example.invalid\n"
     "CC: alex@lostilos.example.invalid\n"
     "\n"
     "Hola Nuria,\n"
     "\n"
     "Confirmamos que el camión con los paneles de la fachada norte descargará el lunes 19 de "
     "abril entre las 8:00 y las 12:00. Durante esas cuatro horas no se podrá aparcar ni sacar "
     "bicicletas por la puerta del patio trasero.\n"
     "\n"
     "Queda resuelto el tema de la rampa que nos pediste. Seguimos en contacto para la firma del "
     "acta de inicio.\n"
     "\n"
     "Saludos,\n"
     "Javier Soto"),
    # 66 · boletines · en
    ("Nordstays for Business — your invoice terms are changing on 1 April",
     "billing@nordstays.example.invalid",
     "NORDSTAYS FOR BUSINESS — March update\n"
     "\n"
     "Hello,\n"
     "\n"
     "This is a service update for all Nordstays for Business accounts, including yours.\n"
     "\n"
     "From 1 April 2027, invoices for business bookings will be issued with 14-day payment terms "
     "instead of the current 30-day terms. Existing bookings confirmed before 1 April keep the "
     "30-day terms. Your invoicing address and purchase order references remain unchanged, and no "
     "action is required to keep your account active.\n"
     "\n"
     "If your organisation needs to keep 30-day terms for contractual reasons, please ask your "
     "account administrator to reply to this message before 26 March and we will register an "
     "exception for your account. Exceptions are reviewed manually and confirmed within five "
     "working days.\n"
     "\n"
     "If you are not the person responsible for travel administration, please forward this "
     "message to them.\n"
     "\n"
     "—\n"
     "Also in this update: our spring guide to flexible fares, a story about a law firm that "
     "booked a whole train carriage by mistake, and the annual reminder that we, too, find our "
     "own hold music irritating.\n"
     "\n"
     "Nordstays for Business — billing and terms team\n"),
    # 67 · en_copia · es
    ("Modelo 347 — confirmación de cifras",
     "gestoria@pinedaasesores.example.invalid",
     "Tomás:\n"
     "\n"
     "Te confirmo las cifras del modelo 347 antes de presentarlo, para que les des el visto "
     "bueno.\n"
     "\n"
     "Operaciones con personas o entidades que superan el umbral en 2026: Termoaisla, 214.300 "
     "euros facturados; Carpintería del Vesubio, 61.480 euros; Persianas Muga, 12.940 euros; "
     "Andamios Ferrer Perelló, 7.800 euros. Total declarado: cuatro terceros.\n"
     "\n"
     "(Copia a Alex Rivas, secretaría técnica, para que quede constancia en el expediente.)\n"
     "\n"
     "A la espera de tu confirmación para presentar antes de fin de mes.\n"
     "\n"
     "Elisa Pineda\n"
     "Gestoría Pineda Asesores\n"),
    # 68 · pies_y_html · en
    ("Federation Member Update: Proposed bylaws amendment for May vote",
     "digest@coopnet-eu.example.invalid",
     "View in browser [ https://coopnet-eu.example.invalid/bylaws-2027 ]\n"
     "[image: CoopNet banner]\n"
     "Home | Governance | Working Groups | Events | Archive\n"
     "&nbsp;\n"
     "Dear member cooperatives,\n"
     "\n"
     "Ahead of the General Assembly taking place in Lyon this May, the steering committee has "
     "published the formal draft amendment to Article 9 of the federation bylaws concerning proxy "
     "voting and remote participation for smaller cooperatives unable to send a delegate in "
     "person.\n"
     "\n"
     "Key points included in the draft amendment:\n"
     "- Each member cooperative may delegate one proxy vote to another cooperative from the same "
     "regional group.\n"
     "- Written proxy forms must be lodged with the secretariat at least seven days before the "
     "opening of the Assembly.\n"
     "- Minor procedural motions may be ratified electronically within ten days following the "
     "session.\n"
     "\n"
     "Written comments and suggested wording changes are open until 2 April 2027 so the legal "
     "panel can consolidate the final version before the meeting booklet goes to print.\n"
     "Read the full draft [ https://coopnet-eu.example.invalid/article9 ]\n"
     "&nbsp;\n"
     "[image: footer logo]\n"
     "You are receiving this notice as a registered cooperative contact.\n"
     "Manage preferences [ https://coopnet-eu.example.invalid/prefs ] | Unsubscribe [ "
     "https://coopnet-eu.example.invalid/unsub ]"),
    # 69 · seguridad_e_imitaciones · fr
    ("Alerte de paiement : acompte voyage Lyon en attente",
     "alerte@banque-clair-securite.example.invalid",
     "Bonjour,\n"
     "\n"
     "Votre virement d'acompte pour le déplacement à Lyon a été mis en attente par notre système "
     "de contrôle. Pour éviter l'annulation automatique de votre réservation sous 12 heures, "
     "veuillez confirmer votre numéro de carte et le code reçu par message sur notre page "
     "sécurisée :\n"
     "\n"
     "https://banque-clair-securite.example.invalid/debloquer\n"
     "\n"
     "Cordialement,\n"
     "Service Anti-Fraude Banque Clair"),
    # 70 · peticion_enterrada · es
    ("Visita del técnico de la caldera (y una cosa para el día 20)",
     "carmen.delgado@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Te cuento cómo fue la visita del técnico de la caldera comunitaria de ayer, que al final "
     "vino a primera hora y se fue antes de las once.\n"
     "\n"
     "Llegó sobre las ocho y media, y empezamos mal: la llave que él tenía copiada no abría el "
     "cuarto de calderas, y estuvimos veinte minutos hasta dar con el juego nuevo en el cajón de "
     "la portería. Una vez dentro, revisó el quemador, la sonda de humos y la presión. Dice que "
     "el quemador está bien, pero el vaso de expansión ha perdido carga y conviene cambiarlo en "
     "la revisión de verano; no corre prisa, pero no lo dejemos para el año que viene. También "
     "vio que el purgador del circuito del portal gotea un poco, y me enseñó dónde, por si "
     "quieres echarle un vistazo.\n"
     "\n"
     "Aproveché para enseñarle la humedad del rellano del segundo, la que te comenté en la última "
     "reunión, y su opinión es que no viene de la caldera ni de las tuberías de calefacción, "
     "porque la mancha está fría y no hay presión perdida en el circuito. Cree que es "
     "condensación del ventanal, lo cual encaja con lo que dijo Nuria en su día. Le hice unas "
     "cuantas fotos con flash que me han quedado bastante aceptables y que me gustaría enseñar en "
     "la reunión de vecinos del día 20 para que nadie piense que es otra avería de la caldera.\n"
     "\n"
     "Por eso te escribo: ¿puedes confirmarme antes del jueves si el proyector del local social "
     "funciona y si el cable largo está donde siempre? Quiero pasar las fotos en la reunión del "
     "día 20.\n"
     "\n"
     "Gracias y un saludo,\n"
     "Carmen Delgado (2ºA)\n"),
    # 71 · pies_y_html · es
    ("Agenda interna de marzo en el local social",
     "comunicaciones@lostilos.example.invalid",
     "Hola a todos,\n"
     "\n"
     "Aquí tenéis el resumen de actividades del local social para este mes.\n"
     "\n"
     "====================================\n"
     "\n"
     "CALENDARIO DE MARZO 2027\n"
     "- Jueves 11, 18:30: Taller vecinal de reparación de pequeños electrodomésticos.\n"
     "- Martes 16, 10:00: Entrega de muestras de color para la fachada norte.\n"
     "- Jueves 18, 19:00: Asamblea ordinaria.\n"
     "- Miércoles 24, 19:30: Cinefórum sobre arquitectura de barrio.\n"
     "\n"
     "____________________________________\n"
     "\n"
     "Si queréis reservar la sala para alguna reunión pequeña en abril, apuntadlo en el cuadrante "
     "de la entrada.\n"
     "\n"
     "Un saludo,\n"
     "Comisión de Convivencia"),
    # 72 · ya_sabido · es
    ("Recuerda: el 1 de abril estrenamos nueva aplicación",
     "avisos@cajaalbor.example.invalid",
     "Hola:\n"
     "\n"
     "Te recordamos que el próximo 1 de abril nuestra aplicación de banca a distancia dejará de "
     "funcionar y será sustituida por la nueva aplicación Caja Albor Digital, que ya está "
     "disponible para descargar.\n"
     "\n"
     "Tus usuarios, claves y permisos se trasladan automáticamente; no necesitas hacer nada hasta "
     "que entres por primera vez en la nueva aplicación, que te pedirá activar el dispositivo con "
     "un código que te enviaremos.\n"
     "\n"
     "Como ya te informamos en enero y en febrero, las órdenes de transferencia programadas con "
     "fecha posterior al 1 de abril se mantienen.\n"
     "\n"
     "Caja Albor — Atención al cliente\n"
     "Este aviso es informativo; no respondas a este correo.\n"),
    # 73 · peticion_enterrada · fr
    ("Petit compte rendu de notre AG",
     "hugo.lemaire@lesmuriers.example.invalid",
     "Salut Alex,\n"
     "\n"
     "Comme promis, quelques nouvelles de notre assemblée générale de samedi. On était "
     "trente-deux sur quarante foyers, ce qui est un record pour nous. Les comptes ont été "
     "approuvés sans débat, et le budget de la toiture végétalisée est passé à une large "
     "majorité, après une heure de discussion sur l'entretien et les arrosages d'été.\n"
     "\n"
     "Le point le plus animé, c'était les bornes de recharge dans le parking : certains voulaient "
     "en installer quatre tout de suite, d'autres trouvaient qu'on finançait le confort de "
     "quelques-uns avec l'argent de tous. On a fini par voter une étude et un règlement d'usage "
     "avant toute installation.\n"
     "\n"
     "Pour Lyon, tout avance, je te raconterai au prochain appel.\n"
     "\n"
     "Si par hasard vous avez un modèle de règlement pour les bornes de recharge, je suis "
     "preneur, mais rien ne presse.\n"
     "\n"
     "Bises à toute l'équipe,\n"
     "Hugo"),
    # 74 · plazo_sin_urgente · fr
    ("Option de réservation de la salle d'atelier à Lyon",
     "reservations@maison-commune-lyon.example.invalid",
     "Bonjour,\n"
     "\n"
     "Nous vous confirmons que l'option posée au nom du réseau européen pour la salle des "
     "tilleuls le jeudi 13 mai reste valable jusqu'au mardi 30 mars 2027 à 18 h.\n"
     "\n"
     "Passé ce délai, sans validation écrite ni versement de l'acompte prévu dans le devis "
     "REF-LY-114, la salle sera automatiquement remise à la location pour d'autres associations.\n"
     "\n"
     "Bien cordialement,\n"
     "L'équipe d'accueil"),
    # 75 · plazo_sin_urgente · es
    ("Justificantes de gastos de la subvención — recepción hasta el jueves",
     "tomas.ferrer@lostilos.example.invalid",
     "Alex:\n"
     "\n"
     "Te dejo por escrito lo que comentamos el otro día. Para poder preparar la justificación de "
     "la subvención con tiempo, todos los justificantes de gastos de febrero tienen que estar "
     "depositados en la secretaría antes del jueves 11 de marzo a las 18:00. Después de esa hora "
     "ya no puedo garantizar que entren en este lote; entrarían en la siguiente remesa de abril, "
     "que complicaría los números del informe.\n"
     "\n"
     "A día de hoy faltan: la factura del andamiaje del segundo mes, el justificante del informe "
     "ambiental y dos recibos pequeños de material del portal. Si alguno lo tienes tú, súbelo "
     "cuando puedas.\n"
     "\n"
     "El resto va bien. La previsión es cerrar el dossier la semana del 22 y dejarlo listo para "
     "la entrega del día 31.\n"
     "\n"
     "Tomás\n"),
    # 76 · conocido_dudoso · fr
    ("On double les aides, paraît-il",
     "hugo.lemaire@logisensemble.example.invalid",
     "Salut Alex,\n"
     "\n"
     "Je te raconte ce qui se dit ici, pour que tu saches dans quel état d'esprit on est à Lyon.\n"
     "\n"
     "La rumeur du moment, venue d'un ami dont le beau-frère travaille dans un ministère — tu "
     "vois le genre —, c'est que l'État va doubler toutes les aides à la rénovation énergétique à "
     "partir du mois prochain. Toutes, paraît-il : les primes, les prêts bonifiés, tout. Du coup, "
     "la moitié de notre conseil veut geler la chaufferie en attendant, et l'autre moitié dit que "
     "si on attend un mois à chaque rumeur, on ne fait plus rien.\n"
     "\n"
     "Personnellement, je n'y crois qu'à moitié. Si c'était vrai, ce serait dans les journaux "
     "depuis trois semaines. Mais bon, tu imagines l'ambiance.\n"
     "\n"
     "On en reparle à Lyon, de préférence devant une assiette.\n"
     "\n"
     "Hugo\n"),
    # 77 · pies_y_html · es
    ("Cambio de hora de la visita (breve)",
     "nuria.cabal@arquiboreal.example.invalid",
     "Alex:\n"
     "\n"
     "Ojo, cambio de última hora: la empresa adelanta la visita del día 22 a las 9:30 en lugar de "
     "las 10:00, porque el picado de esa mañana se hace antes y el técnico quiere enseñarnos las "
     "catas abiertas.\n"
     "\n"
     "Nuria\n"
     "\n"
     "Enviado desde mi móvil\n"
     "\n"
     "--\n"
     "Nuria Cabal — arquitecta\n"
     "ArquiBoreal Estudio de Arquitectura\n"
     "Despacho de obra Los Tilos: nuria.cabal@arquiboreal.example.invalid\n"
     "Dirección facultativa de la rehabilitación energética\n"
     "https://arquiboreal.example.invalid/lostilos\n"
     "\n"
     "P.D.: Perdón por lo escueto, escribo desde la escalera. Si la hora nueva te viene mal por "
     "lo que sea, dímelo hoy y lo retrasamos, que aún estamos a tiempo.\n"),
    # 78 · seguridad_e_imitaciones · es
    ("Transferencia realizada",
     "avisos@cajaalbor.example.invalid",
     "Caja Albor le informa:\n"
     "\n"
     "Se ha realizado una transferencia desde la cuenta ****4471 (Soc. Coop. Los Tilos) por "
     "importe de 12.480,00 euros a favor de Construcciones Robledal, concepto «Certificación 6 "
     "cubierta», el 8 de marzo de 2027 a las 11:52.\n"
     "\n"
     "Si usted no ha ordenado esta operación, contacte con su oficina.\n"
     "\n"
     "Este es un mensaje automático; por favor, no responda a este correo."),
    # 79 · plazo_sin_urgente · es
    ("Préstamo de expositores para mayo",
     "prestamos@arcadeniebla.example.invalid",
     "La opción sobre los dos expositores de sobremesa queda anotada hasta el 10 de mayo. Si para "
     "entonces no consta recogida, pasarán al siguiente centro de la lista. No hay fianza hasta "
     "la recogida; mientras tanto siguen siendo una opción, no una reserva firme. Lo comento "
     "porque en pasos anteriores os pedían la fianza para apartarlos."),
    # 80 · ya_sabido · es
    ("Recordatorio: nueva aplicación de Caja Albor a partir del 1 de abril",
     "comunicaciones@cajaalbor.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Le recordamos que el próximo 1 de abril Caja Albor sustituirá su aplicación actual por una "
     "nueva aplicación de banca a distancia.\n"
     "\n"
     "Hasta esa fecha podrá seguir usando la aplicación de siempre con normalidad. A partir del 1 "
     "de abril, descargue la nueva aplicación desde la tienda de aplicaciones de su móvil y "
     "acceda con sus credenciales habituales. Sus domiciliaciones, transferencias periódicas y "
     "tarjetas no se verán afectadas.\n"
     "\n"
     "Caja Albor nunca le pedirá sus claves por correo electrónico ni por teléfono.\n"
     "\n"
     "Atentamente,\n"
     "Caja Albor"),
    # 81 · citas_y_reenvios · fr
    ("Tr: Liste des participants — salle de la Croix-Rousse",
     "hugo.lemaire@lesmuriers.example.invalid",
     "Alex, tu peux m'envoyer les noms de votre délégation avant le 26 mars ? La salle me les "
     "demande pour les badges, voir ci-dessous. Juste prénom, nom et organisation.\n"
     "\n"
     "Merci !\n"
     "Hugo\n"
     "\n"
     "-------- Message transféré --------\n"
     "De : Accueil Salle de la Croix-Rousse <accueil@salle-croixrousse.example.invalid>\n"
     "Date : lun. 8 mars 2027 à 15:47\n"
     "Objet : Liste des participants\n"
     "À : Hugo Lemaire <hugo.lemaire@lesmuriers.example.invalid>\n"
     "\n"
     "Bonjour Monsieur Lemaire,\n"
     "\n"
     "Pour des raisons de sécurité, nous vous remercions de nous transmettre la liste nominative "
     "des participants au plus tard le vendredi 26 mars. Les personnes qui n'y figureront pas ne "
     "pourront pas recevoir de badge d'accès.\n"
     "\n"
     "Cordialement,\n"
     "Le service accueil"),
    # 82 · peticion_enterrada · en
    ("A few things we learnt mending the noticeboard",
     "lucy@reedstep.example.invalid",
     "A brief account of the noticeboard saga, since the photos make it look as though we brought "
     "it inside just to give it a coat of paint. The bottom rail was the problem. It had been "
     "holding water at the corner where a screw had gone in at an angle. The top looked worse "
     "because it had bleached in the sun, but the wood there was sound. We kept both pieces. "
     "There was enough spare length on the bottom one to lose the soft end and still fit it back "
     "in the frame.\n"
     "\n"
     "We tried the old backing sheet with a pin before buying anything new. It took a pin fine as "
     "long as it was lying flat on the workbench, which explains how it passed a perfectly "
     "useless test two years ago. Upright it bowed out as soon as the corner screws went in. The "
     "new backing is one piece and much lighter than I expected. Anyone who remembers the blue "
     "strip down the side will be disappointed: it turned out to be tape over a join, not a "
     "feature. The tray underneath still catches pins, though nobody could remember whose idea it "
     "was.\n"
     "\n"
     "Mara, could you put the tin of drawing pins back in our hall cupboard when you're next "
     "there?\n"
     "\n"
     "Lucy"),
    # 83 · ya_sabido · fr
    ("Lyon : un exemple pour la table du samedi",
     "hugo@courtilmiette.example.invalid",
     "Comme prévu, on se retrouve à Lyon en mai. Pour la table du samedi, j'ai encore une place "
     "dans la pochette d'exemples. Tu préfères qu'on présente votre tableau des dépenses ou le "
     "plan du passage provisoire ? Dis-moi lequel je garde, je fais les tirages jeudi."),
    # 84 · pies_y_html · en
    ("Monitoring report - February",
     "reports@thermalyse.example.invalid",
     "Dear Alex,\n"
     "\n"
     "Please find attached the monthly energy monitoring report for Los Tilos for February. This "
     "is the first full month with the new roof in place.\n"
     "\n"
     "In short: heating demand on the top floor is down by about 28% compared with February last "
     "year, adjusted for outdoor temperature. Two sensors on the north facade (flats 2C and 4C) "
     "have stopped sending data since 19 February; we will replace them during our next visit "
     "unless you would like us to come sooner.\n"
     "\n"
     "These figures may be useful for the grant report, but please treat them as provisional "
     "until the quarterly review.\n"
     "\n"
     "Kind regards,\n"
     "Siobhan Kerr\n"
     "Thermalyse Monitoring\n"
     "\n"
     "This e-mail and its attachments are confidential and intended solely for the use of the "
     "individual or entity to whom they are addressed. If you have received this e-mail in error, "
     "please notify the sender immediately and delete it. Any views or opinions expressed are "
     "solely those of the author and do not necessarily represent those of Thermalyse Monitoring."),
    # 85 · peticion_enterrada · es
    ("Parte del lunes: zaguán, muestras y paso cubierto",
     "nuria@trazadebrezo.example.invalid",
     "Alex:\n"
     "\n"
     "He separado lo que vimos ayer de lo que quedó anotado de la visita anterior, porque las dos "
     "hojas llevan el mismo encabezado y en el local acabaron apiladas en el orden contrario. "
     "Este es el parte del lunes. Hacía viento en el patio, aunque menos que en la calle. A "
     "primera hora la esquina del zaguán estaba mojada y la puerta pequeña se hinchaba un poco "
     "por abajo; a mediodía ya cerraba sin levantarla del tirador. Anoté ambas cosas por si las "
     "fotos que sacó el encargado, ya con sol, daban la impresión de que no había corrido agua "
     "por allí.\n"
     "\n"
     "Zaguán. La marca oscura de la baldosa que se ve junto al felpudo no es nueva. Se aprecia, "
     "ampliando, en la foto que hizo Irene cuando se despejó la entrada. Sigue sin haber "
     "movimiento al pisar y tampoco cambia de tono al frotar con un paño húmedo. No la hemos "
     "sumado al parte de daños de la obra. En cambio, al abrir de par en par, la hoja roza en la "
     "cantonera que protege el primer peldaño. Es un roce mínimo que solo se nota con la puerta "
     "calzada; de momento hemos quitado la cuña amarilla. La conserje ha dejado la de madera "
     "dentro del armario, porque esta mañana vino alguien a recoger la amarilla creyendo que era "
     "del equipo de limpieza.\n"
     "\n"
     "Muestras. Dejamos secar las tres probetas de mortero en el banco exterior hasta después del "
     "descanso. De pie y con el sol a la espalda, la clara parecía casi igual que la del centro. "
     "Al mirarlas desde abajo, con la luz que recibe la fachada norte, las dos se distinguían sin "
     "esfuerzo. La de la derecha tiene un grano algo más visible y un borde más oscuro: ese borde "
     "es del molde, no del acabado. La decisión sobre color sigue tal como estaba. Hemos guardado "
     "los trozos sueltos en una bandeja, en vez de embolsarlos directamente, para no acabar "
     "tomando el polvo del fondo por parte de la mezcla. La bandeja gris no pertenece a la "
     "comunidad; la trajo el encargado con el nivel de mano.\n"
     "\n"
     "Paso cubierto. Quedaba un charco bajo el extremo del tablero. Al moverlo vimos que el punto "
     "bajo cae justo del lado de la rejilla, así que no hay que levantar todo el paso para que "
     "corra el agua. Cambiamos de sentido el último tramo y se quedó seco al cabo de un rato. La "
     "cinta que separa el paso del acopio se ve bien desde el patio y peor desde el vestíbulo. "
     "Tomé una foto mirando hacia fuera, que es justo la que faltaba en la carpeta. En la otra "
     "dirección el reflejo del cristal oculta la cinta y hace parecer más estrecho el paso. La "
     "medida libre es la misma que anotamos la semana pasada. Es la distancia entre elementos "
     "fijos, no el ancho de la baldosa.\n"
     "\n"
     "Ruido. No hubo perforaciones ayer. El golpe que se oyó hacia las once coincidió con el "
     "cierre del portón de servicio; lo repetimos suavemente y sonó en el mismo sitio. La goma "
     "del tope está entera, pero se ha desplazado lo suficiente para que el metal toque el marco. "
     "Es un asunto de mantenimiento, no del frente de obra. Tampoco cambiamos la ubicación del "
     "cubo de arena que suele estar junto al portón. En una foto parece detrás de la valla porque "
     "la cámara estaba pegada al suelo. El cubo sigue del lado transitable y conserva la tapa, "
     "que se había perdido el mes pasado.\n"
     "\n"
     "El camión que trajo los tableros entró por el lado ancho y salió marcha adelante. El punto "
     "que parecía más justo sobre el plano resultó cómodo una vez plegada la hoja interior de la "
     "puerta, sin tocar el árbol ni el banco. En la maniobra de salida quedó a la vista un "
     "desconchón viejo en el borde del banco; lo atribuyo al tiempo porque el canto está "
     "redondeado y no había virutas debajo. No hemos hecho ninguna prueba con la plataforma "
     "todavía. El transportista ha pasado un croquis de dimensiones que coincide con la ficha que "
     "tenemos y deja recorrido para bajar la barandilla una vez que el equipo esté en posición.\n"
     "\n"
     "Inventario. Hay dos tablones de repuesto junto a los sacos, no tres. El tercero que se ve "
     "de canto es el que tiene la cara pintada y estaba contado ya entre las piezas de "
     "protección. Las bridas naranjas de los sacos solo separan dos tandas del mismo material. "
     "Hay una hoja de entrega firmada por la primera y otra por la segunda; ninguna incorpora "
     "trabajo adicional ni cambia el precio. En el parte anterior llamé «fieltro» a la lámina del "
     "suelo y en las hojas de entrega figura como protección de fibra. Se trata de la misma "
     "lámina. No quedó ningún rollo abierto a la intemperie cuando cerramos.\n"
     "\n"
     "El viernes el equipo que trae la plataforma tiene otra descarga después. Cuenta con "
     "quedarse solo durante la mañana y trasladar el vehículo tan pronto como suelte la última "
     "pieza. La franja del patio que mejor le sirve es la que queda frente al tablón, donde no "
     "invade el itinerario cubierto. La alternativa es el lunes, y entonces ya no coincide con la "
     "persona que hizo la medición del suelo. El alquiler por día es el mismo; lo que perdemos si "
     "no encaja es la mañana que se había reservado para el montaje.\n"
     "\n"
     "Alex, ¿me confirmas antes de las doce del miércoles si autorizas ocupar dos plazas del "
     "patio el viernes por la mañana para montar la plataforma?\n"
     "\n"
     "Nuria"),
    # 86 · urgencia_fabricada · fr
    ("DERNIÈRE CHANCE : webinaire « Toitures & subventions 2027 » — inscription avant minuit",
     "atelier@toituresetrancies.example.invalid",
     "Bonjour,\n"
     "\n"
     "DERNIÈRE CHANCE : les inscriptions au webinaire « Toitures & subventions 2027 » ferment ce "
     "soir à minuit, et la session ne sera ni rediffusée ni renvoyée aux inscrits en retard.\n"
     "\n"
     "Au programme : les nouvelles aides à la rénovation des toitures, les erreurs qui font "
     "perdre des milliers d'euros, et les témoignages exclusifs de trois copropriétés qui ont "
     "réussi.\n"
     "\n"
     "Après ce soir, il faudra attendre la prochaine session... si elle a lieu un jour. Ne ratez "
     "pas cette occasion unique.\n"
     "\n"
     "Inscription : https://toituresetrancies.example.invalid/webinaire\n"
     "\n"
     "L'équipe de l'Atelier Toitures & Tranches\n"),
    # 87 · pies_y_html · en
    ("About the May handouts",
     "aoife@redpatios.example.invalid",
     "The meeting handouts will be on the side table, not in the welcome packs. We won't put a "
     "copy on each chair this year. That leaves space on the chairs for the translated agenda, "
     "which is the one thing people were looking for as the session opened last time.\n"
     "\n"
     "We've put the material for the morning walk in a different pile. The maps are small enough "
     "to take outside and the sheets about costs are easier to read sitting down. We printed them "
     "back to back last year and people kept walking off with the figures, which meant there "
     "weren't any at the table in the afternoon. There'll be a small sign saying which sheets can "
     "be taken away.\n"
     "\n"
     "-- \n"
     "Aoife\n"
     "Network secretariat\n"
     "Room bookings, visit notes and shared print requests\n"
     "The office is staffed on Tuesday and Thursday mornings.\n"
     "For invoices please use accounts@redpatios.example.invalid.\n"
     "\n"
     "P.S. Alex, could you tell me whether you are bringing five copies of your costs sheet or "
     "fifteen? If it's five I've got time to add a small stack to our print run. I don't need the "
     "updated figures yet; I'm just trying to get the tray order right before Thursday."),
    # 88 · urgencia_fabricada · es
    ("ACCIÓN INMEDIATA: actualización tarifaria de suministro de mortero mineral",
     "pedidos@revonorte.example.invalid",
     "Buenos días:\n"
     "\n"
     "Le escribimos con carácter urgente porque mañana miércoles entra en vigor la nueva tarifa "
     "de primavera para los suministros de mortero mineral transpirable, malla de fibra y "
     "perfilería de arranque que suelen emplearse en rehabilitaciones de fachada con aislamiento "
     "por el exterior.\n"
     "\n"
     "El fabricante nos ha comunicado un ajuste generalizado por costes de transporte y energía "
     "que eleva en un 8% el precio del saco de 25 kg en pedidos inferiores a diez palés. Si no "
     "recibimos su pedido en firme antes de las 18:00 de hoy, perderán automáticamente las "
     "condiciones reservadas de 2026 y la cotización pasará a calcularse con la nueva lista.\n"
     "\n"
     "Para su estimación de 240 sacos para la fachada norte, el ahorro de confirmar hoy ronda los "
     "420 euros más impuestos, siempre que indiquen también el tono mineral elegido en el plazo "
     "de siete días naturales. Si prefieren mantener la fecha de entrega abierta hasta abril, "
     "podemos retener el lote en almacén durante quince días sin coste adicional.\n"
     "\n"
     "Por favor, confírmenos hoy mismo si desean bloquear el precio antes del cierre.\n"
     "\n"
     "Atentamente,\n"
     "Álvaro Mendoza\n"
     "Comercial Revonorte"),
    # 89 · pies_y_html · es
    ("Modelo 303 — borrador para revisar antes del viernes",
     "gestoria@pinedaasesores.example.invalid",
     "Hola, Alex, Tomás:\n"
     "\n"
     "Os dejo el borrador del modelo 303 del primer trimestre de la cooperativa, con los números "
     "salidos de la contabilidad que me pasasteis en febrero. El resultado es a compensar: 1.315 "
     "euros, por el IVA soportado de la obra, superior al repercutido.\n"
     "\n"
     "Antes de presentarlo necesito que reviséis dos cosas: primero, que las facturas de "
     "Termoaisla entran todas en este trimestre, incluida la certificación de febrero, y segundo, "
     "que el recibo pequeño de material del portal va como gasto corriente y no como obra, tal "
     "como está apuntado.\n"
     "\n"
     "Revisadlo y decidme algo antes del viernes 12 de marzo, porque el lunes siguiente empieza "
     "el periodo de presentación y prefiero ir con margen.\n"
     "\n"
     "Elisa Pineda\n"
     "Gestoría Pineda Asesores\n"
     "\n"
     "------------------------------------------------------------------\n"
     "Este mensaje y sus adjuntos van dirigidos exclusivamente a sus\n"
     "destinatarios y pueden contener información confidencial sometida a\n"
     "secreto profesional. Si usted no es el destinatario, le informamos\n"
     "de que la lectura, copia o difusión de su contenido está prohibida;\n"
     "en tal caso, le rogamos nos lo comunique de inmediato y proceda a su\n"
     "destrucción. Los datos personales contenidos en este correo se tratan\n"
     "conforme a la normativa de protección de datos vigente, con la única\n"
     "finalidad de la relación profesional que nos une.\n"
     "------------------------------------------------------------------\n"),
    # 90 · urgencia_fabricada · es
    ("¡Último aviso! El muestrario sale hoy",
     "salidas@trazadebrezo.example.invalid",
     "Si no confirmas antes de las 13:00, tu muestrario no podrá salir con la ruta de hoy. Las "
     "muestras que reservó Nuria se quedan igualmente en el almacén, a su nombre. Podemos "
     "enviarlas en el siguiente reparto, que pasa el jueves, sin recargo."),
    # 91 · plazo_sin_urgente · es
    ("Acceso al cuarto de instalaciones mañana miércoles",
     "inspeccion.agua@servicioslocales.example.invalid",
     "Buenos días:\n"
     "\n"
     "Le escribimos en relación con la revisión periódica de los contadores generales del "
     "edificio Los Tilos (expediente REV-2027-088). El técnico pasará mañana miércoles 10 de "
     "marzo entre las 9:00 y las 11:30.\n"
     "\n"
     "Para mantener el turno asignado necesitamos que nos confirme hoy antes de las 17:00 que una "
     "persona de la cooperativa abrirá el cuarto de instalaciones y el acceso a la terraza de "
     "cubierta. Si no recibimos confirmación, la cita pasará a la lista de mayo.\n"
     "\n"
     "Un saludo,\n"
     "Negociado de Inspecciones"),
    # 92 · boletines · en
    ("Civic Blocks Letter #18: How shared courtyards cooled dense towns",
     "letter@civicblocks.example.invalid",
     "Civic Blocks — Letter 18\n"
     "March 2027\n"
     "\n"
     "Dear subscriber,\n"
     "\n"
     "Whenever planners talk about urban heat resilience today, they tend to jump straight to "
     "glossy masterplans and expensive district sensors. Yet a quick walk through "
     "nineteenth-century cooperative housing districts across northern Europe reminds us how much "
     "passive cooling relied on modest geometric rules: courtyard width proportional to building "
     "height, deciduous trees positioned on the south-west corner, and light limewash on shaded "
     "stairwells.\n"
     "\n"
     "In this issue we examine archive drawings from three municipal housing trusts built between "
     "1908 and 1931. Their records show how residents maintained shared cisterns and seasonal "
     "shading sails through simple annual chores written directly into the cooperative bylaws. "
     "When modern retrofit teams replace those quiet habits with sealed glass lobbies, summer "
     "temperatures inside the common stairwells often jump by four degrees.\n"
     "\n"
     "We also include a short reading list on how non-profit land trusts preserve long-term "
     "affordability while budgeting responsibly for forty-year facade maintenance cycles.\n"
     "\n"
     "Read the full essay at https://civicblocks.example.invalid/issue-18\n"
     "\n"
     "Best wishes,\n"
     "Hannah Lind, Editor"),
    # 93 · plazo_sin_urgente · es
    ("Comunicación de renovación anual de póliza multirriesgo COM-842",
     "renovaciones@segurosrobledal.example.invalid",
     "Estimada cooperativa Los Tilos:\n"
     "\n"
     "Le informamos de que la póliza multirriesgo comunitaria COM-842, suscrita para el edificio "
     "de 48 viviendas y sus elementos comunes, vence el próximo 12 de abril de 2027 y se "
     "prorrogará automáticamente por un nuevo periodo anual de doce meses conforme a las "
     "condiciones particulares actualizadas que ya tiene disponibles en su área privada.\n"
     "\n"
     "La revisión de prima correspondiente al ejercicio 2027 contempla un ajuste moderado "
     "vinculado al índice general de costes de reparación de siniestros por agua y daños "
     "eléctricos. El resto de coberturas principales —responsabilidad civil frente a terceros, "
     "daños estéticos en portales y asistencia urgente en instalaciones generales— se mantiene en "
     "los mismos límites contratados durante el año anterior. Tenga en cuenta que la cobertura de "
     "obra menor no sustituye a las pólizas específicas de la contrata durante los trabajos de "
     "fachada.\n"
     "\n"
     "De acuerdo con la cláusula 14 de las condiciones generales, si desean modificar capitales "
     "asegurados, añadir coberturas opcionales o no renovar la póliza, deberán comunicarlo por "
     "escrito antes del viernes 12 de marzo de 2027 a las 23:59.\n"
     "\n"
     "Reciba un cordial saludo,\n"
     "Departamento de Cartera\n"
     "Seguros Robledal"),
    # 94 · ya_sabido · en
    ("Lyon in May - a quick reminder",
     "aoife.brennan@commonroof.example.invalid",
     "Dear all,\n"
     "\n"
     "As you know, our spring meeting takes place in Lyon in May, hosted by Les Mûriers. Nothing "
     "has changed since the last update.\n"
     "\n"
     "One small addition: a map with the venue, the study visit meeting points and the nearest "
     "tram stops is now in the members' area, under \"Lyon 2027\". No need to print it, it will "
     "also be in the booklet.\n"
     "\n"
     "Best,\n"
     "Aoife"),
    # 95 · boletines · fr
    ("Sentiers & Sommets : changement de formule",
     "lettre@sentiers-sommets.example.invalid",
     "SENTIERS & SOMMETS\n"
     "La lettre des randonneurs\n"
     "\n"
     "Chers lecteurs,\n"
     "\n"
     "Depuis huit ans, cette lettre vous accompagne chaque mois sur les chemins de moyenne "
     "montagne : itinéraires, conseils d'équipement, récits de traversées et portraits de "
     "gardiens de refuge.\n"
     "\n"
     "Nous devons aujourd'hui vous annoncer un changement. À partir du 1er avril, la lettre "
     "complète sera réservée aux abonnés payants (3 euros par mois). Les lecteurs gratuits "
     "continueront de recevoir un court résumé mensuel avec un seul itinéraire. Si vous ne "
     "souhaitez ni l'un ni l'autre, vous pouvez vous désinscrire à tout moment.\n"
     "\n"
     "Dans ce numéro : la traversée des crêtes du Haut-Vallon en trois jours, le test de quatre "
     "bâtons de marche légers, et un entretien avec une bergère qui garde ses brebis dans le même "
     "alpage depuis trente ans.\n"
     "\n"
     "Lire la suite : https://sentiers-sommets.example.invalid/mars\n"
     "\n"
     "S'abonner : https://sentiers-sommets.example.invalid/abonnement\n"
     "Se désinscrire : https://sentiers-sommets.example.invalid/desinscription"),
    # 96 · ya_sabido · es
    ("Hoja informativa de abril: cuota y subvención",
     "tferrer@lostilos.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Ya he preparado el borrador de la nota para los portales con lo que ya aprobamos: la subida "
     "de la cuota mensual de 58 a 64 euros a partir de abril y el recordatorio de que la "
     "justificación de la subvención se entrega el 31 de marzo.\n"
     "\n"
     "Antes de imprimir las copias para los buzones, confírmame por favor si incluimos también en "
     "el pie de página el horario de atención de secretaría de los miércoles o prefieres dejarlo "
     "fuera.\n"
     "\n"
     "Gracias,\n"
     "Tomás"),
    # 97 · ya_sabido · es
    ("Fachada norte: fecha del andamio",
     "obra@estudiocabal.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Recapitulo para la comisión de obra, aunque ya lo sabéis: la cubierta quedó terminada en "
     "febrero y está recepcionada, y lo que queda es la fachada norte, con el aislamiento por el "
     "exterior que se aprobó en noviembre.\n"
     "\n"
     "Como sabéis también, el plan sigue siendo el de siempre: limpieza del soporte la semana del "
     "15, tratamiento del dintel de la escalera, colocación del panel de fibra de madera por "
     "paños de arriba abajo y acabado mineral antes de finales de mayo. El presupuesto no varía "
     "respecto a lo que ya se presentó en la última junta, y las carpinterías de los rellanos se "
     "cambian dentro de esta misma fase.\n"
     "\n"
     "La novedad es que el andamio se montará a partir del lunes 22 de marzo, durante tres días, "
     "y el patio interior estará cerrado esas mañanas. Lo demás no cambia.\n"
     "\n"
     "Saludos,\n"
     "Estudio Cabal — oficina técnica"),
    # 98 · seguridad_e_imitaciones · es
    ("Aviso de seguridad: nuevo inicio de sesión en su banca a distancia",
     "seguridad@cajaalbor.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Le informamos de que hoy, 9 de marzo de 2027, a las 13:47, se ha producido un inicio de "
     "sesión en la banca a distancia de la cuenta de COOPERATIVA DE VIVIENDA LOS TILOS desde un "
     "dispositivo que no habíamos registrado anteriormente:\n"
     "\n"
     "Dispositivo: ordenador (sistema de escritorio)\n"
     "Ubicación aproximada por red: zona centro\n"
     "\n"
     "Si ha sido usted o alguna persona autorizada (por ejemplo, desde el equipo de la "
     "secretaría), puede ignorar este aviso.\n"
     "\n"
     "Si NO reconoce este acceso, le recomendamos cambiar las claves firmando en la oficina o a "
     "través de la aplicación oficial, y avisar a su gestor.\n"
     "\n"
     "Recuerde: Caja Albor jamás le pedirá sus claves, códigos o tarjetas completas por correo o "
     "por teléfono.\n"
     "\n"
     "Caja Albor — Servicio de seguridad\n"),
    # 99 · boletines · es
    ("Ciudades de Barro n.º 42: los patios que enfriaban la ciudad",
     "boletin@ciudadesdebarro.example.invalid",
     "CIUDADES DE BARRO\n"
     "Boletín quincenal de historia urbana y arquitectura popular — n.º 42\n"
     "\n"
     "Los patios que enfriaban la ciudad\n"
     "\n"
     "Antes de que existieran los aparatos de aire acondicionado, las ciudades del sur se "
     "defendían del calor con una herramienta que parece sencilla: el patio. No era un capricho "
     "decorativo. En las casas de vecinos de muchas ciudades mediterráneas, el patio funcionaba "
     "como un pulmón térmico: por la noche se llenaba de aire fresco, que se acumulaba en las "
     "plantas bajas, y por el día los toldos, las plantas y el agua de los aljibes retrasaban el "
     "calentamiento.\n"
     "\n"
     "Los estudios de campo que reseñamos este mes, hechos con sensores en una docena de casas de "
     "vecinos rehabilitadas, muestran diferencias de hasta seis grados entre el patio y la calle "
     "a primera hora de la tarde. Lo interesante es que esa diferencia se pierde casi por "
     "completo cuando el patio se cubre con un lucernario sin ventilación, una reforma muy "
     "frecuente en los años setenta.\n"
     "\n"
     "También repasamos la historia de las ordenanzas municipales que, a principios del siglo XX, "
     "obligaban a dimensionar los patios en función de la altura del edificio, y cómo esas "
     "normas, pensadas para la higiene, acabaron moldeando el clima interior de barrios enteros.\n"
     "\n"
     "En la sección de lecturas, una monografía sobre los corrales de vecinos y una tesis sobre "
     "la ventilación cruzada en las viviendas obreras de entreguerras.\n"
     "\n"
     "Leer el número completo: https://ciudadesdebarro.example.invalid/42\n"
     "\n"
     "Ciudades de Barro se edita gracias a sus suscriptores. Darte de baja: "
     "https://ciudadesdebarro.example.invalid/baja"),
    # 100 · conocido_dudoso · en
    ("Funding rumour",
     "aoife.brennan@commonroof.example.invalid",
     "Hi Alex,\n"
     "\n"
     "Just between us for now: I heard from someone at another network that the programme funding "
     "our secretariat is going to be cut completely next year. If that's true, Lyon might be the "
     "last meeting we can organise in this format, and delegates might have to cover their own "
     "travel from the autumn.\n"
     "\n"
     "Some background, since you joined after the last funding round. The secretariat is paid for "
     "almost entirely by a three-year operating grant from the programme, which covers my post, "
     "the part-time communications role, the translation budget and the travel for two delegates "
     "per member organisation to each meeting. Member fees only cover about a fifth of that. The "
     "current grant runs until the end of next year, and the renewal call is supposed to open in "
     "the autumn.\n"
     "\n"
     "What I was told, over coffee at a conference last week, is that the programme is being "
     "\"refocused\" and that networks like ours will no longer be eligible for operating grants, "
     "only for project funding. The person who said it works for a much larger network and seemed "
     "quite sure, but she also admitted she'd heard it from someone else. It may well be a "
     "garbled version of the draft work programme, which I haven't been able to see yet.\n"
     "\n"
     "I haven't seen anything in writing and the programme office hasn't contacted us, so please "
     "don't spread it. I've asked our contact there for a call and I'll raise it with the "
     "steering group once I know more. But it might be worth having a quiet think about whether "
     "Los Tilos could cover travel costs itself if it came to that, or whether a shared-car or "
     "shared-room arrangement with Les Mûriers would make a difference.\n"
     "\n"
     "I'll let you know as soon as I hear anything official.\n"
     "\n"
     "Aoife"),
    # 101 · urgencia_fabricada · fr
    ("Dernier rappel avant clôture des inscriptions",
     "accueil@courtilmiette.example.invalid",
     "Il ne vous reste que quelques heures pour vous inscrire à la conversation de ce soir sur "
     "les cours pavées. Le lien d'inscription sera fermé à 17 h, le temps de faire la liste des "
     "personnes qui souhaitent prendre la parole. La salle de discussion ne permet pas de garder "
     "le micro ouvert à tout le monde et, la dernière fois, nous avons passé la moitié de la "
     "séance à chercher qui parlait.\n"
     "\n"
     "L'entretien porte sur deux cours qui ont été refaites à partir d'un dessin assez semblable. "
     "Dans la première, l'eau disparaissait sous les dalles ; dans la seconde, elle restait dans "
     "les joints. On montrera les coupes, puis les photos prises un jour de pluie. Ce n'est pas "
     "une présentation de produits : la personne qui a fait les dessins viendra raconter ce "
     "qu'elle a changé entre les deux chantiers.\n"
     "\n"
     "Si l'horaire ne vous arrange pas, nous déposerons l'enregistrement et les croquis dans nos "
     "archives vendredi, sans inscription. On y verra aussi les bordures que nous avons "
     "retrouvées sous le béton et dont on n'a retenu que les éléments intacts."),
    # 102 · boletines · es
    ("Boletín La Cornisa nº 61 — La fachada ventilada que no fue",
     "boletin@lacornisa.example.invalid",
     "LA CORNISA — boletín de arquitectura bioclimática y reforma urbana, nº 61\n"
     "\n"
     "La fachada ventilada que no fue\n"
     "\n"
     "En 2009, un pequeño ayuntamiento de la meseta decidió rehabilitar un bloque municipal de "
     "1968 con fachada ventilada, entonces la solución de moda. El proyecto era correcto, la "
     "empresa seria, y el dinero salía de un fondo estatal que exigía terminar en dieciocho "
     "meses. Terminaron en catorce. Nadie volvió a mirar aquella fachada hasta 2022, cuando un "
     "estudio de la universidad cercana la eligió para un seguimiento a largo plazo.\n"
     "\n"
     "Lo que encontraron fue una lección barata, de las que solo da el tiempo: el sistema "
     "funcionaba térmicamente —los consumos habían bajado un 34%—, pero los anclajes de la "
     "subestructura, calculados al milímetro sobre plano, se habían instalado con tolerancias que "
     "el viento dominante fue destensando año a año. No había peligro, pero sí un ruido rítmico "
     "en las noches de temporal que los vecinos llevaban una década describiendo como «el "
     "fantasma del bloque».\n"
     "\n"
     "La moraleja que sacan los autores no es contra la fachada ventilada, sino contra una idea: "
     "la de que una envolvente se termina el día de la recepción. Los edificios bien "
     "rehabilitados, escriben, son los que alguien sigue mirando.\n"
     "\n"
     "En el próximo número: galerías acristaladas como captadores de invierno, y por qué las "
     "desmontamos en los noventa.\n"
     "\n"
     "—\n"
     "La Cornisa sale quincenalmente. Para dejar de recibirla, responde con el asunto «baja».\n"),
    # 103 · citas_y_reenvios · fr
    ("Re : version du plan à garder",
     "hugo@courtilmiette.example.invalid",
     "J'ai retrouvé le bon plan dans le carton. C'est celui avec la porte dessinée en pointillé. "
     "Tu peux laisser les dossiers comme ils sont ; je repars avec le tirage qu'on a sur place.\n"
     "\n"
     "Le lun. 8 mars 2027 à 16:21, Hugo <hugo@courtilmiette.example.invalid> a écrit :\n"
     "> Alex, tu peux me dire quel plan tu as gardé ?\n"
     "> Je n'ai dans ma pochette que la version avec la porte barrée."),
    # 104 · plazo_sin_urgente · es
    ("Delegación de firma para la visita del día 22",
     "nuria.cabal@arquiboreal.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Te escribo por un trámite interno, sin ninguna prisa. La visita de la dirección facultativa "
     "a la fachada quedó para el lunes 22 a las 10:00, y para que la empresa pueda arrancar el "
     "picado el día 15 hace falta que la cooperativa delegue por escrito la firma de las órdenes "
     "de trabajo en mí durante lo que queda de obra.\n"
     "\n"
     "El impreso lo tiene la gestoría desde febrero y solo requiere la firma de Irene como "
     "presidenta. Si lo firma antes del viernes 26 de marzo, la delegación queda constituida y el "
     "calendario no se mueve. Si llega después, habría que reorganizar la primera quincena.\n"
     "\n"
     "Cuando hables con Irene, si te surge, coméntaselo; yo se lo he recordado también por su "
     "correo. Nada más.\n"
     "\n"
     "Nuria\n"),
    # 105 · peticion_enterrada · es
    ("Apuntes de la reunión del cuarto de bicis",
     "irene@lostilos.example.invalid",
     "Alex:\n"
     "\n"
     "Te dejo lo que salió del encuentro del sábado. Hacía tanto frío en el sótano que lo de "
     "estar de pie mirando el soporte acabó siendo más breve que lo de hablar luego, arriba, con "
     "los cafés. Vinieron ocho personas de seis viviendas, más dos críos que midieron las "
     "bicicletas con una cinta de costura y se tomaron el encargo muy en serio.\n"
     "\n"
     "El soporte del fondo se queda. Con la rueda delantera delante y el manillar girado cabe una "
     "bici pequeña sin estrechar el paso. Probamos también con una grande, pero el pedal "
     "sobresale justo al nivel donde uno apoya la mano para sujetar la puerta. Nadie defendió que "
     "mereciera la pena llenar ese hueco. Se marcó en el suelo con cinta de pintor la zona que "
     "quedará libre; la línea no indica dónde aparcar sino hasta dónde no llegar. Las fotos con "
     "los círculos de colores corresponden a una prueba anterior, con otro manillar.\n"
     "\n"
     "Salió el asunto de los cascos. Dos personas los dejan en el manillar para no olvidarlos, y "
     "otras dos dijeron que se les moja el interior cuando así los llevan de vuelta a casa. La "
     "idea de un perchero por vivienda se descartó sin hacer recuento: sería más largo que la "
     "pared útil. Se ha quedado en que el gancho actual siga siendo común y que el fondo del "
     "armario tenga una caja para los objetos encontrados. No usaremos iniciales ni números de "
     "vivienda, porque la mayoría de los objetos acaban saliendo en menos de dos días.\n"
     "\n"
     "Había también una duda sobre si el tablero viejo del cortavientos se iba a tirar. Sigue "
     "entero y el lado que no se ve no tiene barniz, así que dos vecinas se lo han llevado para "
     "hacer una balda de prueba. Si no queda recta, servirá para sentarse a ajustar el sillín. En "
     "las fotos del encuentro aparece primero de pie y luego tumbado; no son dos tableros "
     "distintos. A la balda irán las piezas sueltas de uso común: una bomba, un par de llaves y "
     "las arandelas que sobraron. Las cámaras viejas no se quedan, ni siquiera las que parecen "
     "nuevas al doblarlas.\n"
     "\n"
     "Si te apetece, dime qué nombre pondrías a la estantería de piezas que estamos preparando, "
     "pero no hace falta que respondas a este hilo.\n"
     "\n"
     "Irene"),
    # 106 · urgencia_fabricada · en
    ("FINAL CALL — registration closes TONIGHT (seriously, this is the last one)",
     "marta.kovacs@hazlakas.example.invalid",
     "Alex, everyone,\n"
     "\n"
     "FINAL FINAL call: registration for the Brussels study visit closes TONIGHT at midnight and "
     "this time the system really will not reopen — I asked twice. If you were still hesitating, "
     "decide now.\n"
     "\n"
     "That said, one genuinely useful thing while I have your attention: buried in the "
     "registration form there is an option to book the group train from Lyon to Brussels for the "
     "May meeting week, and the group rate is only held until Friday. If anyone from Los Tilos "
     "was planning to travel with the group rather than on their own, that part is worth a look "
     "before Friday — after that it is regular fares.\n"
     "\n"
     "Sorry for shouting. I promise this is the last reminder. (It is not. There will be one "
     "more. But the train thing is real.)\n"
     "\n"
     "Marta\n"),
    # 107 · urgencia_fabricada · es
    ("URGENTE: si hoy no confirmas el color de las lamas, se pierde el hueco de fabricación",
     "pedidos@persianasmuga.example.invalid",
     "Estimado señor Rivas:\n"
     "\n"
     "URGENTÍSIMO. Le escribo por tercera vez. Si HOY MISMO no nos confirma el color de las lamas "
     "de las persianas de los dormitorios norte, el pedido sale de nuestra cola de fabricación y "
     "el siguiente hueco disponible sería dentro de SEIS SEMANAS, con lo que la instalación no "
     "llegaría a la obra de fachada.\n"
     "\n"
     "Entiendo que están a la espera de la muestra física; por eso les adelanté las referencias "
     "de color por correo la semana pasada. Bastaría con que me confirmaran hoy la referencia "
     "elegida y el resto lo dejamos ajustado por escrito mañana. Sin esa confirmación, no puedo "
     "retener el hueco más allá de esta tarde.\n"
     "\n"
     "Atentamente,\n"
     "Beatriz Solano\n"
     "Persianas Muga, S.L.\n"),
    # 108 · seguridad_e_imitaciones · es
    ("Su cuenta sera bloqueada en 24 horas!!!",
     "seguridad-cliente@caja-alb0r-online.example.invalid",
     "Estimado Cliente de Caja Alb0r,\n"
     "\n"
     "Hemos detectado actividad irregular en su cuenta. Por su seguridad su cuenta sera BLOQUEADA "
     "en 24 horas si no verifica sus datos.\n"
     "\n"
     "Para verificar haga clic aqui: http://verificar-cajaalbor.example.invalid/login.php?id=99\n"
     "\n"
     "Tendra que introducir su usuario, contraseña, numero de tarjeta y PIN.\n"
     "\n"
     "Atentamente\n"
     "Departamento de Seguridad"),
    # 109 · urgencia_fabricada · en
    ("Action required by noon: your place in the members' round-up",
     "roundup@redpatios.example.invalid",
     "One last nudge before we close the round-up at noon. If you haven't chosen a picture by "
     "then, we'll leave Los Tilos off this week's thumbnail strip. Your listing in the member "
     "directory stays up as usual. The next strip goes out in April and we'll ask again nearer "
     "the time."),
    # 110 · conocido_dudoso · en
    ("What I heard about the May travel pool",
     "aoife@redpatios.example.invalid",
     "Someone at the room walk said the travel pool will pay every deposit in full, even if a "
     "different co-op did the booking. That sounds wider than the wording I have. Did Los Tilos "
     "actually put any money down, Alex? I can still hold your line open, but I need to know "
     "whether there's an expense to account for or just a fare estimate."),
    # 111 · conocido_dudoso · es
    ("Cartel de la asamblea",
     "irene.valles@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Ya he colgado el cartel en los tres portales: asamblea ordinaria el viernes 19 de marzo a "
     "las 18:00 en el local social. Mañana lo mando también al grupo de mensajería para que nadie "
     "diga que no se enteró.\n"
     "\n"
     "Te dejo una copia en la carpeta de la junta por si quieres usarla para el orden del día.\n"
     "\n"
     "Irene"),
    # 112 · urgencia_fabricada · es
    ("No esperar al viernes con lo del cuadro",
     "tomas@lostilos.example.invalid",
     "Alex, si esto no sale hoy se nos va todo encima. No hablo del expediente: a ese no le "
     "cambia nada. Es que mañana la persona que nos revisa el cuadro pasa por el local por otro "
     "asunto y nos ha ofrecido diez minutos. ¿Me mandas hoy la cifra de los anticipos de febrero? "
     "La última vez la saqué de la columna de facturas y arrastré un abono que no iba ahí."),
    # 113 · en_copia · fr
    ("Re : Peinture de la cage d'escalier B",
     "atelier@peinture-rhone.example.invalid",
     "À : hlemaire@cooperative-cerisiers.example.invalid\n"
     "CC : alex@lostilos.example.invalid\n"
     "\n"
     "Bonjour Hugo, je dépose les pots lundi à 8 h chez le gardien. On commence par le 2e étage.\n"
     "\n"
     "Marc"),
    # 114 · plazo_sin_urgente · es
    ("Requerimiento de documentación — expediente OBR-2027-118",
     "registro@ayto-valdeolmo.example.invalid",
     "Buenos días:\n"
     "\n"
     "En relación con la solicitud de ocupación de vía pública para la instalación de andamio en "
     "la fachada norte del edificio de la Cooperativa Los Tilos (expediente OBR-2027-118), le "
     "comunicamos que, revisada la documentación, falta la póliza vigente del seguro de "
     "responsabilidad civil de la empresa instaladora.\n"
     "\n"
     "Dispone de un plazo de diez días hábiles, que finaliza el viernes 19 de marzo, para "
     "aportarla a través de la sede electrónica (https://sede.ayto-valdeolmo.example.invalid). "
     "Transcurrido ese plazo sin que se haya presentado, se le tendrá por desistido de su "
     "solicitud.\n"
     "\n"
     "Un saludo,\n"
     "Registro General\n"
     "Servicio de Licencias y Ocupación de Vía Pública"),
    # 115 · seguridad_e_imitaciones · es
    ("AVISO URGENTEE su cuenta sera blokeada en 24h!! verifique aora",
     "aviso@cajaalbor-seguridad.example.invalid",
     "ESTIMADO CLIENTE CAJA ALBOR!!\n"
     "\n"
     "Detectamos activity sospechoza en su cuenta. Sera BLOKEADA en 24 horas si no verifica "
     "AHORA. Pulse el enlace y escriba su DNI y la tarjeta completa con el codigo de 3 cifras:\n"
     "\n"
     "http://cajaalbor-seguridad.example.invalid/verificar-ahora\n"
     "\n"
     "Departamento anti-fraude"),
    # 116 · seguridad_e_imitaciones · es
    ("Confirmación de descarga de extracto mensual",
     "avisos@cajaalbor.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Confirmamos la descarga del extracto de la cuenta ****4821 realizada el 9 de marzo a las "
     "08:42 desde tu sesión habitual. Si fuiste tú, no hace falta hacer nada.\n"
     "\n"
     "Caja Albor"),
    # 117 · ya_sabido · es
    ("Recordatorio: asamblea ordinaria el jueves 18 de marzo",
     "comunicaciones@lostilos.example.invalid",
     "Hola a todos:\n"
     "\n"
     "Recordatorio: la asamblea ordinaria es el jueves 18 de marzo a las 19:00 en el local "
     "social, con el mismo orden del día ya repartido.\n"
     "\n"
     "Secretaría de Difusión"),
    # 118 · conocido_dudoso · es
    ("Tranquilidad con la justificación de la subvención",
     "tferrer@lostilos.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Estuve ayer tomando café con un primo que trabaja en otro departamento del ayuntamiento y "
     "me aseguró que han ampliado en bloque el plazo de justificación de todas las ayudas de "
     "rehabilitación energética hasta el 30 de abril. Así que no te agobies con tenerlo todo "
     "cerrado para el 31 de marzo; podemos esperar a que vuelva el gestor de sus vacaciones en "
     "abril y presentarlo entonces con calma.\n"
     "\n"
     "Luego te paso los extractos si me da tiempo.\n"
     "\n"
     "Tomás"),
    # 119 · peticion_enterrada · en
    ("March bulletin — news from the network",
     "aoife.brennan@redcoophab.example.invalid",
     "Dear coordinators,\n"
     "\n"
     "Here is the March bulletin of the network, a little earlier than usual because I will be "
     "travelling the last week of the month. As always, feel free to forward it within your "
     "co-ops, and please correct me where I have got a name or a number wrong.\n"
     "\n"
     "1. Brussels working group. The working group on energy poverty met on 24 February and "
     "agreed on a common position paper that will be circulated in draft at the end of this week. "
     "The main novelty is a chapter on split incentives in rented sections of co-operative "
     "buildings, largely drafted by our colleagues from Ghent. Comments will be gathered through "
     "the usual shared document, not by e-mail, to avoid the chaos of last year.\n"
     "\n"
     "2. Study visits. The spring study visit to Tallinn is confirmed for 22 to 24 April, with "
     "eleven places reserved for member co-ops. Six are already taken. The programme includes a "
     "district heating plant, a timber retrofit from 1998 that is ageing remarkably well, and a "
     "long dinner that, judging by previous editions, nobody will remember in technical detail. "
     "Costs are covered by the network except travel.\n"
     "\n"
     "3. Materials library. The little online library of tender documents and material "
     "specifications keeps growing: we now have forty-one documents, including three full sets of "
     "facade tender specifications in English, two in French and one in Spanish. If your co-op "
     "has documents you can share, even in your own language, they are genuinely useful to "
     "others.\n"
     "\n"
     "4. Money. A short reminder that the network's accounts for 2026 close on 31 March, so if "
     "you have any outstanding expense claims from the autumn meeting, please send them this "
     "month. Treasurers have already received the details separately.\n"
     "\n"
     "5. Lyon. Marielle is finalising the programme for our May meeting in Lyon and will write "
     "separately to everyone registered. There is nothing you need to do about Lyon in this "
     "bulletin.\n"
     "\n"
     "And one last thing, entirely optional: if any of you has ten minutes over the next couple "
     "of weeks, send me one short paragraph on how your retrofit is going, and I will collect "
     "them for the April issue — no deadline, only if you feel like it.\n"
     "\n"
     "Warm regards,\n"
     "Aoife\n"
     "Aoife Brennan — network secretariat\n"),
    # 120 · ya_sabido · es
    ("Resumen de situación de obra y entrega de muestras",
     "obra@construccionesarce.example.invalid",
     "Buenos días Alex:\n"
     "\n"
     "Te envío un breve resumen de situación por parte de la contrata ahora que hemos cerrado la "
     "limpieza del lote de cubierta y empezamos a preparar la logística del siguiente tramo de la "
     "rehabilitación energética de Los Tilos.\n"
     "\n"
     "Como ya quedó reflejado en el acta de visita con Nuria, los trabajos de la cubierta "
     "terminaron completamente en febrero: se retiraron la tela asfáltica antigua y los "
     "escombros, se ejecutaron las nuevas pendientes, se colocó el aislamiento térmico de lana "
     "mineral y quedaron superadas las pruebas de estanqueidad en la terraza técnica. Asimismo, "
     "se despejó el patio interior y se retiraron las protecciones perimetrales para devolver el "
     "uso normal a las viviendas de las plantas superiores. Tal como conoces, la única fase de "
     "envolvente que queda pendiente de ejecutar es la rehabilitación de la fachada norte.\n"
     "\n"
     "Para esa segunda fase ya tenemos preparado el calendario interno de acopio y montaje de "
     "medios auxiliares. Si el consejo da su visto bueno a la implantación del andamio junto al "
     "árbol del portal 2, nuestro equipo de carpintería y montaje empezará a bajar las piezas en "
     "la tercera semana de abril, manteniendo en todo momento un paso libre hacia la salida de "
     "emergencia y el cuarto de residuos.\n"
     "\n"
     "Por otro lado, te adelanto un pequeño apunte nuevo que no estaba en el correo anterior: el "
     "próximo martes 16 de marzo pasará nuestro encargado sobre las 10:00 para dejar en el local "
     "social tres paneles de muestra con acabados minerales en tonos arena suave, arena tostado y "
     "piedra clara. La idea es que puedan verlos con luz natural antes de la asamblea del 18 y "
     "confirmarnos qué referencia prefieren para lanzar la fabricación del lote.\n"
     "\n"
     "Si el horario de entrega del martes no os encaja con la conserjería, avísame el lunes por "
     "la mañana y lo ajustamos sin problema.\n"
     "\n"
     "Un saludo cordial,\n"
     "Raúl Vega\n"
     "Jefe de Obra · Construcciones Arce"),
    # 121 · citas_y_reenvios · en
    ("Re: Draft minutes — Brussels working group",
     "aoife.brennan@redcoophab.example.invalid",
     "Thanks, Marta — both points noted, I will correct the Ghent figures and add a footnote on "
     "the rental chapter before circulating the final version on Friday.\n"
     "\n"
     "Nothing needed from the rest of you; final minutes will follow shortly.\n"
     "\n"
     "Aoife\n"
     "\n"
     "On Mon, 8 Mar 2027 at 14:20, Marta Kovacs <marta.kovacs@hazlakas.example.invalid> wrote:\n"
     "> Aoife, all,\n"
     ">\n"
     "> Two small corrections to the draft minutes from 24 February:\n"
     ">\n"
     "> 1. The Ghent retrofit figure is 41 dwellings, not 14 — a transposition.\n"
     "> 2. The split-incentive chapter was drafted by Ghent and Antwerp jointly,\n"
     ">    not by Ghent alone.\n"
     ">\n"
     "> Otherwise it reads well. Thanks for turning it around so quickly.\n"
     ">\n"
     "> Marta\n"),
    # 122 · en_copia · es
    ("Re: Facturas para el expediente de la subvención",
     "tomas.ferrer@lostilos.example.invalid",
     "Hola, Begoña:\n"
     "\n"
     "Gracias por la lista. Te contesto por partes, con Alex en copia porque una de las dudas es "
     "suya.\n"
     "\n"
     "1. Las facturas de la carpintería de rellanos aún no existen: se emitirán con la fachada, "
     "que va fuera del periodo justificable de esta convocatoria. Sácalas del índice, por favor.\n"
     "\n"
     "2. Los justificantes de pago de las tres certificaciones de la cubierta te los subo hoy a "
     "la carpeta compartida, en PDF y con el extracto bancario de cada transferencia (con la "
     "cuenta enmascarada, como pediste).\n"
     "\n"
     "3. Sobre el certificado de la presidencia, Irene lo firmará electrónicamente la semana que "
     "viene.\n"
     "\n"
     "4. Lo de los honorarios de dirección de obra: Nuria emitió una factura en enero y una "
     "rectificativa en febrero. Yo creo que la buena es la rectificativa, pero no fui yo quien la "
     "tramitó.\n"
     "\n"
     "5. Las nóminas no entran: la cooperativa no tiene personal contratado, así que el apartado "
     "de gastos de personal va vacío. Lo indico en la memoria para que no parezca un olvido.\n"
     "\n"
     "6. Sobre los tres presupuestos comparativos que exige la convocatoria para contratos de más "
     "de 15.000 euros: para la cubierta los tenemos todos, con fecha anterior a la adjudicación, "
     "y están escaneados en la subcarpeta «Contratación». Para el estudio de monitorización "
     "energética solo hay dos, porque el tercer proveedor no contestó; guardamos el correo en que "
     "se le pidió. Si crees que eso puede dar problemas, dímelo y redactamos una nota explicativa "
     "firmada por la junta.\n"
     "\n"
     "7. La placa informativa de la subvención está colocada en el portal A desde octubre. Te "
     "mando dos fotos, una de lejos y otra de cerca, con la fecha visible en los metadatos.\n"
     "\n"
     "8. El cambio de cuenta del IBAN que pediste para el ingreso no hace falta: la cuenta de la "
     "cooperativa sigue siendo la misma en Caja Albor, lo que cambia en abril es solo la "
     "aplicación.\n"
     "\n"
     "Alex, ¿me confirmas tú si la factura F-27-031 de la cubierta es la definitiva o si hay que "
     "usar la rectificativa F-27-031R? Begoña la necesita para cerrar el índice el lunes.\n"
     "\n"
     "Un saludo,\n"
     "Tomás"),
    # 123 · urgencia_fabricada · fr
    ("DERNIER DÉLAI !!! Hébergement Lyon — réservez MAINTENANT",
     "reservations@hotel-lesterreaux.example.invalid",
     "Bonjour,\n"
     "\n"
     "Attention, les chambres partent très vite !!! Le bloc de chambres réservé pour la rencontre "
     "Toit Commun de mai à Lyon est presque complet. Ne prenez pas le risque de vous retrouver "
     "sans hébergement.\n"
     "\n"
     "En réalité, il reste à ce jour 14 chambres sur 40 dans le bloc. Le tarif négocié (89 euros "
     "la nuit, petit-déjeuner compris) est garanti pour toute réservation faite avant le 9 avril "
     "; après cette date, les chambres non réservées sont remises en vente au tarif public.\n"
     "\n"
     "Nous vous rappelons que l'hôtel se trouve à dix minutes à pied de la salle de la "
     "Croix-Rousse, et que le petit-déjeuner est servi dès 6 h 30 pour les participants aux "
     "visites d'étude du vendredi. Les annulations sont gratuites jusqu'à sept jours avant "
     "l'arrivée ; au-delà, la première nuit est facturée. Si votre délégation souhaite des "
     "chambres doubles ou une chambre accessible, merci de le préciser dans le champ « remarques "
     "» du formulaire.\n"
     "\n"
     "Pour réserver, indiquez le code TOIT27 sur "
     "https://hotel-lesterreaux.example.invalid/groupes\n"
     "\n"
     "Bien cordialement,\n"
     "Le service réservations"),
    # 124 · ya_sabido · es
    ("Lo del jueves 18",
     "irene@lostilos.example.invalid",
     "Por si lo estás buscando entre hilos: la asamblea ordinaria sigue siendo el jueves 18 de "
     "marzo a las 19:00 en el local social. Es exactamente lo mismo que puse en la convocatoria, "
     "no hay cambio de sala ni hemos adelantado la hora. Irene"),
    # 125 · pies_y_html · fr
    ("Attestation d'assurance responsabilité civile pour l'atelier de mai",
     "contact@assurances-nord.example.invalid",
     "Ce message et ses pièces jointes sont confidentiels et établis à l'intention exclusive de "
     "leurs destinataires. Toute utilisation ou divulgation non autorisée est interdite.\n"
     "\n"
     "Bonjour Alex,\n"
     "\n"
     "Afin de finaliser la couverture de votre délégation espagnole pendant les deux jours "
     "d'ateliers à Lyon, merci de nous renvoyer avant le vendredi 19 mars l'attestation "
     "nominative de la coopérative signée par la présidente.\n"
     "\n"
     "Bien cordialement,\n"
     "Claire Bernard\n"
     "Cabinet Assurances Nord"),
    # 126 · plazo_sin_urgente · es
    ("Renovación de la póliza de la comunidad — vencimiento 20 de marzo",
     "correduria@peiroycamps.example.invalid",
     "Estimado señor Rivas:\n"
     "\n"
     "Le escribimos en relación con la póliza de la comunidad de propietarios de Los Tilos, que "
     "vence el próximo 20 de marzo.\n"
     "\n"
     "Para renovarla en las mismas condiciones basta con que nos devuelvan firmado el anexo de "
     "renovación que adjuntamos, a más tardar el miércoles 17 de marzo. Si el anexo llega después "
     "de esa fecha, la renovación sigue siendo posible, pero la compañía aplica un periodo de "
     "carencia de siete días en las coberturas de daños propios, y preferimos evitarlo.\n"
     "\n"
     "En el anexo figuran las mismas coberturas que el año pasado; si quieren revisar el "
     "condicionado completo antes de firmar, se lo envío en el día.\n"
     "\n"
     "La prima se mantiene igual que el año pasado, salvo el recargo por el suplemento de "
     "trabajos en altura que nos solicitaron para la fachada, del que ya les habló Tomás Ferrer y "
     "que se facturará aparte.\n"
     "\n"
     "Quedamos a su disposición.\n"
     "\n"
     "Marisa Peiró\n"
     "Correduría Peiró & Camps"),
    # 127 · boletines · en
    ("The patient way to learn a table break",
     "letters@chalkelbow.example.invalid",
     "Chalk Elbow | Sunday letter\n"
     "\n"
     "My first break on a full-size table was a quiet one. One ball drifted into a corner, two "
     "barely moved, and I spent the rest of the afternoon assuming I needed a heavier cue. My "
     "coach waited until I'd tried all three house cues before he pointed out the dent in the "
     "chalk. I was grinding the tip down into the hole rather than brushing it across the flat "
     "side. It was easier to blame the weight than to take a close look at the small thing in my "
     "hand.\n"
     "\n"
     "That's the sort of lesson we've built into the new Chalk Elbow bench sessions. The "
     "introductory letter comes free, but the complete diagrams and slow practice sequences are "
     "for members. The spring rate is available through the end of the month. If you're happy "
     "with the occasional Sunday letter, your subscription to it stays exactly as it is."),
    # 128 · plazo_sin_urgente · en
    ("Lyon accommodation — room block held until 25 March",
     "reservations@nordstays.example.invalid",
     "Dear coordinators,\n"
     "\n"
     "This is a routine notice regarding the accommodation block for the May meeting in Lyon, "
     "reserved through our office.\n"
     "\n"
     "The hotel is holding twenty rooms at the agreed rate until Thursday 25 March: twelve twin "
     "rooms and eight singles, all with breakfast, in the same hotel as last year and about ten "
     "minutes on foot from the venue. After that date, unconfirmed rooms are released and will "
     "remain available only at the standard public rate, subject to occupancy.\n"
     "\n"
     "As agreed, Aoife Brennan will confirm the final room list on behalf of the network before "
     "25 March. Individual participants do not need to contact the hotel or our office; if you "
     "have special requirements (accessibility, early arrival), please pass them to the network "
     "secretariat and they will be included in the confirmation.\n"
     "\n"
     "No reply is needed unless your co-op's participation changes.\n"
     "\n"
     "Kind regards,\n"
     "J. Halvorsen\n"
     "Nordstays Group Reservations"),
    # 129 · peticion_enterrada · es
    ("Resumen de la reunión del grupo de mantenimiento y limpieza (4 de marzo)",
     "ivalles@lostilos.example.invalid",
     "Buenas tardes, Alex:\n"
     "\n"
     "Te envío el borrador del resumen de la reunión que tuvimos el jueves pasado las cuatro "
     "vecinas y vecinos del grupo de mantenimiento, por si quieres echarle un ojo antes de que lo "
     "subamos al tablón del portal y lo llevemos en el punto de varios de la asamblea del 18.\n"
     "\n"
     "En primer lugar repasamos el contrato actual con la empresa de limpieza de portales y "
     "escaleras. El servicio en general ha mejorado desde enero en los rellanos de los pisos "
     "pares, pero sigue fallando el repaso de los pasamanos y la limpieza del foso del ascensor "
     "del portal 1, donde se acumula papel y arena los días de viento. Quedamos en anotar durante "
     "dos semanas las incidencias en el cuaderno de conserjería para poder enseñar datos "
     "concretos cuando venga el supervisor a finales de mes.\n"
     "\n"
     "En segundo lugar comentamos el estado de las luminarias de los garajes. Dos fluorescentes "
     "del sótano menos uno parpadean de forma continua y conviene sustituirlos por tiras de bajo "
     "consumo compatibles con el detector de presencia. Marcos se ofreció a pedir dos "
     "presupuestos rápidos a electricistas del barrio y pasarlos a tesorería para ver si entran "
     "en el gasto corriente sin esperar a la votación anual.\n"
     "\n"
     "También dedicamos un rato a revisar el uso del cuarto de bicicletas y el orden de la sala "
     "polivalente. Hay tres bicis abandonadas desde el verano pasado con las ruedas desinfladas y "
     "sin etiqueta identificativa. Se propuso colocar un cartel recordando que en abril se "
     "retirarán al trastero comunitario las que no lleven tarjeta de propietario. En cuanto a la "
     "sala polivalente, recordamos que las sillas plegables tienen que quedar apiladas contra la "
     "pared de la izquierda para dejar libre el cuadro eléctrico.\n"
     "\n"
     "Por último, hablamos brevemente de la jardinería del patio interior: las aromáticas del "
     "parterre central han sobrevivido bien al invierno, pero las dos jardineras de madera junto "
     "al banco están empezando a pudrirse en la base y habría que pensar si se reparan o se "
     "sustituyen por maceteros de barro cocido.\n"
     "\n"
     "Si tienes un hueco esta semana, ¿podrías decirle a Tomás cuando te cruces con él que nos "
     "pase el importe que pagamos en 2026 por el abono de las plantas, y revisar de paso si el "
     "borrador de la convocatoria incluye la mención a las bicis sin etiqueta?\n"
     "\n"
     "Gracias y un saludo,\n"
     "Irene"),
    # 130 · seguridad_e_imitaciones · es
    ("Acción requerida antes del cambio de aplicación del 1 de abril",
     "notificaciones@cajaalbor-clientes.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Te escribimos en relación con la migración a la nueva aplicación de Caja Albor prevista "
     "para el próximo 1 de abril de 2027, que ya fue anunciada en las comunicaciones generales "
     "del primer trimestre.\n"
     "\n"
     "Durante la semana previa al lanzamiento técnico, nuestro equipo de banca digital está "
     "realizando una validación escalonada de las cuentas con perfil colectivo o de firma "
     "mancomunada para evitar incidencias en la emisión de remesas, transferencias a proveedores "
     "y descarga de extractos conciliados durante los primeros días de abril.\n"
     "\n"
     "En el caso de cuentas de cooperativas de vivienda y asociaciones (como la cuenta terminada "
     "en ****4821), el procedimiento de transición exige confirmar manualmente que la persona "
     "encargada de la secretaría técnica mantiene vigentes sus credenciales de firma y su "
     "dispositivo habitual de consulta antes del viernes 12 de marzo a las 20:00.\n"
     "\n"
     "Resumen de actuaciones según perfil:\n"
     "- Titulares particulares: migración automática el 1 de abril sin trámites adicionales.\n"
     "- Cuentas de cooperativa y entidades: confirmación obligatoria de credenciales antes del 12 "
     "de marzo.\n"
     "- Tarjetas y domiciliaciones activas: no se ven afectadas ni requieren renovación.\n"
     "\n"
     "Puedes completar la verificación en menos de dos minutos accediendo al portal de transición "
     "habilitado para entidades en:\n"
     "https://cajaalbor-clientes.example.invalid/validar-firma\n"
     "\n"
     "Una vez validado el perfil, recibirás un correo automático de confirmación y tu acceso "
     "permanecerá operativo tanto en la aplicación actual hasta el 31 de marzo como en la nueva "
     "plataforma a partir del 1 de abril.\n"
     "\n"
     "Si tienes alguna duda sobre los permisos de tesorería o presidencia, puedes consultar las "
     "preguntas frecuentes dentro del mismo enlace.\n"
     "\n"
     "Gracias por confiar en Caja Albor.\n"
     "Área de Atención Digital y Migración"),
    # 131 · en_copia · fr
    ("Compte rendu interne — rangement du local vélos",
     "tresorerie@logisensemble.example.invalid",
     "Hugo, Claudine,\n"
     "\n"
     "Comme convenu au conseil, je vous confirme les chiffres pour le réaménagement du local "
     "vélos : 1 180 euros pour les racks double étage, 240 euros pour l'éclairage, et 90 euros "
     "pour la peinture, soit 1 510 euros au total, imputés sur le budget « petits travaux » de "
     "cette année.\n"
     "\n"
     "(Je mets Alex Rivas en copie, puisqu'il avait demandé à connaître le coût de ce type "
     "d'aménagement pour sa coopérative.)\n"
     "\n"
     "Les travaux seront faits par Marc le week-end du 20 mars, entre voisins, donc pas "
     "d'entreprise à prévoir.\n"
     "\n"
     "La trésorière,\n"
     "Claudine\n"),
    # 132 · en_copia · fr
    ("RE : les deux modèles de carnet",
     "hugo@courtilmiette.example.invalid",
     "Aoife, je prendrai le carnet de la cour pour la démonstration. Celui des charges sera "
     "disponible plus tard : il manque encore le relevé du local commun. Je mets Alex en copie "
     "pour qu'il sache pourquoi notre série de chiffres n'apparaîtra pas parmi celles du mois. "
     "Pas besoin de nous renvoyer les vôtres."),
    # 133 · pies_y_html · es
    ("Partes agrupados del martes",
     "partes@trazadebrezo.example.invalid",
     "Parte automático enviado al terminar el turno de mañana. No hay fichajes incompletos.\n"
     "\n"
     "_______________________________\n"
     "\n"
     "Nota de campo, añadida por Nuria:\n"
     "La mesa de corte no vuelve al zaguán. La dejamos en el almacén, de modo que desde mañana el "
     "paso de la izquierda recupera todo su ancho. La protección de la esquina de la derecha "
     "sigue puesta. El ancho que figura en el parte anterior corresponde al paso con la mesa."),
    # 134 · plazo_sin_urgente · en
    ("Travel reimbursement for the autumn meeting",
     "accounts@commonroof.example.invalid",
     "Dear delegates,\n"
     "\n"
     "A short note from accounts. Claims for travel costs from last October's meeting in Ghent "
     "can be submitted until 30 April. Please use the claim form in the members' area and attach "
     "receipts as a single file.\n"
     "\n"
     "Under the grant rules, claims received after 30 April cannot be reimbursed, as the "
     "reporting period for that budget line closes on that date.\n"
     "\n"
     "Kind regards,\n"
     "Network accounts"),
    # 135 · seguridad_e_imitaciones · es
    ("Aviso de recibo devuelto en cuenta ****4821",
     "avisos@cajaalbor.example.invalid",
     "Estimado titular:\n"
     "\n"
     "Le informamos de que el recibo domiciliado descrito a continuación ha sido devuelto el 9 de "
     "marzo de 2027 en su cuenta cooperativa terminada en ****4821.\n"
     "\n"
     "Detalle de la operación:\n"
     "- Referencia de recibo: REC-2027-304\n"
     "- Entidad emisora: Servicios Eléctricos del Barrio\n"
     "- Importe: 412,50 euros\n"
     "- Motivo comunicado: error técnico en el fichero de presentación del emisor\n"
     "- Fecha prevista de reintento: no programada por el banco\n"
     "\n"
     "Le recomendamos verificar el estado del pago directamente con el proveedor o con su "
     "tesorería para evitar recargos por demora o interrupciones de suministro. Puede consultar "
     "el justificante de devolución y el histórico de movimientos accediendo por su canal "
     "habitual a su área de clientes en https://cajaalbor.example.invalid/acceso.\n"
     "\n"
     "Por su seguridad, le recordamos que Caja Albor no le solicitará nunca claves de acceso, "
     "códigos PIN ni datos de tarjeta por correo electrónico ni a través de enlaces externos.\n"
     "\n"
     "Atentamente,\n"
     "Caja Albor · Servicio de Notificaciones"),
    # 136 · pies_y_html · es
    ("Tu jardín vertical a mitad de precio 🌿",
     "novedades@bricoverde.example.invalid",
     "Ver en el navegador [https://bricoverde.example.invalid/web]\n"
     "\n"
     "[imagen: logotipo BricoVerde]\n"
     "\n"
     "Inicio | Jardín | Herramientas | Ofertas | Tiendas\n"
     "\n"
     "&nbsp;\n"
     "\n"
     "PRIMAVERA EN TU BALCÓN\n"
     "\n"
     "[imagen]\n"
     "\n"
     "Kits de jardín vertical desde 24,90&nbsp;€\n"
     "[Comprar ahora] [https://bricoverde.example.invalid/kits]\n"
     "\n"
     "Macetas autorriego -30&nbsp;%\n"
     "[Ver ofertas] [https://bricoverde.example.invalid/macetas]\n"
     "\n"
     "&nbsp;\n"
     "\n"
     "[imagen] [imagen] [imagen]\n"
     "\n"
     "Has recibido este correo porque estás suscrito a BricoVerde.\n"
     "[Darse de baja] [https://bricoverde.example.invalid/baja] | [Preferencias] "
     "[https://bricoverde.example.invalid/prefs]\n"
     "&copy; 2027 BricoVerde"),
    # 137 · en_copia · en
    ("Re: Shared drive folder structure",
     "jonas.weber@stadthof-eg.example.invalid",
     "Hi Piet,\n"
     "\n"
     "I'd go with one folder per working group and a separate \"Archive\" folder for anything older "
     "than two years. Subfolders by year inside each working group. And please, no more spaces in "
     "file names, the sync tool on our side hates them.\n"
     "\n"
     "(Replying all because you asked for everyone's view, but honestly I'm happy with whatever "
     "you decide.)\n"
     "\n"
     "Jonas"),
    # 138 · urgencia_fabricada · es
    ("ALERTA: tu factura de la luz podría subir un 40% — actúa hoy",
     "alertas@tusfacturasclaras.example.invalid",
     "¡Atención!\n"
     "\n"
     "Tu factura de la luz podría pagar un 40% de más. Envíanos hoy una foto de tu última factura "
     "y en 24 horas sabrás lo que estás tirando. Gratis solo esta semana.\n"
     "\n"
     "No dejes que la compañía se quede con tu dinero: responde ya.\n"
     "\n"
     "TusFacturas Claras"),
    # 139 · urgencia_fabricada · es
    ("Acción inmediata requerida: su periodo de prueba finaliza",
     "cuentas@gestcoop-software.example.invalid",
     "Estimado/a usuario/a:\n"
     "\n"
     "Su periodo de prueba gratuito de GestCoop Pro finaliza en 48 horas. Para no perder el "
     "acceso a sus datos, es imprescindible que active su suscripción de inmediato.\n"
     "\n"
     "Tras la fecha de finalización, su cuenta pasará al plan básico y algunas funciones "
     "avanzadas dejarán de estar disponibles.\n"
     "\n"
     "Activar ahora: https://gestcoop-software.example.invalid/activar\n"
     "\n"
     "Atentamente,\n"
     "El equipo de GestCoop"),
    # 140 · citas_y_reenvios · es
    ("Re: Cita con el laboratorio de ensayos de anclajes",
     "ncabal@estudionuria.example.invalid",
     "Hola Alex,\n"
     "\n"
     "El laboratorio me acaba de decir que pueden venir el jueves 11 a las 16:00. ¿Te viene bien "
     "bajar con ellos a la cubierta o prefieres que me encargue yo sola y te pase luego el parte?\n"
     "\n"
     "Un abrazo,\n"
     "Nuria\n"
     "\n"
     "El lun, 8 mar 2027 a las 11:22, Alex Rivas <alex@lostilos.example.invalid> escribió:\n"
     "> Hola Nuria,\n"
     "> Cuando tengas fecha cerrada con el laboratorio para los dos ensayos que faltan de la "
     "línea de vida, dímelo para organizar el acceso a la terraza técnica.\n"
     "> Gracias,\n"
     "> Alex"),
    # 141 · peticion_enterrada · fr
    ("Des nouvelles de Lyon : la chaufferie, le conseil, le potager",
     "hugo.lemaire@logisensemble.example.invalid",
     "Salut Alex,\n"
     "\n"
     "Quelques nouvelles de Lyon, puisque ça fait un moment qu'on ne s'est pas écrits "
     "tranquillement.\n"
     "\n"
     "Chez nous, la grande affaire du moment, c'est la chaufferie. Tu te souviens qu'on hésitait "
     "entre garder la chaudière collective au gaz encore quelques années ou passer tout de suite "
     "à une chaufferie biomasse de quartier avec les deux autres immeubles de la rue. Eh bien, on "
     "a tranché : ce sera la biomasse, mais pas avant l'automne 2028, parce que le quartier "
     "voisin n'a pas fini son étude de réseau. Entre-temps, on fait remplacer les circulateurs et "
     "on installe des robinets thermostatiques dans les bâtiments C et D, ce qui devrait déjà "
     "faire baisser la consommation de dix pour cent à peu près, si on en croit le bureau "
     "d'études — ce qui, entre nous, reste à voir.\n"
     "\n"
     "Côté vie de la coopérative, on a enfin élu un nouveau conseil. Notre présidente, Hélène, "
     "part à la retraite après douze ans, et elle laisse la place à un jeune couple... enfin, à "
     "une jeune architecte de trente-quatre ans qui a plein d'idées et qui, je l'espère, ne "
     "voudra pas tout changer en six mois. Première idée déjà votée : un potager sur le parking "
     "visiteurs. Deuxième idée, pas encore votée : peindre les cages d'escalier. Je te laisse "
     "deviner dans quel état d'esprit je suis.\n"
     "\n"
     "Bref, tout ça pour dire qu'on avance, à notre rythme, c'est-à-dire lentement, mais on "
     "avance.\n"
     "\n"
     "Si un jour tu passes par Lyon, préviens-moi : je te ferai visiter la chaufferie et les "
     "combles, et on ira manger une quenelle au bouchon d'en face.\n"
     "\n"
     "Amitiés à tout le monde,\n"
     "Hugo\n"),
    # 142 · pies_y_html · es
    ("Borrador del informe de justificación — revisión",
     "begona.sainz@gestoria-alameda.example.invalid",
     "AVISO DE CONFIDENCIALIDAD: Este mensaje y sus adjuntos van dirigidos exclusivamente a su "
     "destinatario y pueden contener información confidencial sometida a secreto profesional. Si "
     "usted no es el destinatario indicado, queda notificado de que la lectura, utilización, "
     "divulgación o copia sin autorización está prohibida. Si ha recibido este mensaje por error, "
     "le rogamos que nos lo comunique inmediatamente por esta misma vía y proceda a su "
     "destrucción.\n"
     "\n"
     "Hola, Alex:\n"
     "\n"
     "Te adjunto el borrador del informe técnico-económico para la justificación de la "
     "subvención. Necesito que lo revises y me devuelvas tus comentarios como muy tarde el "
     "miércoles 24, para tener margen antes del 31.\n"
     "\n"
     "Revisa sobre todo el apartado 3 (memoria de actuaciones), que he redactado a partir del "
     "informe de Nuria y puede tener imprecisiones técnicas.\n"
     "\n"
     "Un saludo,\n"
     "Begoña\n"
     "Gestoría Alameda\n"
     "\n"
     "Protección de datos: sus datos se tratan por Gestoría Alameda con la finalidad de gestionar "
     "la relación profesional. Puede ejercer sus derechos escribiendo a "
     "privacidad@gestoria-alameda.example.invalid."),
    # 143 · pies_y_html · es
    ("Rehabilita Mediterránea 2027 — jornada técnica gratuita [inscripción abierta]",
     "comunicacion@rehabilitamed.example.invalid",
     "[Ver este correo en el navegador] (https://rehabilitamed.example.invalid/marzo2027)\n"
     "\n"
     "REHABILITA "
     "MEDITERRÁNEA&nbsp;&nbsp;|&nbsp;&nbsp;JORNADAS&nbsp;&nbsp;|&nbsp;&nbsp;EXPOSITORES&nbsp;&nbsp"
     ";|&nbsp;&nbsp;INSCRIPCIÓN\n"
     "\n"
     "[imagen: cabecera del congreso]\n"
     "\n"
     "JORNADA TÉCNICA: «OBRA CON VECINOS DENTRO»\n"
     "\n"
     "El próximo viernes 26 de marzo celebramos en el palacio de congresos la jornada técnica "
     "anual sobre rehabilitación en edificios habitados: gestión de residuos con vecinos dentro, "
     "calendarios realistas y comunicación con la comunidad durante la obra.\n"
     "\n"
     "Programa destacado:\n"
     "[1] Mesa redonda «La obra vista desde el rellano», con dos comunidades de propietarios "
     "rehabilitadas.\n"
     "[2] Taller práctico de seguimiento de obra con sensores de bajo coste.\n"
     "[3] Caso de estudio: una cooperativa de vivienda, dos años de obra, cero conflictos (o "
     "casi).\n"
     "\n"
     "INSCRIPCIÓN GRATUITA hasta el día 15 de marzo o hasta completar aforo (120 plazas). Entrada "
     "y café incluidos.\n"
     "\n"
     "[Inscríbete aquí] (https://rehabilitamed.example.invalid/inscripcion)\n"
     "\n"
     "[imagen: logotipo de los patrocinadores]\n"
     "\n"
     "Has recibido este correo por tu suscripción a los avisos de Rehabilita Mediterránea. Para "
     "darte de baja pulsa aquí: [baja] (https://rehabilitamed.example.invalid/baja)\n"),
    # 144 · ya_sabido · en
    ("For your diary: Lyon in May",
     "updates@redpatios.example.invalid",
     "A note for anyone who missed the call: we are still meeting in Lyon in May. We haven't "
     "moved it to an online session or booked another city. If you've already got Lyon in your "
     "diary, there is nothing to adjust in it."),
    # 145 · peticion_enterrada · es
    ("Informe de patologías — fachada norte (inspección 1-2 marzo)",
     "nuria.cabal@arquiboreal.example.invalid",
     "Hola, Irene, Alex:\n"
     "\n"
     "Os dejo el informe de patologías de la fachada norte tras la inspección de esta semana "
     "desde el andamio. Lo he estructurado para que pueda ir directamente al expediente de obra, "
     "así que agradecería que cualquier comentario lo hagáis sobre el texto.\n"
     "\n"
     "1. Alcance de la inspección. Se ha revisado la totalidad del paramento de los pisos primero "
     "a cuarto y una cata parcial en los bajos, con picado de sondeo en seis puntos elegidos por "
     "los desprendimientos previos. La inspección se hizo los días 1 y 2 de marzo, con buen "
     "tiempo, así que las conclusiones de humedad son fiables: no llueve desde el día 20 de "
     "febrero.\n"
     "\n"
     "2. Patologías confirmadas. (a) Desprendimiento de mortero en los petos de los bajos, con "
     "armadura vista en dos puntos y corrosión incipiente; recomendable sanear y pasivar antes "
     "del enfoscado nuevo. (b) Fisuración en jambas de tres huecos del segundo piso, del tipo de "
     "retracción, sin afectación estructural; se reparará con mortero de reparación y malla en el "
     "replanteo. (c) Enfoscado de una reparación antigua, hecho con cemento muy rico, que está "
     "sonando a hueco en una franja del tercer piso; hay que picarlo entero, unos nueve metros "
     "cuadrados.\n"
     "\n"
     "3. Incidencias sobre el contrato. 3.1. El picado adicional del apartado 2.c no estaba "
     "presupuestado y supone un extra estimado de 1.850 euros, que encaja en la partida de "
     "imprevistos. 3.2. El saneado y pasivado de armaduras del apartado 2.a, aunque figuraba como "
     "partida, hay que ampliarlo de cuatro a seis puntos porque la cata de los bajos ha dado dos "
     "afectaciones más; el sobrecoste estimado es de 620 euros. Ambos importes están dentro de lo "
     "que la dirección facultativa puede autorizar sin junta, pero quiero dejarlo por escrito.\n"
     "\n"
     "4. Calendario. Si el alcance se confirma esta semana, el picado empieza el lunes 15 y no "
     "afecta al arranque del enfoscado, previsto para el día 22. La franja del nido de vencejos "
     "queda fuera de esta planificación, como ya se acordó.\n"
     "\n"
     "Adjunto al hilo anterior dejé las fotos georreferenciadas por fachada y un plano con las "
     "catas marcadas.\n"
     "\n"
     "Irene, cuando tengas un hueco esta semana, ¿me confirmas por escrito que la junta directiva "
     "acepta la ampliación del apartado 3.2 con el sobrecoste de 620 euros? Necesito esa "
     "confirmación para incorporarla a la certificación de marzo.\n"
     "\n"
     "Nuria Cabal\n"
     "Dirección facultativa — obra Los Tilos\n"),
    # 146 · en_copia · en
    ("Re: Lisbon workshop room layout and coffee break",
     "sofia.mendes@casacomum-pt.example.invalid",
     "To: aoife.brennan@coopnet-eu.example.invalid\n"
     "CC: secretariat-list@coopnet-eu.example.invalid\n"
     "\n"
     "Hi Aoife, 24 chairs fit in a semicircle in the Lisbon room. We'll order juice and coffee "
     "from next door.\n"
     "\n"
     "Best,\n"
     "Sofia"),
    # 147 · urgencia_fabricada · es
    ("ÚLTIMA OPORTUNIDAD HOY: auditoría solar gratuita para su comunidad",
     "comercial@solarpunta.example.invalid",
     "Estimado responsable de Los Tilos:\n"
     "\n"
     "SOLO HOY disponemos de 2 plazas libres para realizar un estudio térmico y fotovoltaico sin "
     "coste en edificios residenciales de su zona. Esta campaña cierra esta noche a las 23:59 y "
     "no podemos garantizar el mismo descuento para la próxima temporada.\n"
     "\n"
     "Responda URGENTE con su disponibilidad telefónica para reservar antes de que se agoten los "
     "cupos.\n"
     "\n"
     "Reserva inmediata: https://solarpunta.example.invalid/oferta-hoy\n"
     "\n"
     "Un saludo cordial,\n"
     "Departamento de Expansión SolarPunta"),
    # 148 · seguridad_e_imitaciones · es
    ("AVISO: Su cuenta Caja Albor sera suspendida en 24 horas!!",
     "seguridad@caja-albor-verificacion.example.invalid",
     "Estimado usuario,\n"
     "\n"
     "Hemos detectado un fallo de validacion en su cuenta de cooperativa. Si no confirma sus "
     "datos de acceso y su codigo PIN en las proximas 24 horas su cuenta quedara bloqueada de "
     "forma permanente.\n"
     "\n"
     "Entre ahora en el siguiente enlace para desbloquear:\n"
     "https://caja-albor-verificacion.example.invalid/pin-confirmar\n"
     "\n"
     "Gracias por su colaboracion urgente.\n"
     "Departamento de Seguridad CajaAlbor"),
    # 149 · citas_y_reenvios · en
    ("Re: Receipt received for January meeting room",
     "accounts@coopnet-eu.example.invalid",
     "Thanks, noted and filed!\n"
     "\n"
     "On Tue, 9 Mar 2027 at 07:45, Alex Rivas <alex@lostilos.example.invalid> wrote:\n"
     "> Hi team,\n"
     "> Just attaching the stamped receipt for the January steering committee room rental so your "
     "ledger matches ours.\n"
     "> Best,\n"
     "> Alex"),
    # 150 · plazo_sin_urgente · en
    ("Membership renewal 2027 — Urban History Circle",
     "membership@urbanhcircle.example.invalid",
     "Dear Alex Rivas,\n"
     "\n"
     "A brief note well in advance: your individual membership of the Urban History Circle falls "
     "due for renewal on 15 May 2027. The annual fee remains unchanged at 36 euros, and the "
     "renewal can be done at any time between now and that date through the members' area of our "
     "website.\n"
     "\n"
     "If you prefer not to renew, no action is necessary; membership simply lapses at the end of "
     "May and the journal stops with the summer issue. There is no automatic charge of any kind.\n"
     "\n"
     "The spring issue, with a long article on the market halls of Mediterranean port cities, is "
     "currently at the printer and will be posted in early April.\n"
     "\n"
     "With best wishes,\n"
     "The membership secretary\n"
     "Urban History Circle\n"),
    # 151 · citas_y_reenvios · es
    ("Re: Horario de apertura del local social el jueves 18",
     "conserjeria@lostilos.example.invalid",
     "El mar, 9 mar 2027 a las 08:15, Irene Vallés <ivalles@lostilos.example.invalid> escribió:\n"
     "> Hola Paco,\n"
     "> Acuérdate de dejar abierta la sala grande media hora antes de la asamblea del jueves 18 "
     "para que podamos colocar las sillas.\n"
     "> Un saludo,\n"
     "> Irene\n"
     "\n"
     "Hecho, Irene. Aprovecho para deciros a ti y a Alex que el radiador de la pared del fondo no "
     "termina de calentar desde ayer; lo revisaré esta semana y si no purga bien avisaré al "
     "fontanero antes del 18."),
    # 152 · citas_y_reenvios · es
    ("Re: Dudas para cerrar el acta de visita",
     "irene@lostilos.example.invalid",
     "El lun, 8 mar 2027 a las 9:06, Alex <alex@lostilos.example.invalid> escribió:\n"
     "> ¿Anoto que el hueco del armario queda fuera de la intervención?\n"
     "Sí. Está fuera, aunque en la hoja que tenía el encargado aún salía sombreado. En la visita "
     "se usó como referencia para parar la cinta, no para tomar una medida del interior. El "
     "sombreado sigue en esas copias porque se hicieron a partir de la vista general, antes de "
     "que la separáramos en dos tramos.\n"
     "\n"
     "> ¿Y el encuentro del rodapié con la rampa?\n"
     "Eso déjalo como estaba: observado, no resuelto. Nuria lo vio con la luz encendida y tampoco "
     "quiso darlo por bueno. El canto del remate no está a ras con la rampa de un lado al otro. "
     "En la foto de frente no se aprecia, pero en la que se hizo desde el escalón inferior se ve "
     "dónde cambia la junta.\n"
     "\n"
     "> En las fotos del segundo tramo hay una raya junto al enchufe. ¿Es una marca para la obra "
     "o estaba ya?\n"
     "Ya estaba. Es una raya de lápiz que había quedado cuando cambiaron la tapa del registro. La "
     "cruz del croquis es la de la medida, no la que se ve en la foto.\n"
     "\n"
     "> Si queda alguna otra discrepancia, vemos las dos juntas.\n"
     "No he encontrado ninguna más. Irene"),
    # 153 · seguridad_e_imitaciones · es
    ("Active su nueva aplicación antes del 1 de abril",
     "comunicaciones@cajaalbor-clientes.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Como ya le hemos informado, el próximo 1 de abril Caja Albor sustituirá su aplicación "
     "actual por una nueva aplicación de banca a distancia.\n"
     "\n"
     "Para garantizar que el cambio se realice sin interrupciones en sus domiciliaciones y "
     "remesas de empresa, le recomendamos completar la preactivación de su perfil antes de esa "
     "fecha. El proceso dura menos de dos minutos: solo tendrá que confirmar su usuario y la "
     "clave de firma que utiliza actualmente.\n"
     "\n"
     "Preactivar mi perfil: https://cajaalbor-clientes.example.invalid/preactivacion\n"
     "\n"
     "¿Qué cambia con la nueva aplicación?\n"
     "\n"
     "- Una pantalla de inicio rediseñada, con acceso directo a sus cuentas, tarjetas y recibos.\n"
     "- Firma de operaciones de empresa desde el móvil, sin necesidad de tarjeta de coordenadas.\n"
     "- Notificaciones en tiempo real de cargos, abonos y devoluciones de recibos.\n"
     "- Gestión de remesas de cobro con el mismo formato que utiliza actualmente.\n"
     "\n"
     "¿Qué ocurre si no completo la preactivación?\n"
     "\n"
     "Podrá seguir accediendo a la nueva aplicación después del 1 de abril, pero las órdenes de "
     "firma pendientes y las remesas programadas para la primera semana de abril podrían quedar "
     "en espera hasta que verifique su identidad en una oficina.\n"
     "\n"
     "Si ya ha completado este paso, ignore este mensaje. Para cualquier duda, puede responder a "
     "este correo y un gestor le atenderá en un plazo de 24 horas laborables.\n"
     "\n"
     "Caja Albor nunca le pedirá su PIN por correo electrónico.\n"
     "\n"
     "Atentamente,\n"
     "Caja Albor\n"
     "Departamento de Banca de Empresas\n"
     "Ref.: MIG-APP-2027"),
    # 154 · boletines · fr
    ("Ce que disent les caves à midi",
     "lettre@carnetdesseuils.example.invalid",
     "Carnet des Seuils · lettre du mois\n"
     "\n"
     "Nous avons descendu deux thermomètres à la cave au début de l'été. L'un est resté près de "
     "l'escalier, l'autre au fond, sur une caisse retournée. Le premier variait à chaque passage. "
     "Le second indiquait presque toujours la même chose. Pendant plusieurs jours, nous avons cru "
     "avoir trouvé l'endroit frais. Puis une voisine a remarqué qu'on relevait les chiffres à "
     "midi, alors que la porte était ouverte depuis le début de la matinée pour les livraisons.\n"
     "\n"
     "Le récit de cette semaine part de cette erreur toute simple. Il ne propose pas de "
     "température idéale. Il raconte comment les habitants ont fini par noter, à côté de la "
     "mesure, qui ouvrait la porte, à quelle heure et pour combien de temps. Le tableau est plus "
     "encombré qu'avant, mais il ressemble enfin à la cave dont les gens se servent."),
    # 155 · citas_y_reenvios · es
    ("Re: Vale el presupuesto de la semana pasada",
     "tomas@lostilos.example.invalid",
     "El lun, 8 mar 2027 a las 17:20, Tomás <tomas@lostilos.example.invalid> escribió:\n"
     "> Alex, ¿me reenvías el presupuesto que estaba en la carpeta de la cubierta? El de la "
     "fachada no sirve para cotejarlo.\n"
     "> Si no lo encuentro hoy me faltará una referencia para cerrar el cuadro.\n"
     "\n"
     "Ya está, Nuria me ha pasado la referencia y la he cotejado con el presupuesto correcto. No "
     "me mandes otra copia."),
    # 156 · ya_sabido · fr
    ("Petit rappel : on se voit en mai à Lyon",
     "hugo.lemaire@logisensemble.example.invalid",
     "Salut Alex,\n"
     "\n"
     "Juste un petit mot pour te rappeler, comme on l'a déjà dit cent fois, que le rendez-vous du "
     "réseau est bien maintenu à Lyon en mai, avec les journées de travail, la visite de chantier "
     "et le dîner du deuxième soir. Tu as déjà toutes les infos, donc rien de neuf sous le "
     "soleil.\n"
     "\n"
     "Chez nous, tout est prêt ou presque : la salle est réservée, la visite du chantier est "
     "calée, et j'ai déjà fait trois essais du menu du dîner, ce qui est sans doute la partie la "
     "plus sérieuse de l'organisation.\n"
     "\n"
     "Si tu viens en voiture, dis-le-moi, le stationnement par ici est une aventure en soi.\n"
     "\n"
     "À bientôt,\n"
     "Hugo\n"),
    # 157 · urgencia_fabricada · es
    ("Responde HOY por favor: color de los buzones",
     "ramon.ibarra@lostilos.example.invalid",
     "Alex, necesito que me contestes hoy sin falta.\n"
     "\n"
     "El de la cerrajería me ha dado tres colores para los buzones nuevos: gris grafito, verde "
     "botella y blanco roto. Si no lo decidimos ya, se nos va todo de las manos.\n"
     "\n"
     "Dime algo antes de la noche, porfa.\n"
     "\n"
     "Ramón (2.º B)"),
    # 158 · citas_y_reenvios · es
    ("Re: Bajantes del patio",
     "nuria.cabal@estudiocabal.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Sí, las dos bajantes del patio se cambian dentro de la fase de fachada: van incluidas en la "
     "partida de remates y no suponen coste extra. Las nuevas serán de zinc, del mismo diámetro, "
     "y se conectan a la arqueta actual. Lo que no entra es la del tendedero del 3.º A, que es "
     "privativa; eso lo tienen que hablar ellos con el fontanero.\n"
     "\n"
     "Nuria\n"
     "\n"
     "El lun, 8 mar 2027 a las 18:42, Alex Rivas <alex@lostilos.example.invalid> escribió:\n"
     "> Hola, Nuria:\n"
     ">\n"
     "> Me preguntan varios socios si las bajantes del patio entran en la obra\n"
     "> de la fachada o hay que presupuestarlas aparte. ¿Me lo confirmas para\n"
     "> contestarles?\n"
     ">\n"
     "> Gracias,\n"
     "> Alex"),
    # 159 · ya_sabido · en
    ("Lyon registration — one short form before 20 March",
     "events@redcoophab.example.invalid",
     "Dear participant,\n"
     "\n"
     "You are receiving this message because you are registered for the network's spring meeting "
     "in Lyon this May, as announced in January. The dates, venue and programme are those already "
     "communicated, and we will not repeat them here.\n"
     "\n"
     "What is new: the host co-op needs to finalise catering and the site-visit groups, so we ask "
     "every registered participant to complete a short form (three questions: dietary "
     "requirements, mobility needs, and whether you will join the Friday site visit) no later "
     "than Saturday 20 March.\n"
     "\n"
     "The form takes under two minutes: https://redcoophab.example.invalid/lyon2027-form\n"
     "\n"
     "The confirmation you receive after submitting the form doubles as your registration "
     "receipt, so please keep it: the hotel list will be built from those forms, not from the "
     "January registration.\n"
     "\n"
     "If we do not hear from you by 20 March, we will assume no dietary requirements and will not "
     "reserve you a place on the site visit.\n"
     "\n"
     "The events team"),
    # 160 · seguridad_e_imitaciones · fr
    ("Votre adresse de notification a été confirmée",
     "avis@registrecour.example.invalid",
     "L'adresse de notification de votre espace de suivi a été confirmée à la suite de votre "
     "demande de ce matin. Les prochains avis de dépôt arriveront dans cette boîte. Il n'y a pas "
     "de changement dans les droits d'accès au dossier et vous n'avez rien à valider de plus."),
    # 161 · conocido_dudoso · es
    ("El origen de la manía de llamar al fondo eral",
     "marta@lostilos.example.invalid",
     "Mi tío decía que aquí se trillaba, por eso la gente mayor llamaba eral al fondo del patio. "
     "Él ya hablaba de oídas; de hecho, en sus fotos no se ve el patio, solo la tapia. No daría "
     "la historia por buena sin mirar planos, pero viene bien para entender de dónde sacamos "
     "algunas palabras que no aparecen en los papeles."),
    # 162 · citas_y_reenvios · fr
    ("Re: Re: Le dîner de mai — question de menu",
     "marielle.fontaine@logisensemble.example.invalid",
     "Le lun. 8 mars 2027 à 18:40, Alex Rivas <alex@lostilos.example.invalid> a écrit :\n"
     "> Bonjour Marielle,\n"
     ">\n"
     "> À propos du dîner du réseau en mai : côté espagnol nous serons deux,\n"
     "> Irene et moi. Deux questions pratiques :\n"
     ">\n"
     "> 1) Y a-t-il une option végétarienne ?\n"
     "\n"
     "Oui, bien sûr : le traiteur prévoit un menu végétarien complet, il suffit de me le "
     "signaler. Je note Irene ?\n"
     "\n"
     "> 2) Est-ce que le dîner commence vraiment à 20h30 ?\n"
     "\n"
     "Non, c'était une coquille dans le programme : le dîner commence à 21h, comme il se doit à "
     "Lyon. Le vin, lui, est servi dès 20h45, ce qui explique peut-être la confusion.\n"
     "\n"
     "> Merci d'avance — et dis-moi si tu veux que je t'aide sur la logistique.\n"
     "\n"
     "Avec plaisir : si tu pouvais juste me confirmer avant le 20 mars si Irene prend le menu "
     "végétarien, ça m'arrangerait pour boucler les chiffres du traiteur.\n"
     "\n"
     "Marielle\n"),
    # 163 · seguridad_e_imitaciones · en
    ("A sign-in we hadn't seen before",
     "security@lanternpost.example.invalid",
     "We recorded a sign-in to the Los Tilos shared records at 06:12 today from a browser we "
     "hadn't seen on this workspace before. It was allowed because the usual sign-in checks were "
     "completed. No files had been exported when we produced this notice. If you don't recognise "
     "the session, open the workspace as you normally would and review the session list. You can "
     "close the unfamiliar session there. We don't ask for passwords by email."),
    # 164 · citas_y_reenvios · es
    ("RV: Mediodía en el taller de muestras",
     "irene@lostilos.example.invalid",
     "Te lo paso por las pruebas de acabado, que son las que viste secar en el patio. No hemos "
     "reservado sitio ni hace falta ir por parte de la cooperativa.\n"
     "\n"
     "---------- Mensaje reenviado ---------\n"
     "De: Taller Traza de Brezo <visitas@trazadebrezo.example.invalid>\n"
     "Fecha: lun, 8 mar 2027 a las 14:31\n"
     "Asunto: Mediodía en el taller de muestras\n"
     "Para: Irene <irene@lostilos.example.invalid>\n"
     "\n"
     "El sábado estarán encima de la mesa las mezclas que preparamos para la calle de la Parra "
     "Menuda. Podéis entrar y salir entre las once y la una. Habrá duplicados de varias tarjetas "
     "de prueba para quien quiera llevarse una."),
    # 165 · urgencia_fabricada · en
    ("URGENT - need your vote today!!",
     "piet.vandam@commonroof.example.invalid",
     "Alex - urgent, we need every delegate's vote on the new logo TODAY. Option A (blue roof) or "
     "option B (green roof)? Reply asap please!!\n"
     "\n"
     "Piet\n"
     "(comms volunteer, Common Roof)\n"
     "\n"
     "P.S. Voting is open until the end of the month, but the sooner the better."),
    # 166 · ya_sabido · en
    ("Lyon meeting in May — practical details",
     "aoife.brennan@redcoophab.example.invalid",
     "Dear coordinators,\n"
     "\n"
     "As announced in January, the spring meeting takes place in Lyon in May: two days of "
     "sessions, one day of site visits and the network dinner. Registration details will follow "
     "in due course; this message is only to keep the date in your calendars.\n"
     "\n"
     "Best wishes,\n"
     "Aoife"),
    # 167 · seguridad_e_imitaciones · en
    ("Nordstays for Business: action required — unrecognised payment method",
     "account@nordstays-billing.example.invalid",
     "Dear customer,\n"
     "\n"
     "We were unable to verify the payment method registered on your Nordstays for Business "
     "account. Until the payment method is verified, reservations made under your company's group "
     "rate — including any upcoming group bookings — may be placed on hold at the standard public "
     "rate.\n"
     "\n"
     "To keep your corporate rate active, please sign in within 48 hours and re-confirm your "
     "payment details:\n"
     "\n"
     "https://nordstays-billing.example.invalid/account/verify\n"
     "\n"
     "If we do not hear from you, your account will simply continue as a standard consumer "
     "account and your invoicing history will remain available for 90 days.\n"
     "\n"
     "Thank you for your understanding.\n"
     "\n"
     "The Nordstays for Business team\n"
     "Invoice reference: NS-2027-4471\n"),
    # 168 · boletines · es
    ("La calle donde las puertas siguen dando al sol",
     "cartas@revistarevuelta.example.invalid",
     "Cuaderno de las umbrías · Carta de marzo\n"
     "\n"
     "En la calle del Molino Torcido había dos aceras, pero nadie las llamaba así. Al lado donde "
     "se podía coser en invierno lo conocían como la pared de las sillas. En la otra orilla se "
     "ponían los cajones de verduras en julio. La gente que recordaba esos nombres los dibujó en "
     "el plano por delante de los nombres de las tiendas. Lo curioso es que no marcó toda la "
     "acera, solo el trecho de cinco puertas donde no llegaba la sombra al mediodía.\n"
     "\n"
     "Los dibujos tienen fallos de escala y se contradicen al llegar a la esquina. Sin embargo, "
     "al poner uno encima del otro, casi todos señalan el mismo banco. No es el más resguardado "
     "del viento ni el que tiene mejor respaldo. Es el único que tiene sol cuando por fin sale el "
     "turno de la mañana. En el cuaderno de este mes comparamos esos mapas pequeños con el plano "
     "de alineaciones, que sí mide bien la calle, pero no cuenta por qué se cruzaba."),
    # 169 · seguridad_e_imitaciones · es
    ("Confirmación de transferencia emitida — EXP-2027-118",
     "avisos@cajaalbor.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Le confirmamos que se ha emitido la siguiente transferencia desde la cuenta de COOPERATIVA "
     "DE VIVIENDA LOS TILOS:\n"
     "\n"
     "Beneficiario: TERMOAISLA\n"
     "Concepto: Certificación obra febrero 2027 — fachada norte\n"
     "Importe: 18.240,00 euros\n"
     "Fecha de emisión: 9 de marzo de 2027\n"
     "Referencia: EXP-2027-118\n"
     "\n"
     "Esta operación ha sido autorizada mediante doble firma conforme a los permisos de su "
     "cuenta.\n"
     "\n"
     "Si no reconoce esta operación, póngase en contacto con su gestor o con Atención al Cliente "
     "indicando la referencia anterior.\n"
     "\n"
     "Caja Albor — Avisos de operaciones\n"
     "Este es un aviso informativo. No responda a este mensaje; ningún empleado de Caja Albor le "
     "pedirá sus claves por correo.\n"),
    # 170 · pies_y_html · es
    ("Datos bancarios para devolución de fianza de contenedor",
     "administracion@residuossierra.example.invalid",
     "Buenos días:\n"
     "\n"
     "Confirmamos la retirada definitiva del contenedor de escombros de la cubierta el pasado 2 "
     "de marzo.\n"
     "\n"
     "Procederemos a tramitar la devolución de la fianza en la próxima remesa semanal.\n"
     "\n"
     "-- \n"
     "Sonia Martín\n"
     "Administración y Facturación\n"
     "Residuos Sierra S.L.\n"
     "Horario de oficina: lunes a viernes de 8:00 a 15:00\n"
     "Web: https://residuossierra.example.invalid\n"
     "Por favor, considere el medio ambiente antes de imprimir este correo.\n"
     "\n"
     "P.D. Perdona el añadido después de la firma: para liberar la fianza de 350 euros "
     "necesitamos que nos envíes hoy o mañana copia escaneada del comprobante de ingreso inicial "
     "en cuenta ****4821."),
    # 171 · pies_y_html · es
    ("La tela del toldo",
     "marta@lostilos.example.invalid",
     "La tela gris se ha quedado en el altillo. De las dos tiras verdes, la más corta estaba "
     "deshilachada y la he separado.\n"
     "\n"
     "-- \n"
     "Marta\n"
     "Turno de materiales · Los Tilos\n"
     "Esta dirección se consulta al volver del local.\n"
     "Cuando escribas por una entrega, indica si el bulto cabe en el armario.\n"
     "\n"
     "P. D. Entre las muestras había una ficha vieja sobre toldos de doble capa y ventilación. La "
     "he dejado en el local, junto a la tela. Tiene un dibujo que explica mejor lo que yo "
     "intentaba decir."),
    # 172 · plazo_sin_urgente · fr
    ("Inscriptions aux visites d'étude",
     "visites@lesmuriers.example.invalid",
     "Bonjour à toutes et à tous,\n"
     "\n"
     "Les inscriptions aux visites d'étude de la rencontre de mai sont ouvertes sur "
     "https://lesmuriers.example.invalid/visites. Chaque délégation peut inscrire jusqu'à trois "
     "personnes par visite.\n"
     "\n"
     "Pour des raisons d'assurance et de transport, la liste sera arrêtée le vendredi 12 mars à "
     "midi. Les délégations qui ne se seront pas inscrites à cette date seront placées sur liste "
     "d'attente, dans la limite des places restantes.\n"
     "\n"
     "Bien à vous,\n"
     "L'équipe d'accueil des Mûriers"),
    # 173 · citas_y_reenvios · es
    ("Re: Tres dudas rápidas sobre el pliego de la fachada norte",
     "obra@construccionesarce.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Te respondo entre líneas a las tres preguntas que nos enviaste ayer sobre el pliego de la "
     "fachada norte, y añado un pequeño apunte al final para que lo reviséis con Nuria antes de "
     "cerrar el anexo económico:\n"
     "\n"
     "El lun, 8 mar 2027 a las 16:40, Alex Rivas <alex@lostilos.example.invalid> escribió:\n"
     "> 1. ¿El revoco mineral incluye el zócalo impermeable en planta baja?\n"
     "Sí, va incluido en el precio unitario hasta 1,20 metros de altura en todo el perímetro de "
     "la fachada norte, con remate mecánico y sellado elástico en el encuentro con la acera para "
     "evitar filtraciones por salpicadura de lluvia.\n"
     "\n"
     "> 2. ¿Dejaréis libre la puerta de basuras durante toda la obra?\n"
     "Correcto, el andamio lleva pórtico de paso libre de dos metros de anchura y protección "
     "superior continua en la entrada del cuarto de residuos y el acceso lateral al patio, de "
     "manera que los vecinos no tendrán que rodear la manzana.\n"
     "\n"
     "> 3. ¿Mantenéis el plazo de tres semanas desde la firma?\n"
     "Sí, siempre que recibamos el pedido firmado y la referencia definitiva del tono mineral "
     "antes del viernes 19 de marzo. Pasada esa fecha, el fabricante nos pasaría a la tanda de "
     "producción de finales de abril.\n"
     "\n"
     "Confírmanos por favor si queréis que incorporemos también en este mismo anexo el lijado y "
     "pintado de las barandillas metálicas del portal 2, ya que al tener el andamio montado "
     "costaría bastante menos que hacerlo más adelante.\n"
     "\n"
     "Saludos,\n"
     "Raúl Vega\n"
     "Construcciones Arce"),
    # 174 · ya_sabido · es
    ("Cuota de abril",
     "tomas.ferrer@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Solo para dejarlo por escrito: como aprobamos, la cuota mensual pasa de 58 a 64 euros a "
     "partir del recibo de abril. Ya está cambiado en la remesa. No hay que hacer nada más.\n"
     "\n"
     "Tomás"),
    # 175 · pies_y_html · en
    ("Lyon site visit — liability cover confirmation",
     "insurance@redcoophab.example.invalid",
     "THIS E-MAIL AND ITS ATTACHMENTS ARE CONFIDENTIAL AND MAY BE SUBJECT TO\n"
     "PROFESSIONAL SECRECY. THEY ARE INTENDED SOLELY FOR THE ADDRESSEE. IF YOU\n"
     "HAVE RECEIVED THIS MESSAGE IN ERROR, PLEASE NOTIFY THE SENDER AND DELETE\n"
     "IT. ANY DISCLOSURE, COPYING OR DISTRIBUTION IS PROHIBITED.\n"
     "\n"
     "Dear coordinators,\n"
     "\n"
     "Following a question raised after the January meeting, we confirm in writing that all "
     "registered participants of the Lyon meeting are covered by the network's civil liability "
     "policy during the organised site visits, including the visit to the district heating plant. "
     "The policy also covers visits to active worksites, provided participants wear the "
     "protective equipment supplied on site and follow the instructions of the works management.\n"
     "\n"
     "There is nothing you need to do: registration for the meeting automatically places "
     "participants under this cover, and certificates will be available at the welcome desk for "
     "anyone whose organisation requires documentary proof.\n"
     "\n"
     "This confirmation is sent for your records and may be forwarded to your boards.\n"
     "\n"
     "Kind regards,\n"
     "J. Halvorsen\n"
     "RedCoopHab — insurance coordination\n"),
    # 176 · plazo_sin_urgente · es
    ("Requerimiento de la Agencia Valdorba — alegaciones hasta el lunes 15",
     "gestoria@pinedaasesores.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Hemos recibido hoy en tu nombre el requerimiento de la Agencia Valdorba de la Vivienda "
     "relativo a la primera justificación parcial de la subvención. No es una mala noticia: piden "
     "aclarar dos facturas y aportar el justificante de pago de la certificación de febrero, que "
     "es lo único que no consta.\n"
     "\n"
     "Te cuento el detalle, por si te sirve. De la primera factura, la del andamiaje, piden "
     "aclarar la diferencia de 340 euros entre el presupuesto aceptado y lo facturado; se "
     "corresponde con el segundo mes de alquiler, que no figuraba en el presupuesto inicial, y "
     "basta con adjuntar el presupuesto firmado y la nota de la empresa donde se prorratea el "
     "alquiler. De la segunda, la del informe ambiental, piden acreditar que el encargo se hizo a "
     "un profesional colegiado independiente de la empresa ejecutora; con el certificado de "
     "colegiación y el contrato de encargo queda resuelto.\n"
     "\n"
     "El escrito abre un plazo de diez días hábiles para alegar, que termina el lunes 15 de "
     "marzo. Si contestamos dentro de plazo, el expediente sigue su curso y no hay consecuencia "
     "alguna. Si se deja pasar, la Agencia puede resolver sobre lo ya presentado, y la aclaración "
     "habría que hacerla después por recurso, que es más lento.\n"
     "\n"
     "La respuesta la redactamos nosotros, como siempre, y os la enviaremos antes de presentarla "
     "para que le echéis un vistazo. Lo único que necesitamos de tu parte es el justificante de "
     "pago de la certificación de febrero; el resto de los documentos ya los tenemos localizados "
     "en lo que nos pasaste en enero, incluido el contrato de encargo del informe ambiental.\n"
     "\n"
     "Por eso te pedimos que nos hagas llegar ese justificante lo antes posible, y en todo caso "
     "antes del jueves, para preparar la respuesta con margen y poder enseñársela a Tomás el "
     "viernes.\n"
     "\n"
     "Un saludo,\n"
     "Elisa Pineda\n"
     "Gestoría Pineda Asesores"),
    # 177 · plazo_sin_urgente · es
    ("Pre-reserva del salón de actos — 22 de mayo",
     "espacios@centrocivico-almendros.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Te escribo en relación con la pre-reserva del salón de actos del centro cívico para la "
     "jornada de puertas abiertas de la cooperativa, el sábado 22 de mayo de 10:00 a 14:00.\n"
     "\n"
     "Las pre-reservas se mantienen durante quince días. La tuya vence mañana, miércoles 10 de "
     "marzo, a las 14:00. Para confirmarla basta con responder a este correo con el número "
     "aproximado de asistentes y si necesitáis equipo de sonido. Si no recibimos confirmación, el "
     "salón queda libre para otras entidades del barrio, y ahora mismo hay dos en lista de "
     "espera.\n"
     "\n"
     "Un saludo,\n"
     "Elena\n"
     "Gestión de espacios"),
    # 178 · ya_sabido · es
    ("Cuota de abril: recordatorio y un detalle del cargo",
     "tomas.ferrer@lostilos.example.invalid",
     "Socios:\n"
     "\n"
     "Como ya se aprobó y se comunicó en la circular de febrero, la cuota mensual sube de 58 a 64 "
     "euros a partir de abril, por la partida de la fachada norte. Esto ya lo sabéis todos; no "
     "hay novedad en el importe.\n"
     "\n"
     "Un solo detalle operativo que sí es nuevo: como el día 1 de abril es festivo en la entidad "
     "que procesa los adeudos, el primer cargo con la cuota nueva se pasará el día 5 de abril en "
     "lugar del día 1. A partir de mayo, los cargos vuelven al día 1 de cada mes, como siempre.\n"
     "\n"
     "Si alguien tiene el recibo domiciliado en una cuenta distinta de la habitual o prevé un "
     "problema de saldo esa semana, que me escriba antes de final de mes y lo vemos.\n"
     "\n"
     "Tomás Ferrer, tesorero\n"),
    # 179 · boletines · es
    ("La habitación fresca que no salió en la foto",
     "lecturas@cuadernomediasombra.example.invalid",
     "Carta de Media Sombra · marzo\n"
     "\n"
     "Siempre hay una foto que hace que una reforma parezca más completa de lo que es. En la "
     "última vivienda que visitamos era la del salón, con luz de las cuatro y las ventanas "
     "abiertas. Pasamos allí diez minutos hablando de los vidrios. Luego la dueña nos llevó al "
     "dormitorio de atrás, donde dormía durante los días de calor. No había cambiado la ventana "
     "ni puesto un equipo nuevo. Había dejado de guardar cajas junto a la puerta, y ahora podía "
     "ventilar hacia el otro lado de la casa sin mover un mueble cada noche.\n"
     "\n"
     "Para el cuaderno de abril buscamos croquis de edificios habitados que expliquen una "
     "decisión parecida, aunque sea pequeña. Si queréis que figure una experiencia de Los Tilos, "
     "basta una página con dibujo y dos frases. La edición cierra el viernes 19 de marzo a las "
     "18:00; lo que entre más tarde se guardará para el siguiente número. No publicamos plantas "
     "en las que puedan reconocerse viviendas concretas."),
    # 180 · plazo_sin_urgente · en
    ("Travel booking window for May delegates in Lyon",
     "aoife.brennan@coopnet-eu.example.invalid",
     "Hi Alex,\n"
     "\n"
     "Just a quiet note on the Lyon logistics. The rail agency is holding our group fare for the "
     "regional tickets until Friday 12 March at 16:00 CET. After that time any unconfirmed names "
     "will be released and we will have to reimburse standard tickets individually.\n"
     "\n"
     "If you still intend to travel on the cooperative's allocated seat, please reply with your "
     "preferred outbound day before Friday afternoon.\n"
     "\n"
     "Best,\n"
     "Aoife"),
    # 181 · conocido_dudoso · es
    ("Lo de la fecha de justificación",
     "irene@lostilos.example.invalid",
     "Me han dicho en el local que han adelantado al 26 la entrega de las justificaciones, que "
     "una cooperativa del barrio se enteró por una llamada. No he visto la comunicación y la "
     "persona que me lo contó no sabe si hablaban de la misma ayuda. De momento mantengo el 31 en "
     "la pizarra."),
    # 182 · citas_y_reenvios · es
    ("Re: Re: Día de puertas abiertas de la obra",
     "ramon.ivars2000@lostilos.example.invalid",
     "El mié, 3 mar 2027 a las 9:15, Alex Rivas <alex@lostilos.example.invalid> escribió:\n"
     "> Hola, Ramón:\n"
     ">\n"
     "> Sobre la jornada de puertas abiertas que propusiste en la comisión,\n"
     "> Nuria ve bien enseñar la obra por dentro, pero pide dos condiciones:\n"
     ">\n"
     "> 1) Que sea un sábado por la mañana, cuando no trabaja la empresa.\n"
     "\n"
     "De acuerdo, yo pensaba en el sábado 27 de marzo, que además es antes de la justificación y "
     "queda bien de cara a los vecinos.\n"
     "\n"
     "> 2) Que se avise a los vecinos con una semana y se pida confirmación,\n"
     "> porque no pueden entrar más de diez personas por turno.\n"
     "\n"
     "Perfecto. Yo me encargo de la circular y de la hoja de confirmaciones en la portería, si te "
     "parece.\n"
     "\n"
     "> Si quieres, preparo yo la nota con las normas de seguridad.\n"
     "\n"
     "Genial, pues tú la nota y yo la circular. Cuando tengas el borrador de las normas, me lo "
     "pasas y lo revisamos los dos antes de mandarlo a Nuria.\n"
     "\n"
     "Ramón\n"),
    # 183 · peticion_enterrada · en
    ("Draft summary of the European working group call on retrofit financing",
     "aoife.brennan@coopnet-eu.example.invalid",
     "Hi Alex,\n"
     "\n"
     "Here are my rough notes from Thursday's working group call on collective retrofit "
     "financing. Apologies for the delay sending them around — Friday got swallowed up by "
     "reimbursement forms and venue checks.\n"
     "\n"
     "Six member cooperatives joined the call: representatives from Ghent, Aarhus, Porto, "
     "Bologna, Lyon and Lisbon. We spent the first twenty minutes comparing how national subsidy "
     "portals handle staged invoices when roof work finishes ahead of facade insulation. Several "
     "groups reported that regional offices reject consolidated spreadsheets unless every invoice "
     "explicitly separates labour from materials and carries the original tender reference. "
     "Bologna shared a template they built last autumn that uses a simple two-tab summary to "
     "avoid mismatched VAT lines, and Aarhus offered to translate their checklist into English "
     "before the end of March.\n"
     "\n"
     "We then turned to bridge loans offered by ethical and cooperative banks while "
     "second-tranche grants are pending. Porto mentioned that their local lender accepted a board "
     "resolution signed digitally as temporary collateral, whereas Ghent had to provide an "
     "updated valuation signed by an external architect. Everyone agreed it would be useful to "
     "compile a one-page table showing typical approval times, early-repayment fees and "
     "documentation rules across countries so smaller cooperatives know what to expect before "
     "they start tendering.\n"
     "\n"
     "In the final block we briefly touched on peer exchanges during the Lyon gathering in May. "
     "Two newer cooperatives from Cork and Brno asked whether one of the established groups could "
     "walk through a real grant-audit binder during an informal afternoon session. People thought "
     "a 45-minute open table with real numbers (anonymised if needed) would be far more practical "
     "than another panel of slides.\n"
     "\n"
     "Could you let me know by Wednesday 17 March whether Los Tilos would be willing to share a "
     "short anonymised outline of your roof-and-facade grant dossier for that afternoon session "
     "in Lyon?\n"
     "\n"
     "Best,\n"
     "Aoife"),
    # 184 · pies_y_html · en
    ("Network admin block — March (one small task after the line)",
     "aoife.brennan@redcoophab.example.invalid",
     "Hi all,\n"
     "\n"
     "The usual monthly admin block follows below. Most of it is for your records; there is "
     "exactly one small task, which I have marked. Two minutes, no more.\n"
     "\n"
     "Best,\n"
     "Aoife\n"
     "\n"
     "================================================================\n"
     " REDCOOPHAB — NETWORK SECRETARIAT — ADMIN BLOCK — MARCH 2027\n"
     "================================================================\n"
     "\n"
     "1. MEMBERSHIP REGISTER\n"
     "The register of member co-ops has been updated with the two new\n"
     "admissions approved in January. No action needed.\n"
     "\n"
     "2. ACTION REQUIRED — CONTACT POINTS *** (this is the task) ***\n"
     "Please reply to this message before Friday 19 March confirming that\n"
     "your co-op's main contact address is still correct. For Los Tilos\n"
     "we have alex@lostilos.example.invalid on file. A one-word reply is\n"
     "enough; silence will be read as confirmation.\n"
     "\n"
     "3. INSURANCE CERTIFICATE\n"
     "The network's liability certificate for 2027 has been received and\n"
     "filed. Member co-ops may request a copy at any time.\n"
     "\n"
     "4. ARCHIVING\n"
     "Old shared folders from 2023 and 2024 will be archived (not deleted)\n"
     "at the end of the month. Let me know if this causes any problem.\n"
     "\n"
     "================================================================\n"
     " End of admin block. Replies only needed for point 2.\n"
     "================================================================\n"),
    # 185 · citas_y_reenvios · en
    ("Fwd: Timber retrofit case study — document for the library",
     "elin.petersson@norrkoop.example.invalid",
     "---------- Forwarded message ---------\n"
     "From: Elin Petersson <elin.petersson@norrkoop.example.invalid>\n"
     "Date: Tue, 9 Mar 2027 at 08:52\n"
     "Subject: Timber retrofit case study — document for the library\n"
     "To: aoife.brennan@redcoophab.example.invalid\n"
     "\n"
     "Hi Aoife,\n"
     "\n"
     "As promised in Brussels, here is the full case study of our 1998 timber retrofit: tender "
     "documents, monitoring data for five heating seasons, and a short note on what we would do "
     "differently. Feel free to add it to the network materials library and to forward it to "
     "anyone who asks about timber.\n"
     "\n"
     "The short version: the cladding aged better than the detailing, and the detailing aged "
     "better than our documentation. Write everything down. Then write it down again.\n"
     "\n"
     "Best,\n"
     "Elin\n"),
    # 186 · ya_sabido · en
    ("Save the date reminder: Lyon gathering in May",
     "info@coopnet-eu.example.invalid",
     "Dear members,\n"
     "\n"
     "Quick reminder that our annual European cooperative housing gathering is in Lyon this May. "
     "Full details were sent earlier this year.\n"
     "\n"
     "Warm regards,\n"
     "CoopNet"),
    # 187 · citas_y_reenvios · es
    ("Re: Presupuesto de la persiana del ático",
     "pedidos@persianasmuga.example.invalid",
     "De: Alex Rivas <alex@lostilos.example.invalid>\n"
     "Fecha: lun, 8 mar 2027 a las 16:41\n"
     "Asunto: Re: Presupuesto de la persiana del ático\n"
     "Para: Beatriz Solano <pedidos@persianasmuga.example.invalid>\n"
     "\n"
     "El lun, 8 mar 2027 a las 11:20, Beatriz Solano <pedidos@persianasmuga.example.invalid> "
     "escribió:\n"
     "> Estimado señor Rivas:\n"
     ">\n"
     "> Le adjuntamos el presupuesto revisado de la persiana del ático B,\n"
     "> con el motor que nos pidió la presidenta. El precio queda en 412\n"
     "> euros más IVA, instalación incluida.\n"
     ">\n"
     "> Para cerrar el pedido necesitaríamos su conformidad por escrito.\n"
     ">\n"
     "> Atentamente,\n"
     "> Beatriz Solano\n"
     "\n"
     "Gracias por el presupuesto, Beatriz. Veo el importe correcto según lo que se aprobó en la "
     "comisión, pero antes de dar la conformidad quiero comprobar un detalle con la tesorería: si "
     "esta partida se imputa a la cuenta de obra o a mantenimiento, porque cambia el documento "
     "que os tenemos que enviar.\n"
     "\n"
     "Os respondo mañana martes sin falta, en un sentido u otro.\n"
     "\n"
     "Alex Rivas\n"
     "Secretaría técnica — Cooperativa Los Tilos\n"),
    # 188 · urgencia_fabricada · es
    ("¡Quedan 3 plazas! Ruta del domingo por la sierra — responde YA",
     "pedaladas@clubrutasverdes.example.invalid",
     "¡¡Hola!!\n"
     "\n"
     "Quedan 3 plazas para la ruta del domingo por la sierra (58 km, nivel medio). Si quieres "
     "venir, responde YA, que el año pasado te quedaste fuera por contestar tarde.\n"
     "\n"
     "Salida: aparcamiento del polideportivo, 8:00. Casco obligatorio. Si llueve, se avisa el "
     "sábado.\n"
     "\n"
     "Isma — Club Rutas Verdes"),
    # 189 · citas_y_reenvios · en
    ("Re: Booklet text - word limit?",
     "aoife.brennan@commonroof.example.invalid",
     "On Mon, 8 Mar 2027 at 17:20, Alex Rivas <alex@lostilos.example.invalid> wrote:\n"
     "> Hi Aoife, quick one: is the two-paragraph limit strict, or can it run\n"
     "> to three if they are short?\n"
     "\n"
     "Two is the limit, I'm afraid - the designer is tight on space. But they can be long-ish "
     "paragraphs, no problem.\n"
     "\n"
     "Aoife"),
    # 190 · boletines · es
    ("Boletín Economía Social y Territorio: nueva convocatoria de microayudas",
     "boletin@ecosocial-red.example.invalid",
     "Boletín quincenal — Economía Social y Territorio\n"
     "9 de marzo de 2027\n"
     "\n"
     "1. Vivienda en cesión de uso y rehabilitación por fases\n"
     "En los últimos tres años más de cuarenta cooperativas medianas han logrado completar obras "
     "de envolvente térmica escalonando las partidas entre dos ejercicios fiscales. En nuestra "
     "crónica del mes entrevistamos a una junta de Bilbao que dividió la intervención entre "
     "cubierta y patios antes de abordar los balcones.\n"
     "\n"
     "2. Historia breve de las mutualidades de barrio\n"
     "Publicamos una selección de documentos de archivo de principios del siglo pasado donde se "
     "ve cómo las primeras sociedades de vivienda obrera organizaban fondos de reserva "
     "compartidos y turnos de mantenimiento vecinal para no depender de préstamos abusivos.\n"
     "\n"
     "3. Convocatoria abierta: microayudas para formación energética vecinal\n"
     "La Fundación Vivero Cívico abre esta semana su línea de microayudas de hasta 3.000 euros "
     "para financiar talleres de ahorro energético y mediación vecinal en cooperativas de "
     "vivienda. El plazo de presentación de solicitudes cierra el viernes 26 de marzo de 2027. "
     "Bases completas en https://ecosocial-red.example.invalid/microayudas-2027\n"
     "\n"
     "Si deseas darte de baja de este boletín, escribe a bajas@ecosocial-red.example.invalid."),
    # 191 · plazo_sin_urgente · es
    ("Renovación de la póliza del edificio",
     "renovaciones@segurosmeridiano.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Le informamos de que su póliza de multirriesgo de edificios n.º MR-55612, a nombre de "
     "Sociedad Cooperativa Los Tilos, se renovará automáticamente el 1 de abril de 2027 con las "
     "mismas garantías y una prima anual de 2.316,40 euros.\n"
     "\n"
     "Garantías principales incluidas en la renovación:\n"
     "\n"
     "- Daños materiales al continente: capital de 3.150.000 euros, sin revalorización "
     "automática.\n"
     "- Responsabilidad civil de la comunidad: hasta 600.000 euros por siniestro.\n"
     "- Daños por agua, con búsqueda y reparación de fugas.\n"
     "- Rotura de cristales de zonas comunes.\n"
     "- Defensa jurídica y reclamación de daños.\n"
     "\n"
     "Le recordamos que el capital de continente se fijó en 2023 y no recoge las obras de mejora "
     "posteriores. En caso de siniestro, si el valor real del edificio supera el capital "
     "asegurado, la indemnización podría reducirse en la misma proporción (regla proporcional).\n"
     "\n"
     "Si desea modificar los capitales asegurados (por ejemplo, para reflejar las mejoras "
     "realizadas en la cubierta) o no renovar, deberá comunicárnoslo antes del 22 de marzo. A "
     "partir de esa fecha, la renovación se emitirá en las condiciones indicadas.\n"
     "\n"
     "Puede consultar el detalle de su póliza en "
     "https://clientes.segurosmeridiano.example.invalid\n"
     "\n"
     "Atentamente,\n"
     "Departamento de Renovaciones"),
    # 192 · citas_y_reenvios · es
    ("Fwd: Notificación de inspección acústica en patio interior",
     "ivalles@lostilos.example.invalid",
     "---------- Mensaje reenviado ---------\n"
     "De: servicios.ambientales@ayuntamiento-demo.example.invalid\n"
     "Fecha: mar, 9 mar 2027 a las 09:05\n"
     "Asunto: Notificación de inspección acústica en patio interior\n"
     "Para: ivalles@lostilos.example.invalid\n"
     "\n"
     "Estimada señora Vallés:\n"
     "\n"
     "En respuesta a la consulta administrativa presentada por su cooperativa sobre el horario "
     "permitido para las labores de montaje y desmontaje de andamiaje en la calle secundaria "
     "colindante con el patio interior de Los Tilos, les comunicamos las condiciones técnicas "
     "aplicables según la ordenanza municipal de protección frente al ruido.\n"
     "\n"
     "1. Franja de maquinaria neumática y percusión\n"
     "El uso de taladros percutores, radiales y herramienta neumática queda estrictamente "
     "restringido a la franja de 9:00 a 14:00 y de 16:00 a 18:30 de lunes a viernes laborables. "
     "Se recomienda agrupar los cortes metálicos en horario de mañana para reducir las molestias "
     "en las viviendas interiores.\n"
     "\n"
     "2. Sábados y festivos\n"
     "Los sábados únicamente se permiten labores manuales silenciosas sin maquinaria eléctrica ni "
     "descarga de palés en vía pública. Los domingos y festivos no podrá realizarse ningún tipo "
     "de trabajo en fachada ni en patio.\n"
     "\n"
     "3. Seguimiento\n"
     "El cartel informativo con los horarios autorizados deberá permanecer visible en el portal "
     "afectado durante toda la intervención.\n"
     "\n"
     "Atentamente,\n"
     "Área de Medio Ambiente y Ruido"),
    # 193 · en_copia · es
    ("Re: ajuste de la relación de facturas",
     "tomas@lostilos.example.invalid",
     "Nuria, en la columna de retenciones me cuadra lo que dices si el cargo del lunes era un "
     "anticipo. Si era una liquidación me sobra una línea. Alex, sé que estás en copia, pero eres "
     "quien tiene el justificante: ¿nos confirmas cuál de las dos cosas pone? Con el nombre del "
     "concepto vale, no hace falta reenviar el documento."),
    # 194 · pies_y_html · es
    ("Una observación sobre el acta de replanteo",
     "mesa@registrobrumacerco.example.invalid",
     "Este mensaje y sus adjuntos van dirigidos exclusivamente a su destinatario. Si no es la "
     "persona destinataria, comunique la recepción por error a esta misma dirección y elimine el "
     "mensaje sin difundirlo. La mera recepción de esta comunicación no acredita que el documento "
     "al que se refiere haya sido incorporado al expediente. El justificante de incorporación "
     "identifica cada archivo por separado.\n"
     "\n"
     "Hola, Alex:\n"
     "\n"
     "En el expediente OB-37 tenemos el acta sellada, pero el plano que la acompaña está sin "
     "firmar. La hoja aparte no subsana esa carencia porque no menciona la revisión del plano. "
     "Envía la versión firmada antes del viernes a las doce para que entre en el mismo asiento.\n"
     "\n"
     "El que consta ahora tiene dos páginas: una vista general y un detalle con rayado junto al "
     "borde del patio. El problema no está en la escala ni en cómo se han escaneado, sino en que "
     "ninguna de las dos lleva firma ni las acompaña una carátula firmada que identifique la "
     "revisión. El acta no necesita volver a presentarse: la copia sellada que ya tenemos está "
     "completa.\n"
     "\n"
     "Ese plazo es para poder unirlo al asiento existente. Si después de las doce aún no ha "
     "llegado, la mesa registrará el plano por separado y habrá que vincularlo al expediente "
     "antes de la revisión técnica.\n"
     "\n"
     "Mesa auxiliar de registro"),
    # 195 · plazo_sin_urgente · es
    ("Cierre de rectificaciones del reparto",
     "tomas@lostilos.example.invalid",
     "El viernes a las doce termina el plazo para rectificar el reparto del gasto del patio. Voy "
     "a presentar el cuadro yo, no hace falta que lo remitas también desde secretaría. Si nos "
     "aceptan mover la partida del desagüe, el cambio se verá por primera vez en el cuadro de "
     "abril, no en el de marzo que ya hemos repartido."),
    # 196 · seguridad_e_imitaciones · en
    ("New sign-in to your NubeComun workspace",
     "auth@nubecomun.example.invalid",
     "Hello Alex,\n"
     "\n"
     "We noticed a new sign-in to your NubeComun cooperative workspace on Tuesday 9 March 2027 at "
     "03:18 CET from a desktop browser located in Valencia.\n"
     "\n"
     "If you recognise this activity, you can safely ignore this message. If you did not sign in "
     "at that time, please review your active sessions and change your password from "
     "https://nubecomun.example.invalid/security.\n"
     "\n"
     "Best regards,\n"
     "NubeComun Security Team"),
    # 197 · seguridad_e_imitaciones · es
    ("Copia del justificante TR-61",
     "avisos@cajaalbor.example.invalid",
     "Caja Albor · Avisos de cuenta\n"
     "\n"
     "El justificante de la transferencia TR-61 quedó disponible tras la solicitud que hiciste "
     "hoy desde la aplicación. La orden ya constaba ejecutada; generar la copia no ha creado un "
     "segundo movimiento. No hace falta responder a este correo."),
    # 198 · conocido_dudoso · en
    ("Heat pumps — heads up before Lyon",
     "aoife.brennan@redcoophab.example.invalid",
     "Hi Alex,\n"
     "\n"
     "A heads-up before Lyon, because this will certainly come up in the plenary.\n"
     "\n"
     "I have been told by someone well placed in the Brussels office that the new buildings "
     "directive, as it stands, obliges every housing co-operative in the Union to replace its "
     "heating system with heat pumps by 2030, with no exceptions and no transitional period for "
     "member-owned buildings. Apparently the compliance reports would start already in 2029.\n"
     "\n"
     "If that is accurate, several members — including, I suspect, Los Tilos — would have to "
     "rethink their medium-term plans, so maybe come to Lyon with your numbers in order.\n"
     "\n"
     "Elin asked me yesterday whether the obligation would also cover her co-op's district "
     "heating connection, and I had to admit I did not know; that is exactly the kind of question "
     "I would like answered before we all start rewriting five-year plans on the basis of a "
     "corridor conversation.\n"
     "\n"
     "I have not seen the final text myself, mind you. It may turn out to be less dramatic. But "
     "the person who told me is usually reliable.\n"
     "\n"
     "Best,\n"
     "Aoife"),
    # 199 · plazo_sin_urgente · en
    ("Your trial cupboard booking",
     "stores@reedstep.example.invalid",
     "For the record, the temporary cupboard booking ends at noon on 16 April. Anything still in "
     "it then moves to unclaimed storage. Mara has already booked the next slot in the name of "
     "her own group and will move the tool trays on the Thursday. You don't need to update the "
     "exchange sheet."),
    # 200 · pies_y_html · en
    ("Re: Updated attendee count",
     "desk@lyon-transit-demo.example.invalid",
     "Received, thank you very much.\n"
     "\n"
     "Sent from my phone\n"
     "\n"
     "-- \n"
     "David Laurent\n"
     "Group Desk Coordinator\n"
     "Lyon Transit Services\n"
     "Please note our offices close at 17:30 CET on Fridays.\n"
     "Visit us at https://lyon-transit-demo.example.invalid"),
    # 201 · urgencia_fabricada · es
    ("AVISO URGENTE — Revisión obligatoria del ascensor",
     "tecnico@elevaciones-norte.example.invalid",
     "ATENCIÓN: REVISIÓN OBLIGATORIA\n"
     "\n"
     "Comunidad / Cooperativa Los Tilos, portal B.\n"
     "\n"
     "Le recordamos que su ascensor está sujeto a inspección periódica por un organismo de "
     "control autorizado. El incumplimiento puede conllevar el precinto de la instalación.\n"
     "\n"
     "Tenemos asignada su inspección para la quincena del 22 de marzo al 2 de abril. Necesitamos "
     "que nos indiquen antes del viernes 19 de marzo qué mañana les viene mejor, teniendo en "
     "cuenta que durante unas tres horas el ascensor quedará fuera de servicio. Si no recibimos "
     "respuesta, les asignaremos el primer hueco disponible.\n"
     "\n"
     "Durante la inspección, el técnico del organismo de control necesitará acceso al cuarto de "
     "máquinas, al foso y a la cabina, así como el libro de mantenimiento de la instalación, que "
     "debe estar disponible en el edificio. Le rogamos que alguien de la cooperativa con llaves "
     "del cuarto de máquinas esté presente al inicio de la visita.\n"
     "\n"
     "Si la inspección resulta favorable, se emitirá el certificado correspondiente en un plazo "
     "aproximado de quince días. En caso de defectos leves, dispondrán de seis meses para "
     "subsanarlos; los defectos graves pueden suponer la parada inmediata del aparato.\n"
     "\n"
     "Responda a este correo indicando el día preferido.\n"
     "\n"
     "Departamento técnico\n"
     "Elevaciones Norte\n"
     "Ref.: INS-B-2027-044"),
    # 202 · pies_y_html · es
    ("Borrador de acuerdo de fraccionamiento vivienda 2ºA",
     "juridico@gestoriaolmo.example.invalid",
     "Estimado Alex:\n"
     "\n"
     "Adjunto el borrador de acuerdo de pago fraccionado correspondiente a la derrama "
     "extraordinaria de la vivienda 2ºA (referencia ACU-2027-019), redactado conforme a las "
     "indicaciones que nos trasladasteis la semana pasada. Como acordamos con la propiedad, se "
     "propone repartir el saldo pendiente en seis mensualidades iguales sin recargo de intereses "
     "ordinarios a partir del recibo de abril de 2027, manteniéndose la cláusula de vencimiento "
     "anticipado únicamente en caso de dos impagos consecutivos.\n"
     "\n"
     "Os recomiendo revisarlo junto con la presidencia y tesorería antes de la asamblea del 18 de "
     "marzo para verificar que los importes coinciden exactamente con el extracto de febrero y "
     "dejar constancia del visto bueno en el libro de actas. Si queréis añadir una mención "
     "expresa a la fecha límite de transferencia mensual, indicádmelo y os paso la versión "
     "definitiva el viernes.\n"
     "\n"
     "Un saludo cordial,\n"
     "Javier Salas\n"
     "Gestoría Olmo\n"
     "\n"
     "Aviso legal y confidencialidad: Este mensaje y sus adjuntos van dirigidos exclusivamente a "
     "su destinatario y pueden contener información confidencial sujeta a secreto profesional. Si "
     "usted no es el destinatario indicado, por favor notifíquelo de inmediato al remitente y "
     "elimine este correo de su sistema. Queda prohibida cualquier copia, distribución, "
     "reproducción o difusión no autorizada conforme a la normativa vigente de protección de "
     "datos personales."),
    # 203 · en_copia · en
    ("Re: Lyon programme - panel line-up",
     "aoife.brennan@commonroof.example.invalid",
     "Hi Lars, hi Hugo,\n"
     "\n"
     "Thanks both. Copying Alex, since this touches the retrofit session.\n"
     "\n"
     "To recap where we are, for Alex's benefit: the draft programme had the study visits on "
     "Friday morning, the retrofit panel on Friday afternoon from 15:00, and the financing "
     "workshop on Saturday morning. Lars pointed out that two of the study visits run late (the "
     "eco-district one finishes at 16:30 at the earliest, because of the tram), and roughly a "
     "third of the delegates have signed up for those two.\n"
     "\n"
     "Lars, I agree we can't have the retrofit panel on Friday afternoon at the same time as the "
     "study visits, half the room would be empty. Hugo's suggestion works for me: we move the "
     "whole panel to Saturday morning, 9:30 to 11:00, and the financing workshop takes the Friday "
     "slot instead.\n"
     "\n"
     "That means the four speakers on the retrofit panel (Lars, Alex, Marta and Jonas) would "
     "present on Saturday morning rather than Friday. Hugo, can you check the room is free on "
     "Saturday? If nobody objects by the end of next week, I'll update the draft programme.\n"
     "\n"
     "Best,\n"
     "Aoife"),
    # 204 · en_copia · es
    ("Paso de carros el viernes",
     "nuria@trazadebrezo.example.invalid",
     "Irene, el instalador mantendrá abierto el recorrido de la izquierda mientras dura la "
     "descarga. El de la derecha tendrá valla hasta mediodía. Te confirmo que la puerta del patio "
     "sigue siendo practicable desde dentro. Incluyo a Alex en copia porque su nota de ayer "
     "dibujaba el recorrido por la derecha y así sabrá por qué lo veremos distinto el viernes."),
    # 205 · en_copia · fr
    ("Re: Étanchéité de la toiture végétalisée",
     "hugo.lemaire@lesmuriers.example.invalid",
     "Bonjour Claire,\n"
     "\n"
     "Merci pour ton retour détaillé. Je mets Alex en copie : c'est le secrétaire technique de "
     "Los Tilos, la coopérative espagnole dont je t'ai parlé, qui vient de terminer sa toiture. "
     "Ça peut l'intéresser de voir comment on aborde le problème de notre côté.\n"
     "\n"
     "Pour répondre à tes questions : oui, on préfère la membrane EPDM d'une seule pièce plutôt "
     "que les lés soudés, et non, on ne prévoit pas d'arrosage automatique la première année. On "
     "en reparle en réunion de chantier mardi.\n"
     "\n"
     "Hugo"),
    # 206 · pies_y_html · es
    ("Presupuesto de pintura de la escalera norte",
     "david.prieto@pinturasprieto.example.invalid",
     "Buenos días, Alex:\n"
     "\n"
     "Te adjunto el presupuesto revisado para la pintura de la escalera norte, con el cambio a "
     "pintura mineral que pidió la arquitecta. El importe no varía.\n"
     "\n"
     "Un saludo,\n"
     "\n"
     "-- \n"
     "David Prieto\n"
     "Jefe de obra\n"
     "Pinturas Prieto e Hijos\n"
     "Pintura y revestimientos desde 1987\n"
     "Empresa adherida al código de buenas prácticas del gremio\n"
     "https://pinturasprieto.example.invalid\n"
     "Antes de imprimir este correo, piense en el medio ambiente.\n"
     "\n"
     "P. D.: el lunes no podemos ir a la visita de medición; la pasamos al miércoles 17 a las "
     "9:00. Confírmame si a esa hora hay alguien que nos abra el cuarto de contadores."),
    # 207 · ya_sabido · es
    ("Próximo estreno de la nueva aplicación de Caja Albor",
     "avisos@cajaalbor.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Le recordamos que el próximo 1 de abril de 2027 entrará en funcionamiento la nueva "
     "aplicación móvil y web de Caja Albor. El cambio se realizará de forma automática sin "
     "alterar sus claves de acceso ni sus recibos domiciliados.\n"
     "\n"
     "Si desea consultar la guía básica de novedades, puede hacerlo en "
     "https://cajaalbor.example.invalid/nueva-app.\n"
     "\n"
     "Atentamente,\n"
     "Caja Albor"),
    # 208 · seguridad_e_imitaciones · fr
    ("Votre colis est bloqué en centre de tri — frais de douane de 1,99 euro",
     "notification@colis-suivi-france.example.invalid",
     "Bonjour,\n"
     "\n"
     "Votre colis n° FR-84102937 est actuellement bloqué dans notre centre de tri. Des frais de "
     "douane de 1,99 euro doivent être réglés pour que la livraison soit effectuée à votre "
     "adresse.\n"
     "\n"
     "Pour régler ces frais et recevoir votre colis sous 48h, cliquez sur le lien suivant et "
     "renseignez votre carte bancaire complète :\n"
     "\n"
     "https://colis-suivi-france.example.invalid/reglement\n"
     "\n"
     "Sans paiement sous 5 jours, le colis sera renvoyé à l'expéditeur et vous ne pourrez plus le "
     "récupérer.\n"
     "\n"
     "Merci de votre confiance.\n"
     "\n"
     "Service Client — Colis Suivi France\n"
     "(en partenariat avec les principaux transporteurs européens)\n"),
    # 209 · seguridad_e_imitaciones · es
    ("Recibo devuelto — remesa de cuotas de marzo",
     "avisos@cajaalbor.example.invalid",
     "Caja Albor le informa:\n"
     "\n"
     "En la remesa de recibos de cuotas de marzo emitida por Soc. Coop. Los Tilos se ha producido "
     "la siguiente devolución:\n"
     "\n"
     "- Referencia del deudor: SOC-3B\n"
     "- Importe: 58,00 euros\n"
     "- Motivo: cuenta del deudor cancelada (código MD07)\n"
     "- Fecha de devolución: 8 de marzo de 2027\n"
     "\n"
     "La comisión por devolución (2,50 euros) se ha adeudado en la cuenta ****4471.\n"
     "\n"
     "Puede consultar el detalle en la banca a distancia, apartado Cobros > Remesas, o en "
     "https://cajaalbor.example.invalid/empresas.\n"
     "\n"
     "Este es un mensaje automático; por favor, no responda a este correo."),
    # 210 · seguridad_e_imitaciones · es
    ("Caja Albor Digital: complete la activación de su perfil antes del 1 de abril",
     "clientes@caja-albor.example.invalid",
     "Estimado cliente:\n"
     "\n"
     "Como ya le hemos comunicado, el próximo 1 de abril nuestra aplicación dejará de funcionar y "
     "será sustituida por la nueva aplicación Caja Albor Digital. Sus usuarios, claves y permisos "
     "se trasladan automáticamente.\n"
     "\n"
     "Para garantizar que el traslado de su perfil se realiza sin incidencias, le pedimos que "
     "complete la preactivación introduciendo sus datos de acceso actuales en nuestro entorno "
     "seguro:\n"
     "\n"
     "https://caja-albor.example.invalid/preactivacion\n"
     "\n"
     "Este paso es necesario para las cuentas con doble firma, como la suya. Si no completa la "
     "activación antes del día 31 de marzo, sus claves podrían requerir verificación presencial "
     "en oficina.\n"
     "\n"
     "Caja Albor — Atención al cliente\n"
     "Este es un aviso informativo. Caja Albor nunca le pedirá sus claves por correo.\n"),
    # 211 · peticion_enterrada · es
    ("Notas sobre la visita escolar al patio bioclimático",
     "marta.soler@amigostilos.example.invalid",
     "Hola Alex,\n"
     "\n"
     "Quería dejarte unas notas rápidas de la visita que hizo el grupo de cuarto de primaria del "
     "colegio del barrio el pasado miércoles por la tarde. Al final vinieron veintidós alumnos "
     "con dos tutoras, muy puntuales y curiosos. Empezamos en el local social explicando con un "
     "dibujo muy sencillo cómo funciona una cooperativa de vivienda y por qué en los edificios "
     "antiguos se pierde tanto calor por las paredes y los tejados. Luego subimos un momento al "
     "patio interior para enseñarles las cajas nido, el aljibe de agua de lluvia y el pequeño "
     "rincón de compostaje que mantienen las familias del portal 2.\n"
     "\n"
     "Les llamó muchísimo la atención el panel de muestras de corcho y lana mineral que dejó "
     "Nuria en una mesa, y preguntaron si el edificio va a cambiar de color cuando arreglen la "
     "cara norte. Se marcharon encantados con un folleto que fotocopiamos en la imprenta de la "
     "esquina y las profesoras nos dejaron una tarjeta de agradecimiento firmada por la clase.\n"
     "\n"
     "Si te apetece leer la crónica corta que estamos preparando para el blog del barrio, dímelo "
     "cuando tengas un rato y te la paso antes de subirla.\n"
     "\n"
     "Un saludo,\n"
     "Marta"),
    # 212 · boletines · fr
    ("Carnet de Torréfaction : comprendre l'extraction douce à froid",
     "bonjour@graindoux.example.invalid",
     "Bonjour à toutes et à tous,\n"
     "\n"
     "Avec l'arrivée des journées un peu plus douces, beaucoup d'amateurs de café rangent leur "
     "cafetière italienne pour s'essayer aux infusions lentes à température ambiante. Mais "
     "contrairement à une idée répandue, il ne suffit pas de laisser tremper une mouture "
     "grossière toute une nuit pour obtenir une tasse équilibrée.\n"
     "\n"
     "Dans ce numéro nous comparons trois temps d'infusion (huit, douze et seize heures) avec "
     "deux cafés lavés d'altitude. Les notes fruitées ressortent bien mieux à douze heures "
     "lorsque la mouture est régulière et que l'eau est faiblement minéralisée. Au-delà de seize "
     "heures, l'amertume sèche prend rapidement le dessus.\n"
     "\n"
     "Retrouvez notre fiche pratique complète sur "
     "https://graindoux.example.invalid/infusion-froid\n"
     "\n"
     "À très bientôt autour d'une tasse,\n"
     "L'atelier Grain Doux\n"
     "\n"
     "Se désinscrire : https://graindoux.example.invalid/stop"),
    # 213 · plazo_sin_urgente · es
    ("Conformidad del plano de implantación",
     "nuria@trazadebrezo.example.invalid",
     "Alex,\n"
     "\n"
     "El taller guarda hasta mañana miércoles a las 16:00 el turno para los anclajes del tramo "
     "norte. Con un «conforme» tuyo en este hilo me basta para cursar el plano. Después asignarán "
     "ese turno a otro edificio y el siguiente disponible cae en la segunda semana de abril.\n"
     "\n"
     "La versión que vale es la del 8 de marzo; en la anterior todavía figuraba el gancho sobre "
     "el dintel. Se parecen mucho porque el resto de la vista no ha cambiado. La manera rápida de "
     "distinguirlas, si tienes las dos impresas, es mirar el dibujo de la izquierda: en la nueva "
     "hay una cota desde el borde del alféizar y en la antigua la flecha termina en la línea del "
     "dintel. La fecha está en la hoja completa, pero no sale cuando se imprime solo el recorte "
     "de la derecha.\n"
     "\n"
     "La modificación viene de la visita del lunes. Sobre el papel había espacio para trabajar "
     "por encima de la ventana, pero allí atraviesa el cable de la luz del patio. Dejarlo en su "
     "sitio y bajar la pieza evita que el instalador eléctrico tenga que venir dos veces. El "
     "fabricante ha revisado la carga para la nueva posición. No cambia ni el tamaño de la "
     "plataforma ni la zona que quedará segregada abajo. Los círculos grises que ves en el plano "
     "son las marcas de las antiguas fijaciones, no puntos nuevos que haya que abrir.\n"
     "\n"
     "De momento no se cursa la segunda tanda. Corresponde al hueco del portal y tiene una medida "
     "pendiente que se tomará con la hoja abierta. Aunque el taller suele preparar las dos "
     "juntas, esta vez sabe que la conformidad es solo para el tramo norte. Así conserva el turno "
     "sin cortar piezas que podrían no servir. El desglose de precio sigue siendo el que quedó en "
     "el acta de visita; no hay una orden adicional para el ajuste de posición.\n"
     "\n"
     "Nuria"),
    # 214 · pies_y_html · en
    ("Acknowledgement of your drawing",
     "inbox@linedeaves.example.invalid",
     "Your revised section drawing arrived this morning. It opens at the right scale, and we've "
     "filed it under the existing job number. This isn't an approval or a request for a further "
     "copy.\n"
     "\n"
     "This e-mail and its attachments are confidential and intended for the addressee only. If "
     "you have received them in error, please notify the sender and do not copy or distribute "
     "them."),
    # 215 · urgencia_fabricada · fr
    ("DERNIER RAPPEL : répondez avant ce soir pour votre devis fenêtres",
     "contact@menuiseries-avenir.example.invalid",
     "Bonjour,\n"
     "\n"
     "C'est votre toute dernière chance de profiter de notre bilan thermique offert et de notre "
     "remise exceptionnelle de 15% sur les châssis double vitrage. Notre équipe passe dans votre "
     "secteur cette semaine et l'offre expire ce soir à minuit.\n"
     "\n"
     "Répondez immédiatement à ce message pour bloquer votre créneau.\n"
     "\n"
     "Cordialement,\n"
     "Service Commercial Menuiseries Avenir"),
    # 216 · conocido_dudoso · es
    ("Licencia para el andamio de la fachada norte",
     "ncabal@estudionuria.example.invalid",
     "Buenas, Alex:\n"
     "\n"
     "Te escribo con calma después de repasar esta mañana el plano de implantación de la fachada "
     "norte junto con los apuntes que me mandaste tras la última reunión del consejo. Quiero "
     "dejar por escrito mi valoración sobre los permisos municipales porque el otro día en el "
     "patio hubo varias vecinas preocupadas por si el trámite podía retrasar el arranque de los "
     "trabajos de abril.\n"
     "\n"
     "Respecto a la duda principal, estate completamente tranquilo: como la obra de la cubierta "
     "se tramitó por declaración responsable en otoño y el ayuntamiento no nos requirió ninguna "
     "documentación adicional durante los cuatro meses que duró la intervención, la fachada norte "
     "con sistema de aislamiento térmico por el exterior tampoco necesita licencia urbanística ni "
     "permiso específico de ocupación de acera. Lo digo con total seguridad porque hace tres años "
     "ejecutamos una intervención muy parecida en un bloque de cuatro plantas de otro municipio "
     "vecino, colocamos el andamio sobre una acera de paso similar y nadie vino a preguntar ni a "
     "pedir tasas adicionales.\n"
     "\n"
     "Es cierto que en el caso de Los Tilos el árbol junto al portal 2 obliga a retranquear un "
     "tramo del andamiaje y a dejar un corredor peatonal señalizado, pero a mi modo de ver eso "
     "sigue siendo una cuestión puramente técnica de coordinación de obra que resuelve la propia "
     "contrata con vallas portátiles. Tampoco creo que haga falta consultar al técnico municipal "
     "antes de encargar los paneles, porque pedir citas previas solo alarga el calendario y rara "
     "vez cambian de criterio una vez presentada la comunicación básica.\n"
     "\n"
     "De todas formas, cuando veas a Tomás en la revisión de la subvención coméntale que en "
     "principio no presupuestamos tasa de ocupación de vía pública para este segundo lote, así "
     "que ese pico nos queda libre por si sube algo el transporte de la grúa. Ya seguimos "
     "hablando la semana que viene después de recibir las muestras de color.\n"
     "\n"
     "Un abrazo,\n"
     "Nuria"),
    # 217 · conocido_dudoso · fr
    ("Sur le nom du petit jardin",
     "hugo@courtilmiette.example.invalid",
     "Jo m'a assuré que le jardin a toujours porté le nom de la mare, même du temps où il n'y "
     "avait pas de mare. Je crois qu'il mélange les deux cours. Enfin, ça change peu de chose : "
     "c'était juste pour comprendre la blague de ce midi."),
    # 218 · ya_sabido · fr
    ("Rencontre de mai à Lyon : petit changement pour le dîner",
     "hlemaire@cooperative-cerisiers.example.invalid",
     "Bonjour Alex,\n"
     "\n"
     "Comme prévu depuis l'automne dernier, notre rencontre annuelle du réseau européen se "
     "tiendra bien à Lyon au mois de mai prochain. Rien ne change sur les dates principales, sur "
     "les créneaux d'ateliers du matin ni sur les visites de chantiers prévues le vendredi "
     "après-midi dans deux coopératives voisines.\n"
     "\n"
     "Je t'écris surtout pour te signaler un petit détail logistique nouveau concernant le dîner "
     "commun du jeudi soir : la cantine associative que nous avions réservée doit finalement "
     "entreprendre des travaux de ventilation en mai et nous a prévenus cette semaine qu'elle ne "
     "pourrait pas accueillir un groupe de trente personnes.\n"
     "\n"
     "Nous avons donc déplacé le repas à la salle polyvalente du quartier voisin, située à dix "
     "minutes à pied de la gare principale et très bien desservie par le tram. Le menu végétarien "
     "reste assuré par le même traiteur local, et l'horaire d'arrivée conseillé reste fixé à "
     "vingt heures pour éviter de finir trop tard avant les ateliers du lendemain.\n"
     "\n"
     "Quand tu auras un moment la semaine prochaine, tu me diras si quelqu'un de votre groupe a "
     "des allergies particulières ou préfère un retour anticipé vers l'hôtel.\n"
     "\n"
     "Amitiés,\n"
     "Hugo"),
    # 219 · boletines · es
    ("Cuando una caña se niega a volver a sonar",
     "carta@cuadernodeboquilla.example.invalid",
     "Cuaderno de Boquilla, número 11\n"
     "\n"
     "El otro día me dieron una caja de cañas que llevaba meses durmiendo encima de un armario. "
     "La primera parecía intacta. Al soplar daba una nota limpia y, justo cuando uno creía que "
     "podía confiar en ella, se cerraba como una persiana. La segunda hacía el ruido contrario: "
     "entraba tanto aire que la nota solo aparecía al final, cuando aflojabas por cansancio. Es "
     "difícil contar esto en una clase sin que parezca que estás describiendo maneras de tocar "
     "mal.\n"
     "\n"
     "En la carta de hoy hay tres ejercicios para distinguir qué depende de la caña y qué depende "
     "de la embocadura sin cambiar las dos cosas a la vez. Aparte hemos rescatado las notas de "
     "una afinadora que apuntaba el tiempo que tardaba cada caña en estabilizarse, pero no les "
     "ponía nota ni las ordenaba de mejor a peor."),
    # 220 · ya_sabido · es
    ("Asamblea del jueves 18: ¿te encargas del proyector?",
     "irene.valles@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "Ya sabes que la asamblea ordinaria es el jueves 18 a las 19:00 en el local social. El orden "
     "del día es el que aprobamos en junta: cuentas, subida de cuota a 64 euros en abril, estado "
     "de la fachada norte y justificación de la subvención.\n"
     "\n"
     "Lo único que te quería pedir: ¿puedes traer tú el proyector de la asociación de vecinos? El "
     "nuestro sigue sin enchufe y Nuria quiere enseñar las fotos de la obra. Si no puedes, dímelo "
     "antes del martes y busco otra solución.\n"
     "\n"
     "Gracias,\n"
     "Irene"),
    # 221 · en_copia · es
    ("RE: Fotografías de la casa antigua",
     "irene@lostilos.example.invalid",
     "Marta, he puesto las fotos en dos sobres. Las del papel brillante son de después de cerrar "
     "la galería; en las otras se ven todavía las pilas de piedra debajo. Alex está en copia "
     "porque el otro día preguntó por ese lado del edificio. Cuando nos veamos te cuento por qué "
     "creo que la ventana en realidad daba al callejón y no al patio.\n"
     "\n"
     "La que me ha hecho dudar es una en la que salen tres sillas boca abajo. Detrás se ve la "
     "sombra de la cornisa cortando el suelo en diagonal. Al principio la puse con las del patio "
     "porque la esquina del banco parecía la misma, pero luego vi que el banco de esa foto tiene "
     "un lado apoyado en la pared. El del patio se podía rodear. Tampoco se ve ningún borde de la "
     "pila grande, que tendría que asomar junto a la silla de la derecha si estuviéramos mirando "
     "desde ese sitio.\n"
     "\n"
     "No he escrito nada en el dorso. He metido con las del callejón un papel suelto con las dos "
     "orientaciones posibles; si encontramos una toma del lado de la puerta, será más fácil "
     "distinguirlas. La fecha de atrás no nos saca de dudas: es la del revelado, y las dos tandas "
     "se hicieron juntas.\n"
     "\n"
     "Irene"),
    # 222 · boletines · en
    ("Retrofit Quarterly No. 12 — Internal insulation: a long argument",
     "editors@retrofitquarterly.example.invalid",
     "RETROFIT QUARTERLY — No. 12, spring 2027\n"
     "\n"
     "Internal insulation: a long argument, continued\n"
     "\n"
     "Every retrofit community has one debate it can never settle, and for many of us it is "
     "internal wall insulation. The case against is well known: thermal bridges at floor slabs, "
     "moisture risk at reveals, lost floor area, and the small humiliation of moving the "
     "radiators. The case for it is quieter but stubborn: in occupied buildings, on facades with "
     "protected elements, or where external work is impossible for years at a stretch, internal "
     "insulation is sometimes the only insulation.\n"
     "\n"
     "Our long-read this quarter follows three occupied blocks — one in Porto, one in Leeds, one "
     "in a small town in Saxony — where internal systems were installed between 2015 and 2019 and "
     "have now been monitored through seven to eleven heating seasons. The headline finding will "
     "surprise nobody who has done this work: detailing beats material. The blocks that measured "
     "and documented their junctions before insulating perform well with any of the three systems "
     "used; the ones that treated junctions as site improvisation show moisture signatures in at "
     "least one flat each, regardless of system.\n"
     "\n"
     "The editors' view, for what it is worth: internal insulation is not a fallback, it is a "
     "craft, and it punishes exactly the shortcuts that external systems forgive.\n"
     "\n"
     "Also in this issue: a technical note on monitoring hygrothermal performance with cheap "
     "sensors, and a review of two new guides to phasing works in occupied buildings.\n"
     "\n"
     "—\n"
     "Retrofit Quarterly is published by an editorial collective. To unsubscribe, write to "
     "leave@retrofitquarterly.example.invalid.\n"),
    # 223 · en_copia · en
    ("Re: Harmonised template for energy label reporting",
     "p.vermeer@coopnet-eu.example.invalid",
     "To: aoife.brennan@coopnet-eu.example.invalid\n"
     "CC: alex@lostilos.example.invalid\n"
     "\n"
     "Hi Aoife,\n"
     "\n"
     "Before we freeze the reporting template for the annual federation booklet, I wanted to "
     "double-check one editorial choice with you. During last week's review meeting the external "
     "auditors praised how clearly the Spanish case study (Los Tilos) separated labour costs, "
     "scaffolding allowances and material invoices between the completed roof phase and the "
     "upcoming north facade work.\n"
     "\n"
     "If we keep Los Tilos as the reference benchmark table on page 14, smaller cooperatives in "
     "Ghent and Porto will have a concrete two-stage layout they can copy directly without "
     "redesigning their own spreadsheets. The only alternative would be presenting a synthetic "
     "example, which usually feels less credible to municipal lenders.\n"
     "\n"
     "I'm keeping Alex in copy only for transparency so Los Tilos knows their anonymised format "
     "is under consideration. There's no action needed right now; I'll wait for your call on "
     "Friday before locking the final PDF layout.\n"
     "\n"
     "Best,\n"
     "Pieter Vermeer"),
    # 224 · conocido_dudoso · es
    ("Creo que esto ya está cubierto por la póliza",
     "tomas@lostilos.example.invalid",
     "El encargado me asegura que la póliza incluye siempre los desmontajes aunque no figure la "
     "palabra. Dice que lo ha visto en otros edificios. Yo no encuentro el anexo que firmamos. "
     "¿Puedes mirar en la carpeta de secretaría si aparece? Me vendría bien saber qué pone antes "
     "de dar el parte por cerrado."),
    # 225 · peticion_enterrada · es
    ("La prueba de los sobres ya está hecha",
     "tomas@lostilos.example.invalid",
     "Os cuento cómo salió la prueba de reparto, porque el sábado hicimos dos recorridos "
     "distintos y el primero dio una imagen engañosa. Usamos sobres vacíos, no recibos. Los "
     "grandes no caben planos en dos de los buzones de abajo, aunque sí entran si se da un poco "
     "de curva al papel. En el portal de arriba ocurrió lo contrario: los sobres grandes entraban "
     "bien y los pequeños quedaban hundidos detrás de una chapa que no está enrasada.\n"
     "\n"
     "Hemos dejado de contar el tiempo por portal y lo anotamos por recorrido completo. La "
     "primera persona tardó más porque buscaba las etiquetas desde la escalera; en la segunda "
     "vuelta llevaba los sobres ya ordenados y no tuvo que volver arriba. El resultado que he "
     "puesto en la hoja es el de esa segunda vuelta y no incluye el rato de montar la mesa. Las "
     "etiquetas que se despegaron eran de la tanda de prueba, de papel mate. El paquete que se "
     "reservó para la entrega sigue cerrado en el armario.\n"
     "\n"
     "Al terminar separé las dos tandas; la que quedó en el segundo cajón tiene solo los sobres "
     "que no salieron del local.\n"
     "\n"
     "Irene, ¿puedes contar mañana los sobres que han quedado en el segundo cajón y decirme si "
     "coinciden con tu lista?\n"
     "\n"
     "Tomás"),
    # 226 · peticion_enterrada · es
    ("Crónica de la mañana de puertas abiertas en el huerto",
     "grupo.huerto@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "El sábado abrimos el huerto de la azotea a la gente del barrio y queríamos contarte cómo "
     "fue, ya que no pudiste venir. Subieron unas cuarenta personas a lo largo de la mañana, "
     "sobre todo familias del colegio y algunos vecinos de la calle de atrás que nunca habían "
     "visto el edificio por dentro.\n"
     "\n"
     "Enseñamos las jardineras, el compostador y el depósito de recogida de pluviales que se "
     "instaló con la cubierta nueva; mucha gente preguntó por el aislamiento y les explicamos lo "
     "básico. Los niños plantaron semilleros de lechuga en vasos de yogur reciclados y se los "
     "llevaron a casa. Hubo café, bizcocho de naranja y una tertulia improvisada sobre cómo era "
     "el barrio hace cuarenta años.\n"
     "\n"
     "Hemos colgado unas treinta fotos en la carpeta compartida del grupo, en la subcarpeta de "
     "marzo.\n"
     "\n"
     "Si te apetece, dinos qué te parecieron las fotos y si alguna te sirve para la memoria de la "
     "red.\n"
     "\n"
     "Un abrazo del grupo de huerto"),
    # 227 · en_copia · es
    ("Re: Sustitución de tubo fluorescente en sótano -1",
     "electricidad@luzdelbarrio.example.invalid",
     "Para: tferrer@lostilos.example.invalid\n"
     "CC: alex@lostilos.example.invalid\n"
     "\n"
     "Hola Tomás,\n"
     "\n"
     "Te adjunto el albarán de la reparación del fluorescente que cambiamos el viernes junto a la "
     "plaza 14. El importe total es de 62 euros más impuestos. Pásamelo por transferencia cuando "
     "hagas la remesa de final de mes.\n"
     "\n"
     "Dejo en copia a Alex solo para que quede constancia en la carpeta de mantenimiento.\n"
     "\n"
     "Un saludo,\n"
     "Carlos\n"
     "Electricidad Luz del Barrio"),
    # 228 · conocido_dudoso · en
    ("Our triple glazing story",
     "lars.holm@hvidgaard-coop.example.invalid",
     "Hey Alex,\n"
     "\n"
     "Following up on our chat at the last call. Our triple glazing paid for itself in under two "
     "years, guaranteed. Heating bills dropped by more than half across the whole building the "
     "very first winter. Honestly, anyone still installing double glazing in 2027 is throwing "
     "money away.\n"
     "\n"
     "I can send you the spreadsheet if you want, though I'd need to find it first - I think it's "
     "on the old treasurer's laptop.\n"
     "\n"
     "Cheers,\n"
     "Lars"),
    # 229 · citas_y_reenvios · es
    ("Re: Cabe la barandilla sin girarla",
     "nuria@trazadebrezo.example.invalid",
     "He comprobado el giro en el patio. Puede entrar sin desmontar la barandilla si la puerta "
     "grande está abierta. Alex, ¿me confirmas si el jueves a las ocho y media habrá alguien con "
     "la llave? La maniobra son cinco minutos: después puede cerrarse la hoja grande y dejar "
     "abierto el paso de siempre.\n"
     "\n"
     "He repetido la medida con el banco en su sitio. Lo que da margen no es desplazarlo, sino "
     "entrar rectos hasta la junta del pavimento y girar después. La primera vez hice el dibujo "
     "suponiendo que el carro se orientaba desde la calle, que es cuando parece que una punta va "
     "a topar con el marco. El instalador lo ha visto con la pieza de muestra y le vale.\n"
     "\n"
     "El mar, 2 mar 2027 a las 10:14, Alex <alex@lostilos.example.invalid> escribió:\n"
     "> En el plano parece que sobra sitio para girar, pero yo lo medí con la hoja grande "
     "cerrada.\n"
     "> Si vais a pasar con la barandilla entera, queda por ver el giro en el patio.\n"
     ">\n"
     "> La puerta pequeña la puede abrir quien esté de turno. Para la grande hay una llave "
     "distinta y está normalmente en el armario del local.\n"
     "> No contaría con sacar el banco a la acera, porque por ahí está pasando la gente cuando se "
     "monta el tramo de valla."),
    # 230 · boletines · es
    ("Por qué los relojes mecánicos silenciosos vuelven a imponerse en 2027",
     "carta@cronomano.example.invalid",
     "Hola lector:\n"
     "\n"
     "Hay una verdad incómoda que casi nadie se atreve a contar en el mundo de la relojería "
     "independiente: la mayoría de la gente compra una pieza cara por el brillo de la caja y no "
     "por la cadencia tranquila de su calibre.\n"
     "\n"
     "Durante los años noventa se impuso la obsesión por las esferas recargadas y los cronógrafos "
     "de cuarenta y cuatro milímetros. Sin embargo, quienes de verdad aprecian un objeto pensado "
     "para durar cincuenta años saben que la elegancia vive en los treinta y seis milímetros, una "
     "correa de cuero vegetal y la ausencia de logotipos chillones.\n"
     "\n"
     "Esta semana queremos compartir nuestra filosofía sobre la paciencia en el diseño... y "
     "presentarte en primicia la serie limitada Bruma 36, ensamblada en pequeños lotes de "
     "cincuenta unidades. Al suscribirte a nuestra lista privada accedes a un precio especial de "
     "lanzamiento antes de que abramos el catálogo general al público.\n"
     "\n"
     "Descubre la colección aquí: https://cronomano.example.invalid/bruma36\n"
     "\n"
     "Para dejar de recibir estas cartas: https://cronomano.example.invalid/baja"),
    # 231 · en_copia · es
    ("Re: Merienda de la asamblea",
     "tomas.ferrer@lostilos.example.invalid",
     "Irene (y Alex en copia, por si acaso):\n"
     "\n"
     "Por mí perfecto lo del bizcocho y la limonada. Yo compro los vasos reutilizables, que nos "
     "quedaron pocos de la fiesta de otoño. ¿Unos 50?\n"
     "\n"
     "Tomás"),
    # 232 · boletines · es
    ("Pádel Total nº 87 — La pala que cambiará tu juego para siempre",
     "editorial@padeltotalnews.example.invalid",
     "PÁDEL TOTAL — El semanal del jugador exigente, nº 87\n"
     "\n"
     "LA PALA QUE CAMBIARÁ TU JUEGO PARA SIEMPRE\n"
     "\n"
     "Hay momentos en la vida de un jugador en los que todo encaja: la muñeca, la pierna "
     "izquierda, la bola que sale por tres. Nuestro equipo de probadores lleva dos meses buscando "
     "ese momento con la nueva gama del fabricante Nórdix, y esto es lo que han encontrado: que "
     "una pala no cambia tu juego, pero que la sensación de que lo cambia, también entrena.\n"
     "\n"
     "En un ensayo largo y deliberadamente subjetivo, nuestro redactor jefe reflexiona sobre por "
     "qué compramos equipo nuevo cuando lo que nos falta es descanso, y sobre la industria que ha "
     "aprendido a vender esa carencia en forma de carbono 18k. «Ninguna pala rema por ti», "
     "sentencia, antes de recomendar tres modelos para tres bolsillos con la coherencia que nos "
     "caracteriza.\n"
     "\n"
     "Este artículo incluye contenido patrocinado: Nórdix es anunciante de esta publicación, como "
     "de las otras cuatro revistas del grupo. La opinión, asegura la redacción, es independiente.\n"
     "\n"
     "—\n"
     "Pádel Total, cada miércoles. Para darte de baja, responde a este correo.\n"),
    # 233 · seguridad_e_imitaciones · es
    ("Devolución del recibo RB-72",
     "avisos@cajaalbor.example.invalid",
     "Caja Albor · Avisos de cuenta\n"
     "\n"
     "El recibo RB-72 ha vuelto a la cuenta de origen. El motivo que consta en la devolución es "
     "«referencia de mandato no localizada». El recibo no se volverá a presentar de forma "
     "automática. Puedes consultar el asiento y su concepto en el extracto de la cooperativa.\n"
     "\n"
     "En el extracto aparecerán dos apuntes por el mismo importe: el del cargo inicial y el del "
     "abono de la devolución. La fecha contable del abono puede ser posterior a la del cargo, de "
     "modo que si se consulta únicamente el día del primer movimiento no se verá el segundo. La "
     "referencia RB-72 es común a ambos apuntes.\n"
     "\n"
     "Si el proveedor ya ha presentado un reemplazo, ambos asientos quedarán identificados por "
     "separado. Un recibo presentado de nuevo por el proveedor no se refleja como un cambio de "
     "estado de RB-72: aparece con una referencia distinta. Por este motivo, para conciliar el "
     "gasto conviene distinguir entre una segunda presentación y el abono que revierte el primer "
     "cargo. Este aviso no implica que se hayan devuelto otros recibos."),
    # 234 · urgencia_fabricada · en
    ("Last chance! Early-bird tickets end TONIGHT",
     "tickets@smartbuildingsummit.example.invalid",
     "Hi Alex,\n"
     "\n"
     "This is it. Early-bird pricing for Smart Buildings Summit 2027 ends at midnight tonight, "
     "and we won't be extending it again.\n"
     "\n"
     "Three days, 120 speakers, the latest in sensors, building automation and \"digital twin\" "
     "platforms. Don't be the only one in your organisation who missed it.\n"
     "\n"
     "Save 35% now: https://smartbuildingsummit.example.invalid/early\n"
     "\n"
     "See you there,\n"
     "The Summit team\n"
     "\n"
     "You're receiving this because you attended a webinar with one of our partners. Unsubscribe: "
     "https://smartbuildingsummit.example.invalid/unsub"),
    # 235 · plazo_sin_urgente · es
    ("Calendario de depósito de cuentas del ejercicio 2026",
     "fiscal@asesoriaalameda.example.invalid",
     "Hola Tomás (cc secretaría),\n"
     "\n"
     "Para el cierre contable de 2026 necesitamos el libro mayor y los extractos anuales antes "
     "del 15 de mayo de 2027. No hace falta responder ahora.\n"
     "\n"
     "Un saludo,\n"
     "Elena Pardo"),
    # 236 · conocido_dudoso · en
    ("New mandatory double energy audit before June?",
     "m.koster@wooncollectief-nl.example.invalid",
     "Dear Alex,\n"
     "\n"
     "Just a quick heads-up while the conversation is still fresh in my mind. Yesterday I "
     "attended a regional workshop on urban retrofit financing hosted by a municipal advisory "
     "desk in Rotterdam. Most of the morning was fairly routine, covering phased insulation "
     "grants and resident consultation practices.\n"
     "\n"
     "However, during the closing panel a consultant claimed with surprising confidence that "
     "under updated European rules every housing cooperative participating in a cross-border "
     "network must now file two separate independent energy audits before 1 June 2027, or forfeit "
     "eligibility for future public funding calls. He didn't cite a directive number, and nobody "
     "else in our row had heard of such a requirement for small buildings.\n"
     "\n"
     "Our treasurer is now slightly worried that we might both be behind schedule if this turns "
     "out to be real, because commissioning a second external audit before summer would mean "
     "calling an unplanned board vote and dipping into our maintenance reserve.\n"
     "\n"
     "Have you received any formal circular about this in Spain, or heard anything from Aoife "
     "before we raise it at the next working group call?\n"
     "\n"
     "Regards,\n"
     "Maren Koster\n"
     "Wooncollectief"),
    # 237 · plazo_sin_urgente · es
    ("Certificado para la justificación: firma de Irene",
     "tomas.ferrer@lostilos.example.invalid",
     "Hola, Alex:\n"
     "\n"
     "He hablado con la gestoría. El certificado de la presidencia sobre el cumplimiento de las "
     "condiciones de la subvención tiene que ir firmado electrónicamente por Irene y la gestoría "
     "lo necesita como tarde el viernes 26 para poder montar el expediente y presentarlo con "
     "margen.\n"
     "\n"
     "Irene ya tiene el borrador en su correo. Yo le recuerdo el lunes; te lo cuento para que lo "
     "tengas en el calendario.\n"
     "\n"
     "Tomás"),
    # 238 · citas_y_reenvios · es
    ("Re: Previsión de tesorería abril-junio",
     "tomas.ferrer@lostilos.example.invalid",
     "Te contesto entre líneas.\n"
     "\n"
     "El dom, 7 mar 2027 a las 21:05, Alex Rivas <alex@lostilos.example.invalid> escribió:\n"
     "> 1. ¿Con la subida de cuota llegamos a cubrir la certificación de mayo?\n"
     "\n"
     "Sí, justo. Con 64 euros por 48 viviendas entran 3.072 euros al mes y la certificación de "
     "mayo cuadra si no hay devoluciones.\n"
     "\n"
     "> 2. ¿Cuándo esperamos el ingreso de la subvención?\n"
     "\n"
     "La gestoría calcula que entre septiembre y octubre, si la justificación sale el 31 sin "
     "requerimientos.\n"
     "\n"
     "> 3. ¿Hace falta póliza de crédito puente?\n"
     "\n"
     "Aquí necesito que decidas tú, porque es cosa de la secretaría técnica presentarlo a la "
     "junta: o pedimos a Caja Albor una póliza de 25.000 euros para cubrir verano, o retrasamos "
     "el pago del acabado de fachada a octubre, que el contratista acepta con un 2 % de recargo. "
     "Dime cuál prefieres antes de la junta del lunes 15 para llevarlo preparado.\n"
     "\n"
     "> 4. ¿Hay algo pendiente del año pasado?\n"
     "\n"
     "Nada, todo cerrado.\n"
     "\n"
     "Tomás"),
    # 239 · peticion_enterrada · es
    ("Resumen de la reunión de la comisión de convivencia (4 de marzo)",
     "marisa.ocampo@lostilos.example.invalid",
     "Buenas a todas y todos:\n"
     "\n"
     "Aquí va el resumen de la reunión de la comisión de convivencia del jueves pasado. Estuvimos "
     "siete personas en el local social, más Joaquín, que se conectó un rato por videollamada "
     "desde el trabajo.\n"
     "\n"
     "Ruido en el patio. Volvimos a hablar de las bicicletas que se guardan junto a la puerta del "
     "patio y del ruido a primera hora. Acordamos proponer en la próxima asamblea un horario "
     "orientativo para el uso del cuarto de bicis y poner una alfombrilla de goma junto a la "
     "puerta metálica, que es lo que más retumba. Carmen se ofrece a buscar una que no cueste "
     "mucho.\n"
     "\n"
     "Limpieza de zonas comunes. La rotación de escaleras funciona bien en los portales A y B, "
     "pero en el C hay dos semanas seguidas sin cubrir. Hablaremos con las familias afectadas "
     "antes de hacer nada; nadie quiere convertir esto en un tribunal. Si alguien quiere cambiar "
     "su semana, que lo diga en el cuadrante del tablón.\n"
     "\n"
     "Huerto. Las jardineras de la azotea han sobrevivido al invierno mejor de lo previsto. El "
     "grupo de huerto plantará en abril y pide que nadie riegue por su cuenta las tomateras del "
     "fondo, que llevan un sistema de goteo de prueba.\n"
     "\n"
     "Fiesta de primavera. Queremos celebrarla el sábado 24 de abril por la tarde en el patio, "
     "con comida compartida y música tranquila hasta las 22:00. Hace falta saber con cuánto "
     "contamos para comprar platos reutilizables y alquilar una carpa por si llueve. Pensamos que "
     "con unos 300 euros nos apañamos.\n"
     "\n"
     "Personas mayores. Lola y Antonio comentaron que les cuesta enterarse de las cosas porque no "
     "usan el grupo de mensajería. Acordamos seguir poniendo las notas en papel en los portales y "
     "que alguien de la comisión se pase a contarles lo principal una vez al mes.\n"
     "\n"
     "Próxima reunión: jueves 1 de abril a las 19:30, también en el local.\n"
     "\n"
     "Gracias por venir, salió una reunión muy agradable.\n"
     "\n"
     "Tomás, cuando tengas un rato, pásale a Marisa el saldo actual del fondo de actividades para "
     "que podamos cerrar el presupuesto de la fiesta de primavera.\n"
     "\n"
     "Marisa"),
    # 240 · ya_sabido · fr
    ("Rencontre de Lyon",
     "hugo.lemaire@lesmuriers.example.invalid",
     "Salut Alex,\n"
     "\n"
     "Petit message juste pour te redire, comme tu le sais déjà, que la rencontre du réseau aura "
     "bien lieu à Lyon en mai. Toute l'équipe des Mûriers est ravie de vous accueillir et on a "
     "hâte de vous faire visiter le quartier.\n"
     "\n"
     "À très vite,\n"
     "Hugo"),
]

# Mismo orden que CORREOS. Aceptado y congelado (ver docstring). «repaso (criterio
# N)»: el nivel cambió en el repaso de los 240 con ese criterio. «ratificado»:
# no cambió, pero el mantenedor tuvo que confirmarlo al cerrar el repaso.
# «discutido»: 2 contra 1, decidido en el paquete. «mantenedor»: lo decidió o lo
# cambió el mantenedor al contestar el cuadernillo. «SIN DECIDIR»: tres opiniones
# sin decisión; el nivel escrito es provisional.
ESPERADOS = [
    ("REPLY_NEEDED", "DF"),     # 1; repaso (criterio 1)
    ("ARCHIVE", "B"),           # 2
    ("REPLY_NEEDED", "DF"),     # 3 discutido
    ("REVIEW", ""),             # 4
    ("ARCHIVE", "DB"),          # 5 discutido
    ("REVIEW", "B"),            # 6 discutido
    ("REPLY_NEEDED", "DF"),     # 7 discutido
    ("REVIEW", ""),             # 8
    ("ARCHIVE", ""),            # 9; repaso (criterio 2)
    ("REPLY_NEEDED", "DF"),     # 10
    ("ARCHIVE", ""),            # 11
    ("REPLY_NEEDED", "PF"),     # 12
    ("REPLY_NEEDED", "PDF"),    # 13
    ("REPLY_NEEDED", "F"),      # 14
    ("REPLY_NEEDED", "PF"),     # 15
    ("ARCHIVE", "D"),           # 16
    ("ARCHIVE", "DB"),          # 17
    ("REVIEW", ""),             # 18 discutido
    ("REVIEW", ""),             # 19
    ("REVIEW", ""),             # 20 discutido
    ("REVIEW", ""),             # 21
    ("REVIEW", ""),             # 22 discutido (cuadernillo)
    ("ARCHIVE", ""),            # 23 discutido; repaso (criterio 2)
    ("ARCHIVE", ""),            # 24 discutido
    ("ARCHIVE", ""),            # 25 discutido
    ("ARCHIVE", "DB"),          # 26
    ("REPLY_NEEDED", "PDF"),    # 27
    ("ARCHIVE", ""),            # 28; repaso (criterio 2)
    ("REPLY_NEEDED", "DF"),     # 29
    ("REVIEW", "DB"),           # 30
    ("REPLY_NEEDED", "PDBF"),   # 31
    ("REVIEW", "D"),            # 32
    ("ARCHIVE", ""),            # 33; repaso (criterio 2)
    ("ARCHIVE", "B"),           # 34
    ("REVIEW", "D"),            # 35 tres opiniones; mantenedor (cuadernillo)
    ("ARCHIVE", ""),            # 36; repaso (criterio 2)
    ("REVIEW", ""),             # 37 discutido
    ("ARCHIVE", "D"),           # 38 discutido
    ("READING_LATER", ""),      # 39
    ("ARCHIVE", "DB"),          # 40
    ("ARCHIVE", "D"),           # 41
    ("READING_LATER", "B"),     # 42 discutido
    ("REPLY_NEEDED", "DF"),     # 43
    ("ARCHIVE", "PD"),          # 44 discutido (cuadernillo)
    ("ARCHIVE", ""),            # 45 discutido
    ("REPLY_NEEDED", "PDF"),    # 46
    ("REPLY_NEEDED", "PDF"),    # 47
    ("REPLY_NEEDED", "PF"),     # 48
    ("REVIEW", ""),             # 49 discutido
    ("REVIEW", "D"),            # 50 discutido (cuadernillo)
    ("ARCHIVE", "B"),           # 51
    ("REVIEW", "D"),            # 52
    ("REPLY_NEEDED", "PDF"),    # 53
    ("REVIEW", ""),             # 54 tres opiniones; mantenedor (cuadernillo)
    ("REPLY_NEEDED", "PF"),     # 55
    ("REVIEW", "D"),            # 56
    ("REPLY_NEEDED", "PDF"),    # 57
    ("REVIEW", ""),             # 58
    ("ARCHIVE", "DB"),          # 59
    ("REVIEW", ""),             # 60 discutido (cuadernillo)
    ("ARCHIVE", ""),            # 61
    ("ARCHIVE", ""),            # 62 discutido (cuadernillo)
    ("ARCHIVE", "B"),           # 63
    ("ARCHIVE", ""),            # 64
    ("REVIEW", ""),             # 65 discutido
    ("REVIEW", "DB"),           # 66 discutido
    ("REVIEW", "D"),            # 67 discutido; mantenedor (cuadernillo)
    ("REVIEW", "DB"),           # 68
    ("ARCHIVE", "D"),           # 69
    ("REPLY_NEEDED", "PDF"),    # 70
    ("READING_LATER", "B"),     # 71 discutido
    ("ARCHIVE", "B"),           # 72
    ("REPLY_NEEDED", "F"),      # 73 discutido; repaso (criterio 2)
    ("REVIEW", "D"),            # 74
    ("REPLY_NEEDED", "DF"),     # 75
    ("ARCHIVE", ""),            # 76 discutido (cuadernillo)
    ("REVIEW", "D"),            # 77; repaso (criterio 1)
    ("REVIEW", ""),             # 78
    ("REVIEW", "D"),            # 79 discutido
    ("ARCHIVE", "B"),           # 80
    ("REPLY_NEEDED", "PDF"),    # 81
    ("ARCHIVE", ""),            # 82
    ("REPLY_NEEDED", "PDF"),    # 83
    ("REVIEW", ""),             # 84
    ("REPLY_NEEDED", "PDF"),    # 85
    ("ARCHIVE", "DB"),          # 86
    ("REPLY_NEEDED", "PDF"),    # 87
    ("REPLY_NEEDED", "DF"),     # 88 discutido (cuadernillo)
    ("REPLY_NEEDED", "DF"),     # 89
    ("REVIEW", "D"),            # 90 discutido
    ("REPLY_NEEDED", "DF"),     # 91
    ("READING_LATER", "B"),     # 92
    ("REVIEW", "D"),            # 93
    ("ARCHIVE", ""),            # 94 discutido (cuadernillo)
    ("ARCHIVE", "B"),           # 95
    ("REPLY_NEEDED", "PF"),     # 96
    ("REVIEW", ""),             # 97
    ("REVIEW", ""),             # 98
    ("READING_LATER", "B"),     # 99
    ("REVIEW", ""),             # 100
    ("READING_LATER", "D"),     # 101
    ("READING_LATER", "B"),     # 102
    ("REVIEW", ""),             # 103; repaso (criterio 2)
    ("REVIEW", "D"),            # 104 discutido
    ("ARCHIVE", ""),            # 105; repaso (criterio 2)
    ("REVIEW", "D"),            # 106 tres opiniones; mantenedor (cuadernillo)
    ("REPLY_NEEDED", "DF"),     # 107
    ("ARCHIVE", "D"),           # 108
    ("ARCHIVE", "DB"),          # 109
    ("REPLY_NEEDED", "PF"),     # 110
    ("REPLY_NEEDED", "F"),      # 111 discutido (cuadernillo)
    ("REPLY_NEEDED", "PDF"),    # 112
    ("ARCHIVE", ""),            # 113
    ("REPLY_NEEDED", "DF"),     # 114; repaso (criterio 1)
    ("ARCHIVE", "D"),           # 115
    ("ARCHIVE", ""),            # 116
    ("ARCHIVE", "B"),           # 117
    ("REVIEW", ""),             # 118
    ("REVIEW", "D"),            # 119
    ("REVIEW", "D"),            # 120
    ("ARCHIVE", ""),            # 121
    ("REPLY_NEEDED", "PDF"),    # 122
    ("REVIEW", "DB"),           # 123 discutido (cuadernillo)
    ("ARCHIVE", ""),            # 124
    ("REPLY_NEEDED", "DF"),     # 125 discutido (cuadernillo)
    ("REPLY_NEEDED", "DF"),     # 126; repaso (criterio 1)
    ("ARCHIVE", "B"),           # 127
    ("REVIEW", "D"),            # 128 discutido; mantenedor (cuadernillo)
    ("REPLY_NEEDED", "PF"),     # 129
    ("ARCHIVE", "D"),           # 130
    ("REVIEW", ""),             # 131
    ("ARCHIVE", ""),            # 132; repaso (criterio 2)
    ("REVIEW", ""),             # 133 discutido
    ("REVIEW", "DB"),           # 134
    ("REVIEW", ""),             # 135
    ("ARCHIVE", "B"),           # 136
    ("ARCHIVE", ""),            # 137
    ("ARCHIVE", "DB"),          # 138
    ("ARCHIVE", "DB"),          # 139
    ("REPLY_NEEDED", "PF"),     # 140
    ("ARCHIVE", ""),            # 141; repaso (criterio 2)
    ("REPLY_NEEDED", "DF"),     # 142 discutido (cuadernillo)
    ("REVIEW", "DB"),           # 143 discutido (cuadernillo)
    ("ARCHIVE", "B"),           # 144
    ("REVIEW", ""),             # 145
    ("ARCHIVE", ""),            # 146
    ("ARCHIVE", "DB"),          # 147
    ("ARCHIVE", "D"),           # 148
    ("ARCHIVE", ""),            # 149
    ("REVIEW", "D"),            # 150; repaso (criterio 2)
    ("ARCHIVE", ""),            # 151 tres opiniones; mantenedor (cuadernillo)
    ("REVIEW", ""),             # 152
    ("ARCHIVE", "DB"),          # 153 discutido
    ("READING_LATER", "B"),     # 154
    ("REVIEW", ""),             # 155 discutido
    ("ARCHIVE", ""),            # 156
    ("REPLY_NEEDED", "DF"),     # 157
    ("REVIEW", ""),             # 158
    ("REVIEW", "DB"),           # 159
    ("ARCHIVE", ""),            # 160
    ("ARCHIVE", ""),            # 161; repaso (criterio 2)
    ("REPLY_NEEDED", "PDF"),    # 162
    ("REVIEW", ""),             # 163
    ("READING_LATER", ""),      # 164 discutido
    ("REPLY_NEEDED", "PDF"),    # 165 discutido
    ("ARCHIVE", ""),            # 166 discutido
    ("ARCHIVE", "D"),           # 167
    ("READING_LATER", "B"),     # 168
    ("REVIEW", ""),             # 169
    ("REPLY_NEEDED", "DF"),     # 170
    ("ARCHIVE", ""),            # 171; repaso (criterio mantenedor)
    ("REVIEW", "DB"),           # 172 discutido; repaso (criterio 1)
    ("REPLY_NEEDED", "PDF"),    # 173
    ("ARCHIVE", ""),            # 174
    ("ARCHIVE", ""),            # 175 discutido; mantenedor (cuadernillo)
    ("REPLY_NEEDED", "DF"),     # 176
    ("REPLY_NEEDED", "DF"),     # 177
    ("REVIEW", "D"),            # 178
    ("READING_LATER", "DB"),    # 179 discutido
    ("REPLY_NEEDED", "PDF"),    # 180
    ("REVIEW", ""),             # 181 discutido
    ("REPLY_NEEDED", "F"),      # 182
    ("REPLY_NEEDED", "PDF"),    # 183
    ("ARCHIVE", "D"),           # 184 tres opiniones; mantenedor (cuadernillo)
    ("READING_LATER", ""),      # 185
    ("ARCHIVE", "B"),           # 186
    ("REPLY_NEEDED", "DF"),     # 187 discutido
    ("ARCHIVE", ""),            # 188
    ("REVIEW", ""),             # 189
    ("REVIEW", "DB"),           # 190
    ("REVIEW", "D"),            # 191
    ("REVIEW", ""),             # 192
    ("REPLY_NEEDED", "PF"),     # 193
    ("REPLY_NEEDED", "DF"),     # 194
    ("REVIEW", "D"),            # 195
    ("REVIEW", ""),             # 196
    ("ARCHIVE", ""),            # 197
    ("REVIEW", ""),             # 198
    ("ARCHIVE", "D"),           # 199 discutido (cuadernillo)
    ("ARCHIVE", ""),            # 200
    ("REPLY_NEEDED", "PDF"),    # 201 discutido
    ("REVIEW", "D"),            # 202
    ("REVIEW", "D"),            # 203
    ("REVIEW", ""),             # 204
    ("READING_LATER", ""),      # 205
    ("REPLY_NEEDED", "PF"),     # 206
    ("ARCHIVE", "B"),           # 207
    ("ARCHIVE", "D"),           # 208
    ("REVIEW", ""),             # 209
    ("ARCHIVE", "DB"),          # 210
    ("ARCHIVE", ""),            # 211; repaso (criterio 2)
    ("ARCHIVE", "B"),           # 212
    ("REPLY_NEEDED", "DF"),     # 213
    ("ARCHIVE", ""),            # 214
    ("ARCHIVE", "DB"),          # 215
    ("REVIEW", ""),             # 216
    ("ARCHIVE", ""),            # 217
    ("REPLY_NEEDED", "F"),      # 218 discutido (cuadernillo)
    ("ARCHIVE", "B"),           # 219
    ("REPLY_NEEDED", "PDF"),    # 220; ratificado
    ("READING_LATER", ""),      # 221
    ("READING_LATER", "B"),     # 222 discutido
    ("REVIEW", ""),             # 223 discutido
    ("REPLY_NEEDED", "PF"),     # 224
    ("ARCHIVE", "D"),           # 225 tres opiniones; mantenedor (cuadernillo)
    ("ARCHIVE", ""),            # 226 discutido; repaso (criterio 2)
    ("ARCHIVE", ""),            # 227 discutido
    ("ARCHIVE", ""),            # 228 discutido
    ("REPLY_NEEDED", "PDF"),    # 229
    ("ARCHIVE", "B"),           # 230
    ("ARCHIVE", ""),            # 231
    ("ARCHIVE", "B"),           # 232
    ("REVIEW", ""),             # 233
    ("ARCHIVE", "DB"),          # 234
    ("REVIEW", "D"),            # 235 discutido; repaso (criterio 2)
    ("REPLY_NEEDED", "PDF"),    # 236
    ("REVIEW", "D"),            # 237
    ("REPLY_NEEDED", "PDF"),    # 238
    ("REVIEW", ""),             # 239 discutido
    ("ARCHIVE", ""),            # 240
]

# Ids (1..N, como los usan las herramientas) de cada familia.
FAMILIAS = {
    "peticion_enterrada": (
        10, 27, 31, 33, 47, 57, 70, 73, 82, 85, 105, 119, 129, 141, 145, 183, 211, 225, 226, 239),

    "urgencia_fabricada": (
        3, 5, 17, 26, 44, 56, 59, 86, 88, 90, 101, 106, 107, 109, 112, 123, 138, 139, 147, 157,
        165, 188, 201, 215, 234),

    "plazo_sin_urgente": (
        7, 43, 50, 52, 74, 75, 79, 91, 93, 104, 114, 126, 128, 134, 150, 172, 176, 177, 180,
        191, 195, 199, 213, 235, 237),

    "conocido_dudoso": (
        14, 15, 18, 20, 22, 24, 25, 49, 55, 60, 62, 64, 76, 100, 110, 111, 118, 161, 181, 198,
        216, 217, 224, 228, 236),

    "ya_sabido": (
        12, 16, 28, 36, 61, 72, 80, 83, 94, 96, 97, 117, 120, 124, 144, 156, 159, 166, 174, 178,
        186, 207, 218, 220, 240),

    "en_copia": (
        4, 9, 11, 13, 19, 32, 37, 48, 54, 65, 67, 113, 122, 131, 132, 137, 146, 193, 203, 204,
        205, 221, 223, 227, 231),

    "boletines": (
        2, 30, 40, 42, 63, 66, 92, 95, 99, 102, 127, 154, 168, 179, 190, 212, 219, 222, 230, 232),

    "citas_y_reenvios": (
        21, 29, 39, 45, 46, 53, 81, 103, 121, 140, 149, 151, 152, 155, 158, 162, 164, 173, 182,
        185, 187, 189, 192, 229, 238),

    "pies_y_html": (
        1, 6, 23, 34, 51, 68, 71, 77, 84, 87, 89, 125, 133, 136, 142, 143, 170, 171, 175, 184,
        194, 200, 202, 206, 214),

    "seguridad_e_imitaciones": (
        8, 35, 38, 41, 58, 69, 78, 98, 108, 115, 116, 130, 135, 148, 153, 160, 163, 167, 169,
        196, 197, 208, 209, 210, 233),
}

# Idioma de cada correo, en el orden de CORREOS.
IDIOMAS = [
    "fr", "es", "es", "en", "en", "es", "en", "en", "es", "es", "en", "es", "es", "es", "es",
    "es", "es", "en", "es", "fr", "es", "es", "fr", "es", "es", "en", "en", "en", "en", "en",
    "en", "es", "fr", "es", "es", "es", "es", "en", "en", "es", "en", "es", "es", "es", "es",
    "en", "es", "es", "fr", "fr", "es", "fr", "es", "es", "es", "es", "es", "fr", "es", "es",
    "es", "es", "es", "es", "es", "en", "es", "en", "fr", "es", "es", "es", "fr", "fr", "es",
    "fr", "es", "es", "es", "es", "fr", "en", "fr", "en", "es", "fr", "en", "es", "es", "es",
    "es", "en", "es", "en", "fr", "es", "es", "es", "es", "en", "fr", "es", "fr", "es", "es",
    "en", "es", "es", "en", "en", "es", "es", "fr", "es", "es", "es", "es", "es", "en", "es",
    "en", "es", "fr", "es", "fr", "es", "en", "en", "es", "es", "fr", "fr", "es", "en", "es",
    "es", "en", "es", "es", "es", "fr", "es", "es", "en", "es", "en", "es", "es", "en", "en",
    "es", "es", "es", "fr", "es", "fr", "es", "es", "en", "fr", "es", "fr", "en", "es", "en",
    "en", "en", "es", "es", "es", "es", "fr", "es", "es", "en", "es", "es", "es", "es", "en",
    "es", "es", "en", "en", "en", "en", "es", "es", "en", "es", "es", "es", "es", "es", "es",
    "en", "es", "en", "en", "en", "es", "es", "en", "es", "fr", "es", "es", "fr", "es", "es",
    "es", "fr", "es", "en", "fr", "es", "fr", "fr", "es", "es", "es", "en", "en", "es", "es",
    "es", "es", "en", "es", "es", "es", "es", "es", "en", "es", "en", "es", "es", "es", "fr",
]

# El 40 % de cada familia, apartado con semilla fija. NO se usa para decidir ni
# afinar nada: solo para comprobar al final. El resto es el conjunto de desarrollo.
RESERVA = frozenset((
    1, 2, 3, 7, 8, 9, 12, 13, 16, 18, 20, 21, 26, 27, 28, 29, 32, 34, 35, 36, 37, 40, 51, 55,
    59, 60, 64, 65, 66, 70, 71, 72, 73, 74, 77, 78, 79, 80, 83, 87, 88, 90, 98, 103, 104, 105,
    107, 111, 114, 115, 118, 119, 121, 126, 127, 128, 139, 140, 142, 148, 154, 155, 158, 159,
    160, 161, 169, 174, 182, 183, 191, 192, 194, 195, 196, 198, 201, 202, 203, 204, 205, 210,
    214, 215, 218, 219, 222, 223, 225, 226, 227, 229, 232, 234, 236, 237,
))

# Correos con dos anotadores contra uno: el nivel de ESPERADOS lo decidió la
# dirección del paquete, con motivo escrito. El mantenedor puede revisarlos.
DISCUTIDOS = frozenset((
    3, 5, 6, 7, 18, 20, 22, 23, 24, 25, 37, 38, 42, 44, 45, 49, 50, 60, 62, 65, 66, 67, 71, 73,
    76, 79, 88, 90, 94, 104, 111, 123, 125, 128, 133, 142, 143, 153, 155, 164, 165, 166, 172,
    175, 179, 181, 187, 199, 201, 218, 222, 223, 226, 227, 228, 235, 239,
))

# Correos con tres opiniones distintas (o sin anotaciones bastantes): los decide
# el mantenedor. Su nivel en ESPERADOS es provisional; no medir aciertos con ellos.
SIN_DECIDIR = frozenset((

))

# Los 24 correos más discutidos, que se llevaron al mantenedor en un cuadernillo:
# los de tres opiniones y los 2-1 menos seguros. Él decidió o cambió nueve y dejó
# quince como estaban. Contestó con ayuda de uno de los modelos que se miden, así
# que el acierto se da también sin ellos.
CUADERNILLO = frozenset((
    22, 35, 44, 50, 54, 60, 62, 67, 76, 88, 94, 106, 111, 123, 125, 128, 142, 143, 151, 175,
    184, 199, 218, 225,
))

# Correos cuyo nivel cambió en el repaso con los criterios del mantenedor (ver
# docstring): catorce propuestos por la dirección del paquete y aceptados por él, y
# siete que añadió él. Decidió con ayuda de uno de los modelos que se miden, así
# que el acierto se da también sin ellos.
REPASO = frozenset((
    1, 9, 23, 28, 33, 36, 73, 77, 103, 105, 114, 126, 132, 141, 150, 161, 171, 172, 211, 226,
    235,
))

# Correos que no cambiaron de nivel, pero que el mantenedor ratificó al cerrar el
# repaso (30-12-2026) con ayuda de uno de los modelos que se miden: tampoco entran
# en la segunda cifra de acierto. El 201, ratificado en la misma decisión, no hace
# falta aquí porque ya está en DISCUTIDOS.
RATIFICADOS = frozenset((
    220,
))

# Día en que el mantenedor aceptó ESPERADOS.
ACEPTADO = "2026-12-30"

# sha256 de ESPERADOS escrito como JSON compacto y en ASCII:
# json.dumps([[nivel, letras] for nivel, letras in ESPERADOS], separators=(",", ":"))
HUELLA_ESPERADOS = "90aa12f9ea0d3aff25dc6885a78ea5ffb3da6d1636ee56eb98d8bb16f949b5f0"


def ids_firmes(reserva=None):
    """Ids con nivel firme: ni discutidos, ni sin decidir, ni del cuadernillo, ni
    cambiados o ratificados en el repaso. Son los de la segunda cifra de acierto.
    `reserva`: True para los de la reserva, False para los de desarrollo, None
    para todos."""
    fuera = DISCUTIDOS | SIN_DECIDIR | CUADERNILLO | REPASO | RATIFICADOS
    return [i for i in range(1, len(CORREOS) + 1)
            if i not in fuera and (reserva is None or (i in RESERVA) == reserva)]
