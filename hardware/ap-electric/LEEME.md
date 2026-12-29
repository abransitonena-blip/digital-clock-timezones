# AP Electric: familia residencial e industrial (rev A, CONCEPTO)

> **Estado de todo lo que hay aquí: CONCEPTO / prototipo de diseño.**
> - **Hecho:** esquemas y placas verificados por software, programa compilado y probado en la PC, identidad, carcasas y documentación.
> - **No hecho:** fabricación, mediciones, ensayos de laboratorio y certificación.
> - Ningún valor del producto está aprobado todavía. No vender ni instalar en uso real hasta completar `PLAN_VERIFICACION.md`.

![AP Electric: familia](renders/familia_ap_electric.png)

## Empieza aquí

| Quiero… | Ir a |
|---|---|
| Saber **en qué va** cada placa | [ESTADO.md](ESTADO.md) (se calcula solo) |
| Saber **qué sigue** y quién lo hace | [PROCESO.md](PROCESO.md) |
| **Revisar** el primer Home (persona con experiencia) | [REVISION_HOME.md](REVISION_HOME.md): 20 preguntas |
| **Pedir y probar** el primer Home | [BANCO_HOME.md](BANCO_HOME.md) y `banco/AP_HOME_BANCO.zip` |
| Probar el 7R Tour | [PUESTA_EN_MARCHA.md](PUESTA_EN_MARCHA.md) |
| Las cajas 3D | [accesorios/](accesorios/LEEME.md) |
| Agregar una placa | `productos.json` y [PROCESO.md](PROCESO.md) |

## Menos módulos, más funciones

**Dos placas → cuatro SKU, un solo programa, conectados entre sí sin nube.**

| Placa | SKU | Qué es |
|---|---|---|
| [AP Home](home/) | **Home Plug** | Enchufar y usar: una lámpara de 127 V. Clavija y receptáculo encerrados |
| | **Home Switch** | Instalación fija con neutro; conserva el apagador sencillo o de escalera |
| [7R Tour](7r-tour/) | **7R Tour 24DC** | Tablero: 7 relés, 8 entradas de 24 V, Modbus RTU aislado, lógica tipo PLC |
| | **7R Tour CA** | El mismo, con la fuente de red certificada en la placa |

Las placas de LED de corriente constante son otra familia, **AP LED**, y no alimentan focos convencionales de 127 V:
- AP FOCO / FOCO 127 / PWM4 / UNO;
- la línea de letreros.

## Contenido

