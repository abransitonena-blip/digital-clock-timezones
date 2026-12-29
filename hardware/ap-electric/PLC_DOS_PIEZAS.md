# PLC Cerebro y PLC Fuerza: el PLC en dos piezas

CONCEPTO rev A. Diseño revisado por computadora; **nada está fabricado, medido ni certificado**. No son equipos de seguridad.

## La idea

| | [PLC Cerebro](plc_cerebro/) | [PLC Fuerza](plc_fuerza/) |
|---|---|---|
| Trabajo | Leer, decidir, mostrar y comunicar | Abrir y cerrar corriente de 24 V CC |
| Entradas | 12 digitales y 4 analógicas (0-10 V o 4-20 mA) | 8 digitales |
| Salidas | 8 a transistor (NCV8406A), meta de 0.5 A | 8 del lado alto (BTT6010-1ERA), hasta 9 A cada una |
| Total de corriente | No aplica | 40 A (meta) |
| Alimentación | 10 a 30 V CC, se regula sola | 24 V CC, con interruptor de CC de 40 A antes |
| Comunicación | Ethernet (Modbus TCP), RS-485, Wi-Fi, USB, AP LINK | AP LINK, USB |
| Pantalla | 2.8", táctil, 320 × 240 | LED de estado |
| Placa | 200 × 100 mm, 4 capas | 176 × 100 mm, 4 capas, 2 oz por fuera |

Se unen con el cable AP LINK: SIGUE del Cerebro a ENTRA del Fuerza. Para más salidas se agrega otro Fuerza o un [AP Relé 16](rl16/LEEME.md); para sensores, un [AP Sense 8](sen8/LEEME.md). Los dos juntos y ampliados están en [SISTEMA_AMPLIADO.md](SISTEMA_AMPLIADO.md).

Separarlas deja el calor y el cable grueso lejos de la electrónica que mide, y permite cambiar solo la pieza que falle.

**Decisión que conviene confirmar:** el Fuerza trabaja en 24 V CC. No conmuta la red de 127/220/440 V: esos motores y resistencias se mandan con un contactor, cuya bobina de 24 V CC sí maneja. Conmutar red dentro de la placa pediría otras distancias, otro aislamiento y su certificación.

## Fuente del Cerebro

TPS54360 (convertidor de hasta 60 V) a 5 V y AP63203 a 3.3 V. Arranca a unos 8 V y se apaga a unos 6.3 V (calculado). Mide su propia entrada y avisa si se sale de lo normal.

## Calor en el Fuerza

Camino: transistor, 15 vías por transistor, cobre de abajo, lámina térmica **aislante**, barra de aluminio de 7.94 × 31.75 × 170 mm y disipador de 152 × 84 mm con aletas de 16 mm fuera de la caja. La barra va aislada: el cobre de abajo está a +V.

Resultado de `tools/revisar_calor_fuerza.py` (calculado, sin ventilador):

| Caso | Pérdida | Unión con aire a 50 °C |
|---|---|---|
| 8 × 5 A = 40 A, peor caso | 5.2 W | 61 °C |
| Un canal a 9 A y los demás a 4.4 A | 1.78 W en ese canal, más 0.11 W en su cobre | 68 °C |

El fabricante permite 150 °C en la unión. Supuestos por comprobar en banco: disipador de 1.6 K/W, lámina de 1.06 mm ya comprimida con 3 W/m·K, y aire libre entre las aletas.

El programa corta por temperatura a 90 °C en el cobre y avisa a 75 °C. También corta por sobrecarga sostenida en cada salida y por corriente total. La medición viene del propio transistor: ±9-10 % desde 4 A, ±18 % a 2 A y ±40 % a 0.5 A según el fabricante. Sirve para vigilar, no para facturar.

## Cable

| Borna | Acepta | Uso |
|---|---|---|
| MX1016B (entrada) | hasta 6 AWG, 57 A según fabricante | +V y 0 V de potencia |
| KF7620 (salidas) | hasta 10 AWG, 32 A según fabricante | cada carga |

El calibre lo decide quien instala según corriente, largo, agrupamiento y temperatura (tablas de la NOM-001-SEDE; no las citamos porque no las pudimos verificar aquí). Cada cable más delgado que el principal lleva su propio fusible.

## Pantalla y datos

Cinco vistas: General, Tendencia, Fuerza, Alarmas y Red. Reglas que seguimos, tomadas del enfoque de HMI de alto desempeño (ISA-101):

- Lo normal va en grises. El color aparece solo si algo está mal, siempre con forma, prioridad y texto.
- Cada medida se dibuja contra su intervalo normal, no como número suelto.
- Tendencias de 8 minutos y de 1 hora, una serie por gráfica.
- La alarma que se quitó sola se queda en la lista hasta que alguien la reconoce.
- La pantalla no enciende salidas ni cambia RUN/STOP.

