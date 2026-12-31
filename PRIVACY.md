# Privacy Policy — Email Triage plugin

_Last updated: 2026-12-31_

Email Triage is an open-source plugin for Claude (Claude Code and Cowork),
published by Pablo Rodríguez López under the Apache-2.0 license. This policy
explains what data the plugin accesses, where that data goes, and what it
stores.

## Summary

- The plugin has **no server of its own**. The author does not receive,
  collect or store any of your data.
- It sends **no analytics or telemetry** to the author or any third party.
- Optional session logs are saved **only on your computer**.

## Data the plugin accesses

To triage your mail, the plugin may read, for the messages it processes:

- sender, subject, date and message identifier;
- the message body, when needed to classify the message;
- the names of source and destination mailboxes or folders;
- any corrections you give it to calibrate future decisions.

## Where the data goes

- **Your email provider.** Mail.app access uses AppleScript locally on macOS.
  Other providers require a connector that sanitizes mail before delivering
  it to the assistant. Data passing through that connector is subject to
  the provider's privacy policy. The plugin's `.mcp.json` declares no servers.
- **Proveedor de IA del cliente.** Para evaluar cada mensaje, el modelo del
  cliente recibe metadatos y texto sanitizados como parte de la conversación.
  En Claude Code/Cowork es la conexión de Claude que ya utiliza el usuario; en
  un cliente compatible de OpenAI, la conexión de ese cliente. Rigen los términos
  y controles de datos de la cuenta, plan y conexión usados.
- **Local scripts.** Scoring and sanitization run locally. The optional external
  layers (Jev, Decisions, OpenRouter and the LLM evaluators) send the data
  described below to their provider only after explicit opt-in.

## What is stored, and where

If logging is enabled, the plugin writes files under `~/.email-triage/` (or
under the folder set in `EMAIL_TRIAGE_HOME`). These can contain message
metadata, scores, explanations, chosen destinations and your corrections.
The Mail.app reader processes raw message bodies in memory before emitting
sanitized results.

These files never leave your computer through the plugin. You can view, edit
or delete them at any time, for example by removing the `~/.email-triage/`
folder.

## Your control

- Use dry-run mode ("simulate the triage") to classify without moving any
  message.
- Messages are only moved with your authorization, and every session can be
  undone from its log.
- Uninstalling the plugin and deleting `~/.email-triage/` removes everything it
  stored.

## Alternancia nativa opcional de modelos

Desactivada por defecto. Al activarla, el cliente puede entregar a un subagente
extractos y metadatos sanitizados, contexto mínimo relevante del perfil/proyectos
y criterios de evaluación, dentro del **mismo proveedor y conexión/cuenta** que
ya usa el modelo principal. El plugin exige comprobar esa capacidad; si no se
puede, continúa en el principal. No hereda toda la conversación ni proporciona
credenciales, acceso al buzón o herramientas al evaluador.

Esto puede generar contexto y registros de subagente conservados por el cliente
o proveedor según sus propias condiciones. El plugin no modifica ajustes de
retención, uso para entrenamiento, residencia de datos ni permisos. No garantiza
una política diferente de la que ya tenga la conexión; la aplicación o una
configuración administrada siguen controlando ese procesamiento.

Los archivos temporales de validación/comparación se mantienen en el directorio
de estado con permisos restringidos y se eliminan al terminar. No se añade un
registro persistente de propuestas ni se incorporan desacuerdos entre modelos al
historial de aprendizaje. El modo comparar no mueve mensajes.

## Jev opcional (TypeSafe AI)

Desactivado por defecto; comparación sin movimientos como modo inicial. El modo
híbrido explícito permite usar veredictos revisados en el flujo real, con las
autorizaciones y registros habituales de movimiento. Requiere
`activo: true`, `acepta_envio_datos: true` y una clave `TYPESAFE_API_KEY` propia.
Envía a TypeSafe asunto, remitente y extracto sanitizados, perfil mínimo y preguntas.
Sanitización no significa anonimización. No envía buzón, historial, carpetas ni
conversación completa. La credencial se usa solo en la cabecera de autenticación.