| Archivo | Qué es |
|---|---|
| [ARQUITECTURA.md](ARQUITECTURA.md) | Comparación de arquitectura (placa propia, Arduino Opta, PLC, OpenPLC), matriz de modelos y cargas, decisiones, normas y fuentes consultadas |
| [HOJA_DATOS_7R_TOUR.md](HOJA_DATOS_7R_TOUR.md) · [HOJA_DATOS_HOME_PLUG.md](HOJA_DATOS_HOME_PLUG.md) · [HOJA_DATOS_HOME_SWITCH.md](HOJA_DATOS_HOME_SWITCH.md) | Hojas de datos preliminares por SKU (cada valor con su origen; «PD» = por determinar) |
| [INSTALACION.md](INSTALACION.md) · [instalacion/](instalacion/) | Instrucciones y diagramas por variante: Plug, Switch sencillo, Switch de escalera, 7R Tour |
| [MANUAL_USUARIO.md](MANUAL_USUARIO.md) | Manual breve: uso local, LED, fallas, órdenes, Modbus |
| [ESTUDIO_MERCADO_INDUSTRIAL.md](ESTUDIO_MERCADO_INDUSTRIAL.md) | Estudio de mercado industrial y automotriz de México: segmentos, dolores, competencia y precios, normas, arquitectura (PackML), 18 oportunidades y hoja de ruta. Estudio de escritorio, sin entrevistas |
| [WEB_Y_PLACA.md](WEB_Y_PLACA.md) | Cómo se conectan la web, la consola y la placa base (USB, red local, demostración), el contrato API 2 y las solicitudes con folio |
| [DISENO_FINAL.md](DISENO_FINAL.md) | Diseño final rev B con vistas de pistas, entradas, salidas, voltajes y segmento de cada placa |
| [ANALISIS_ECOSISTEMA.md](ANALISIS_ECOSISTEMA.md) | Mapa del ecosistema de PLC, placas y controladores; qué conservar, congelar y descartar; producto del piloto y las tres puertas de preventa |
| [PREVENTA_AP_MONITOR.md](PREVENTA_AP_MONITOR.md) | Ficha del programa piloto AP Monitor 24: qué es, qué no es y cómo participar |
| [PACKML.md](PACKML.md) | Unidad PackML de AP Control: máquina de estados, tiempos por estado, OEE, causas de paro, mapa Modbus «PackTags v1» y reglas de reanudación remota |
| [AP_LINK.md](AP_LINK.md) | Enlace en cadena entre módulos estilo DMX (RS-485 + SENSE): numeración automática, cabeza, estado seguro, qué se simuló |
| [PLC_RACK.md](PLC_RACK.md) | El PLC (AP LÓGICA) del cabeza con las entradas y salidas de todos los módulos: áreas, dueño de las salidas, falla de módulo |
| [PANEL_AP.md](PANEL_AP.md) | **Panel AP**: la pantalla interactiva del PLC (web, táctil): botones, luces, valores, consignas, tendencias, alarmas y diseñador |
| [HOME_FAMILIA.md](HOME_FAMILIA.md) | AP Home separado por uso, gestos del pulsador (doble toque, toque largo) y tapas 3D de 1, 2 y 3 pulsadores |
| [PLAN_VERIFICACION.md](PLAN_VERIFICACION.md) | Lo comprobado por software, el banco de prototipo y el laboratorio; pendientes concretos |
| [rack16/](rack16/LEEME.md) | **AP Rack 16**: placa industrial de 12-30 V con 16 salidas protegidas, 8 entradas y 2 conectores AP LINK para encadenar módulos |
| [generativo/](generativo/LEEME.md) · [materiales/](materiales/MATERIALES.md) | **Diseño generativo híbrido** (soporte de riel por optimización topológica y tapa ventilada por mapa de calor) y **materiales** de cables, conectores y contactos (cobre, aleaciones y plásticos) con sus modelos 3D |
| [formatos/](formatos/LEEME.md) | **Formatos 3D**: STEP de las placas, 3MF/OBJ/FBX de las piezas y escenas .blend |
| [blender/](blender/LEEME.md) | **Renders con Blender** de las piezas, las placas, los ensambles y siete acabados (color y textura) de la caja en cuatro formatos de imagen, con los scripts para repetirlos |
| [web/modelos3d/](web/modelos3d/LEEME.md) | **Modelos 3D** (GLB) de las placas Home, PLC y AP Rack, solas y en su caja, con visor en la web |
| [plc/](plc/LEEME.md) · [hoja de datos](HOJA_DATOS_AP_PLC_C24.md) | **AP PLC C24**: el PLC compacto de la familia (12 entradas, 12 salidas protegidas, Ethernet con Modbus TCP y AP LINK en una placa de 200 × 100 mm); va al frente de la cadena |
| [plc_cerebro/](plc_cerebro/LEEME.md) · [plc_fuerza/](plc_fuerza/LEEME.md) · [explicación](PLC_DOS_PIEZAS.md) | **PLC Cerebro y PLC Fuerza**: el PLC en dos piezas, lo único que hoy muestra la tienda. Uno decide y muestra; el otro mueve 24 V CC con disipador; sin fabricar |
| [laboratorio/](laboratorio/LEEME.md) | **AP Laboratorio**: simulador en página privada con el programa real del Cerebro y el Fuerza, diez procesos y un banco libre, fallas, práctica guiada, gráficas y 29 pruebas |
| [COMO_FUNCIONA.md](COMO_FUNCIONA.md) · [COMPARACION.md](COMPARACION.md) | **Cómo queremos que funcione**, paso a paso y con cada falla; y comparación con fuentes: qué fuente conviene, otros PLC y qué sensores entran |
| [BASE_CIENTIFICA.md](BASE_CIENTIFICA.md) | **Base científica**: qué modelos y normas usa el programa, con fuentes, supuestos y lo que no se integró |
| [SISTEMA_AMPLIADO.md](SISTEMA_AMPLIADO.md) · [rl16/](rl16/LEEME.md) · [sen8/](sen8/LEEME.md) | **Los dos PLC juntos y ampliados**: 36 entradas, 32 salidas y 20 analógicas en un tablero, con **AP Relé 16**, **AP Sense 8** y tarjetas de [agua](sense_agua/LEEME.md), [peso](sense_peso/LEEME.md), [temperatura](sense_temp/LEEME.md), [pulso](sense_pulso/LEEME.md) y [corriente](sense_corriente/LEEME.md); sin fabricar |
| [ECOSISTEMA.md](ECOSISTEMA.md) · [CABLE_HIBRIDO.md](CABLE_HIBRIDO.md) | **AP Fuente** (redes de 120 a 480 V) y **AP Híbrido** (24 V y datos en un cable); propuesta en papel |
| [tablero/](tablero/LEEME.md) | **Planos del tablero** para cotizar con un taller, en español e inglés: diagramas, lista de hilos, materiales y calor |
| [campana/](campana/index.html) | **Campaña Palm Beach** con proveedores: cuatro propuestas con aprobación, piezas terminadas (cartel, redes y hoja: imágenes en `campana/img/piezas/`, PDF en `campana/piezas/listas/`), [proveedores encontrados](campana/PROVEEDORES.md) sin contactar y carta que se llena sola; en página privada |
| [plcb/](plcb/LEEME.md) | **AP PLC C24 rev B**: la misma placa ya ruteada con medición de su tensión, reloj con pila y Modbus RTU; sin fabricar |
| [home_cerebro/](home_cerebro/LEEME.md) · [home_potencia/](home_potencia/LEEME.md) · [home_potencia_mini/](home_potencia_mini/LEEME.md) | **AP Home en dos piezas**: cerebro de baja tensión y pieza de 127 V, normal (55 × 68 mm) o **Mini** (45 × 44 mm) |
| [in16/](in16/LEEME.md) · [ai8/](ai8/LEEME.md) · [led8/](led8/LEEME.md) · [rl4/](rl4/LEEME.md) · [ao4/](ao4/LEEME.md) | **AP Rack IN16** (16 entradas de 12-30 V), **AP Rack AI8** (8 analógicas 0-10 V / 4-20 mA), **AP Rack LED8** (8 salidas con brillo PWM), **AP Rack RL4** (4 relés secos de 24 V) y **AP Rack AO4** (4 salidas 0-10 V): módulos de la cadena AP LINK |
| [COMO_SE_CONECTA.md](COMO_SE_CONECTA.md) | Cómo se agregan etapas, qué es cada ventana de la caja, letreros y disipador |
| `7r-tour/`, `home/` | Proyectos KiCad 9 (generadores en `gen/`):<br>• esquema;<br>• placa;<br>• `fabricacion/jlcpcb` con Gerbers, taladros, BOM y CPL |
| `firmware/APControl/` | Programa AP Control 1.0 (ESP32-C3, Arduino-ESP32 3.1.1): núcleo portable `ap_control.h`, esclavo Modbus `modbus_esclavo.h`, PLC `logica.h`; pruebas en `firmware/pruebas/` |
| `identidad/` | Isotipo, logotipos AP Electric y AP Electric Industrial, marca 7R Tour y etiquetas de producto: SVG vectorial, PNG y PDF. Sin sellos de certificación |
| `carcasas/` + `../ap1-gabinete/producto/` | Generadores de carcasa (DIN del 7R Tour; Home Plug y Home Switch) y STL de prototipo |
| [accesorios/](accesorios/LEEME.md) | 53 piezas 3D imprimibles (clips, bridas, anclajes de riel DIN, cubiertas de bornera, bota USB-C, soportes) y 7 modelos de referencia de cables y conectores; prototipos de diseño sin imprimir |
| `renders/` | Imágenes del producto |
| `web/` | Sitio de la empresa (portada, casa e industria, historia de ejemplo, taller) y de la familia (Home, Industrial, Luz, Studio) con lista de interés y panel interno de proveedores y nombres. Publicado como página privada en claude.ai; los proveedores y nombres viven en su base de datos |

## Compilar y probar

```
bash tools/probar_apbus.sh                 # pruebas de AP LÓGICA y AP Control en la PC
bash tools/compilar_esp32.sh apcontrol     # programa para ESP32-C3
bash tools/rutear.sh ap-electric/home AP_HOME
```