Las imágenes de `web/img/pantallas/` las dibujó el programa real en la computadora con **datos simulados**.

Órdenes nuevas (USB o red): `PT k nombre|unidad|en 0 %|en 100 %|bajo|alto[|canal]` define una medida, `FU canal mA` pone el límite de una salida del Fuerza (500 a 9000), `AL` reconoce alarmas y `HUSO minutos` ajusta la hora.

### Lazos y equipos por Modbus

| Orden | Qué hace |
|---|---|
| `PID k consigna\|Kc\|Ti s\|Td s\|ciclo s\|permiso[\|mín\|máx]` | Regula la medida `k` (1 a 4). El permiso es una marca del programa, por ejemplo `M1`: sin ella, la salida es 0 |
| `PID k AUTO [mitad]` | Se autoajusta: mueve la salida arriba y abajo y mide el proceso |
| `PID k -` | Quita el lazo |
| `MBM baudios 8N1\|8E1\|8O1\|8N2` | El RS-485 pasa a maestro; `MBM 0` lo regresa a esclavo. Reinicia el equipo |
| `MB k esclavo\|3 o 4\|registro\|tipo\|escala\|suma\|cada s` | Lee un registro |
| `MB k esclavo\|6\|registro\|origen\|en 0\|en 100\|cada s` | Escribe un registro desde una marca (`M5`), un lazo (`P1`) o un valor (`R1`) |

El número de registro empieza en 0: el 40100 de un manual es el 99.

En el programa: `S31` a `S34` es la salida del lazo repartida en su ciclo, `S41` a `S44` dice si el lazo tiene medida, `A221` a `A224` es la salida en %, `A201` a `A216` son los valores leídos, `S51` a `S66` dice si cada punto contesta y `S8` avisa si alguno falla.

`PT` acepta un campo más al final: `T`, `P`, `F`, `N` o `segundos,zona` para el retardo y la zona muerta de la alarma. Sin él se eligen por la unidad.

**Límites:** nunca se ha probado con un variador ni un sensor Modbus real. No es una función de seguridad: el horno necesita su termostato de corte aparte. Las bases están en [BASE_CIENTIFICA.md](BASE_CIENTIFICA.md).

## Qué falta antes de confiar en ellas

1. Que una persona de electrónica revise los dos esquemas.
2. Medir el módulo de pantalla comprado y **confirmar el orden de sus 14 patas** antes de enchufarlo.
3. Fabricar una de cada una y medir: arranque de la fuente a 10 y 30 V, corriente, temperatura a 40 A, corto en una salida, corte por sobrecarga y **0 V de potencia suelto con carga** (F2 debe abrir sin que se caliente el cable de datos).
4. Confirmar existencias: el 24 de diciembre de 2026 LCSC tenía 352 piezas de la borna MX1016B.
5. Evaluar normas con un laboratorio. AP LINK no está aislado.

## Fuentes

- Pantallas: [ISA, The high performance HMI](https://blog.isa.org/the-high-performance-hmi) · [Tatsoft, ISA-101](https://docs.tatsoft.com/display/FX/ISA-101+HMI+Compliance+How-to) · [Ignition, técnicas de HMI](https://docs.inductiveautomation.com/docs/8.1/ignition-modules/vision/common-tasks-in-vision/high-performance-hmitechniques) · [Automation.com](https://www.automation.com/article/the-high-performance-hmi)
- Entradas de 24 V tipo 3 (IEC 61131-2): [DigiKey](https://forum.digikey.com/t/plc-digital-input-thresholds-hysteresis-and-input-current/38401) · [Beckhoff](https://infosys.beckhoff.com/content/1033/ep8601-0022/15040469387.html)
- Equipos comparables: [Arduino Opta](https://docs.arduino.cc/hardware/opta) · [Siemens LOGO!](https://industrialmonitordirect.com/blogs/knowledgebase/siemens-logo-smart-relay-technical-overview-and-comparison) · [Industrial Shields](https://www.industrialshields.com/industrial-shields-products-comparison)
- Corriente en pistas: [Altium, IPC-2221 y 2152](https://resources.altium.com/p/ipc-2221-vs-2152-truth-about-pcb-trace-current-ratings)
- Transistor: [Infineon BTT6010](https://www.infineon.com/part/BTT6010-1ERB) · [LCSC C534858](https://www.lcsc.com/product-detail/C534858.html)
- Pantalla: [hoja de datos del módulo de 2.8"](https://cdn.shopify.com/s/files/1/1509/1638/files/2_8_TFTtouchDisplay_datasheet.pdf) · [MSP2807](https://akizukidenshi.com/goodsaffix/msp2807.pdf) · [zócalo C2905420](https://www.lcsc.com/product-detail/C2905420.html)