La [política de TypeSafe](https://typesafe.ai/legal/privacy-policy) declara no usar
inputs para entrenar/ajustar modelos; contempla procesamiento en EE. UU., proveedores
de servicio y retención según necesidades. No se presupone retención cero (opción
[empresarial](https://typesafe.ai/enterprise)). Activarlo añade otro destinatario;
no modifica la privacidad configurada en el proveedor principal. Facturación
independiente. Sin registros persistentes nuevos ni propuestas en aprendizaje.

[Configuración, límites, costes y contrato verificado el 2026-10-16](plugins/email-triage/skills/email-triage/references/jev.md).

## OpenAI Decisions opcional

Mismas condiciones que Jev: desactivado por defecto, comparación sin movimientos
como modo inicial e híbrido solo explícito. Requiere `activo: true`,
`acepta_envio_datos: true` y una clave `OPENAI_API_KEY` propia. Envía a OpenAI
asunto, remitente y extracto sanitizados, perfil mínimo y preguntas; sanitización
no significa anonimización. Zero Data Retention y procesamiento regional en Europa
existen solo para clientes elegibles de la API y **no se presuponen**: dependen de
la cuenta de quien configure la capa. Facturación independiente. Sin registros
persistentes nuevos ni propuestas en aprendizaje.

[Configuración, límites, costes y contrato verificado el 2026-10-25](plugins/email-triage/skills/email-triage/references/decisions.md).

## OpenRouter Decisions opcional

Desactivado por defecto. Requiere `activo: true`, `acepta_envio_datos: true` y
`OPENROUTER_API_KEY`. Envía asunto, remitente y extracto sanitizados, perfil
mínimo y preguntas a OpenRouter y al proveedor que sirva el modelo elegido
(Microsoft-Decision-1 por defecto). Sanitizar no anonimiza. Cambiar el modelo
puede cambiar el destinatario y sus condiciones de tratamiento. No se presuponen
retención cero ni residencia europea. Facturación independiente de OpenRouter.
Comparación sin movimientos por defecto; híbrido solo explícito y revisado.
Sin registros persistentes nuevos ni propuestas en aprendizaje.

[Configuración y contrato](plugins/email-triage/skills/email-triage/references/openrouter.md).

## Modelos de decisión locales (Ollama) opcional

Desactivado por defecto. Requiere `activo: true` y `acepta_envio_datos: true`;
no usa clave. Envía asunto, remitente y extracto sanitizados, perfil mínimo y
preguntas solo a `ollama serve` en tu propio Mac (`127.0.0.1:11434`), sin
proxy: **los datos no salen del Mac**. Se exige igualmente el doble
consentimiento, porque el plugin no puede saber qué escucha en ese puerto.
Comparación sin movimientos por defecto; híbrido solo explícito y revisado.
Sin registros persistentes nuevos ni propuestas en aprendizaje.

[Configuración y contrato](plugins/email-triage/skills/email-triage/references/decision-local.md).

## Evaluadores LLM opcionales (OpenAI, Mistral, Gemini, Apple u Ollama)

Desactivados por defecto. Requieren `activo: true`, `acepta_envio_datos: true` y
la clave del proveedor elegido (`OPENAI_API_KEY`, `MISTRAL_API_KEY` o
`GEMINI_API_KEY`); un solo proveedor por sesión. Envían a ese proveedor asunto,
remitente y extracto sanitizados, perfil mínimo y preguntas; sanitizar no
anonimiza. No envían buzón, historial, carpetas, huellas, controles ni la
evaluación del principal. OpenAI recibe `store: false`. **Gemini en su nivel
gratuito**: Google puede usar lo enviado para mejorar sus productos; úsalo solo
con correos ficticios o activa la facturación del proyecto. **Apple** no usa
clave: el plugin envía solo a `fm serve` en tu propio Mac (`127.0.0.1`), pero
este lo reenvía a Apple Private Cloud Compute, así que los datos salen del Mac;
Apple declara no conservarlos. El modelo que nunca sale del Mac (`system`) no se
admite porque la petición no cabe en su contexto. **Ollama** tampoco usa
clave y es la única opción en la que **los datos no salen del Mac**: el plugin
envía solo a `ollama serve` en `127.0.0.1:11434` y el modelo (`qwen3.5`) corre
en local; se exige igualmente el doble consentimiento. No se presuponen
retención cero ni residencia europea en ningún proveedor: dependen de la cuenta
de quien configure la capa. Facturación independiente. Comparación sin
movimientos por defecto; híbrido solo explícito y revisado. Sin registros
persistentes nuevos ni propuestas en aprendizaje.

[Configuración, privacidad, costes y pruebas](plugins/email-triage/skills/email-triage/references/evaluadores.md) ·
[Claves en el Llavero de macOS](docs/claves-api-macos.md).

## Filtro opcional: correos que no salen hacia proveedores externos

Desactivado por defecto (desde la v3.28.21). Con `filtros.no_enviar_a_externos`
puedes indicar `terminos` propios, como tu nombre completo, tu dirección o tu
DNI, y activar `datos_bancarios` (IBAN y tarjetas válidos). Un correo que los
lleve en el asunto, el remitente o el extracto no se envía a Jev, Decisions,
OpenRouter, los modelos locales ni los evaluadores LLM: lo evalúa el modelo
principal. Si están en el perfil mínimo, no se envía nada.

El filtro no cambia lo que recibe el modelo principal ni se aplica a la
alternancia nativa, que usan la conexión de tu cliente. El modelo principal lee
tu `config.yaml`, así que también ve los términos que pongas. Tampoco garantiza
detectar un dato escrito de otra forma.

## Changes and contact

Changes to this policy are published in this file and recorded in the
repository history. For questions, open an issue at
<https://github.com/novanoticia/email-triage-plugin/issues> or contact the
author through <https://mindandhealth.org>.
