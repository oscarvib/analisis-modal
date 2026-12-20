# Análisis modal experimental

Herramienta HTML de un solo archivo (`index.html`) para análisis modal experimental a partir de ficheros **UNV**: procesado de impactos de martillo, diagrama de estabilización **LSCF**, estimación de residuos **LSFD**, geometría por componentes y animación de los modos.

Abre `index.html` en el navegador (Chrome o Edge recomendados). No necesita instalación ni servidor.

## Qué hace

- **Proyectos** como cualquier programa de Windows: Nuevo, Abrir, Abrir reciente, Guardar y Guardar como (`.modal`, JSON con las FRF dentro), deshacer/rehacer y autoguardado.
- **Importación UNV**: FRF (dataset 58 ASCII y 58b binario) y geometría (15, 2411, 82).
- **Procesado de impactos** desde señales temporales UNV: disparo con nivel, pendiente y pretrigger, número de líneas, ventana de fuerza y exponencial, estimadores H1 / H2 / Hv, rechazo de dobles impactos y coherencia. Las señales temporales no se guardan: sólo las FRF.
- **Árbol lateral** con carpetas de medidas. Los DOF se nombran `COMPONENTE:PUNTO:±DIR` (F2 o panel de propiedades, también en edición múltiple).
- **Editor de geometría**: componentes con origen y color, tabla de puntos (se puede pegar desde Excel), generadores de rejilla y línea, líneas por tabla o con el ratón, flechas de los DOF medidos y de la excitación.
- **Estabilización LSCF** (denominador común, dominio z) con selección de polos por clic o automática.
- **Modos LSFD** con residuos inferior y superior: tabla con f, ζ, MPC y masa modal, AutoMAC, síntesis frente a medida (FRAC) y corrección del amortiguamiento por la ventana exponencial.
- **Animación 3D** de las formas modales, con interpolación de los puntos sin medida.
- **Vídeo de los modos** (MP4, o WebM si el navegador no graba MP4): bucle continuo de N ciclos, 720p / 1080p / cuadrado, encuadre automático; un modo o todos (un fichero por modo).
- **Exportación**: modos en CSV y UNV (15/82/55), FRF sintetizadas (UNV 58) y geometría (JSON o UNV).

## Ejemplos (`ejemplos/`)

| Fichero | Contenido |
|---|---|
| `grupo_diesel_doble_aislamiento.modal` | Ensayo **simulado** de un grupo diésel-generador con doble etapa de aislamiento (motor sobre tacos a una bancada con el generador, bancada sobre tacos al polín del buque). 28 puntos triaxiales, dos golpes de martillo, geometría por componentes. Ábrelo con *Archivo → Abrir*. |
| `grupo_diesel.geo.json` | Sólo la geometría del ejemplo anterior (*Archivo → Importar geometría*). |
| `simulacion_grupo_diesel.py` | Script (Python + NumPy) que genera el ejemplo: 4 sólidos rígidos, 24 gdl, amortiguamiento histerético. Cambia masas, rigideces o posiciones y vuelve a generar el ensayo. |
| `impactos_test.unv` | Señales temporales sintéticas (martillo + 3 acelerómetros, 6 golpes, uno doble y otro incompleto) para probar el procesado de impactos. Modos: 120 Hz / 1 %, 270 Hz / 0,8 %, 415 Hz / 0,6 %. |

## Uso sin conexión e instalación

- **Archivo suelto:** `index.html` no depende de nada externo; abierto desde el disco funciona sin internet.
- **Desde GitHub Pages:** abre la dirección una vez con conexión y usa «Instalar» en Chrome o Edge. Después funciona sin conexión y, con conexión, se actualiza sola. Instalada, se pueden abrir los `.modal` con doble clic.
- **Guardar directamente sobre el fichero** (como en Windows) necesita Chrome o Edge; en otros navegadores el proyecto se descarga.
- **Al publicar una versión nueva:** cambia `V` en `sw.js` y `APP_VERSION` en `index.html`.

## Limitaciones

- El análisis de modos trabaja con **una sola referencia**: no mezcles en el mismo cálculo FRF con distinto punto o dirección de excitación.
- Las FRF en uso deben compartir el mismo eje de frecuencias.
