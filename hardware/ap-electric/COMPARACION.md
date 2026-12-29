# Fuentes, PLC y sensores: qué existe y qué elegimos

Datos de hojas y distribuidores leídos en extractos de búsqueda, no en la hoja completa. Se confirman antes de comprar. Diciembre de 2026.

## Fuentes

**Elegida para 20 A: MEAN WELL XDR-480-24, más una HDR-30-24 solo para el Cerebro.** Es una propuesta: falta comprarla y medirla.

| Fuente, 24 V 20 A | Eficiencia | Ancho | Reserva | En sobrecarga | Contacto «24 V bien» |
|---|---|---|---|---|---|
| [NDR-480-24](https://www.meanwell-bg.com/files/M2017H1/NDR-480-SPEC.PDF) (la anterior) | 92.5 % | 85.5 mm | 105-130 % | Se apaga a los ~3 s; hay que cortar la red para que vuelva | No aparece |
| [SDR-480-24](https://www.jameco.com/z/SDR-480-24-MEAN-WELL-24V-20A-480W-AC-to-DC-DIN-Rail-Power-Supply_2094944.html) | 94 % | 85.5 mm | Sin confirmar | Sin confirmar | Sin confirmar |
| **[XDR-480-24](https://www.meanwell.co.uk/assets/pdf/XDR-480.pdf)** | **95.5 %** | **48 mm** | **Hasta 200 %, 5 s** | Limita la corriente; en corto reintenta | **Sí, por relé** |
| [PULS CP20.241](https://products.pulspower.com/us/cp20-241.html) | 95.6 % | Sin confirmar | 120 % | Sin confirmar | Sin confirmar |
| [Delta DRV-24V480W1PN](https://www.mouser.com/datasheet/2/632/Datasheet_DRV_24V480W1PN-1539579.pdf) | Sin confirmar | Sin confirmar | 150 %, 5 s | Sin confirmar | Sin confirmar |

Por qué: arranca motores y bobinas sin que baje el voltaje, avisa con un contacto, calienta menos y deja lugar para la segunda fuente. En contra: solo vimos UL 61010 en la variante -24PI, y a 120 V la reserva puede ser menor que a 230 V.

**Por qué dos fuentes.** Una fuente electrónica limita su corriente, así que a menudo no alcanza a disparar un interruptor: baja el voltaje de todos ([guía E-T-A](https://www.e-t-a.co.uk/fileadmin/user_upload/Ordnerstruktur/pdf-Data/Broschures_Magazines_etc/Broschures/Broschures_en/B_DC24V_systeme_en.pdf)). Uno tipo C pide de 5 a 10 veces su corriente ([controlcabinet.eu](https://controlcabinet.eu/protection/24vdc-mcb/)): 100 A o más para nuestros QF2 y QF3 de 20 A. **La XDR da 40 A: tampoco basta.** Por eso QF2 y QF3 sirven para separar el circuito, pero no garantizan un corte rápido.

Los sensores quedan en la fuente grande, detrás de F2: ahí un corto sí tiene corriente de sobra para quemar un fusible de 2 A. En la chica, de 1.5 A, F1 solo sirve para desconectar; la fuente se limita sola.

**Siguiente mejora:** protección electrónica por ramal. [PULS PISA11.410](https://products.pulspower.com/us/pisa11-410.html) corta un corto en unos 8 ms y da 4 × 10 A; [Phoenix CBMC E4](https://www.phoenixcontact.com/en-us/products/device-circuit-breakers-cbmc-e4-24dc1-4a-s-r-1065727) da cuatro canales con aviso. El Fuerza pide 10 A y quedaría en el límite, así que se pregunta al taller antes de elegir.

**Si el proceso no puede parar:** un módulo de respaldo cubre cortes de luz; uno de redundancia, la falla de una fuente ([Siemens](https://www.siemens.com/us/en/products/automation/power-supply/add-on-modules.html)). No van en el tablero base.

## Otros PLC

| | Entradas y salidas base | Alimentación | Comunicación | Certificado |
|---|---|---|---|---|
| **Cerebro + Fuerza** | 20 DI, 16 DO, 4 AI | 10-30 V el Cerebro; 24 V el Fuerza | Modbus TCP y RTU | **No. Sin fabricar** |
| [Siemens S7-1200 G2, 1212C](https://assets.new.siemens.com/siemens/assets/api/uuid:fc51c945-bda9-4356-b707-76960b699de6/SIMATIC-S7-1200-G2-Migration-overview.pdf) | 8 DI, 6 DO, 2 AI | 24 V nominal | PROFINET | Producto comercial |
| [Siemens LOGO! 8.4](https://www.mouser.de/new/siemens/siemens-logo-8-4-logic-modules/) | 8 DI; crece a 24 DI, 20 DO, 8 AI | Según modelo | Ethernet, MQTT | Producto comercial |
| [CLICK PLUS](https://cdn.automationdirect.com/static/specs/cutsheet/c2-01cpu-2_cutsheet.pdf) | Por módulos | 24 V CC | Modbus, EtherNet/IP, MQTT | Producto comercial |
| [Arduino / Finder Opta](https://core-electronics.com.au/media/erp/files/be/afx00001-afx00002-afx00003-datasheet-be3414af.pdf) | 8 DI o AI, 4 relés de 10 A | 12-24 V | Modbus TCP; RTU según modelo | CE y cULus |

**Donde proponemos algo distinto:** pantalla incluida, ocho salidas de potencia con corriente medida y corte por canal, y tarjetas de sensor que se reconocen solas.

**Donde ellos ganan hoy:** están certificados, existen, tienen soporte, repuestos y lenguajes IEC 61131-3 completos. Para una planta que arranca mañana, se compra uno de ellos. El nuestro sirve ahora para aprender, simular y hacer pilotos vigilados.

**Lo que conviene copiar, en orden:** certificación, MQTT, un programa de PC con lenguajes de la norma, y expansión probada en campo.

## Sensores

| Sensor | ¿Entra directo? | Dónde | Cuidado |
|---|---|---|---|
| PNP de 3 hilos, 24 V | Sí | I1 a I12 | COM va al 0 V del sensor |
| NPN | No | — | Relé o módulo que invierta |
| Contacto seco | Sí | Entre +24 V y la entrada | Para paro, contacto cerrado |
| **De 2 hilos** | **Con una resistencia** | Entrada y COM | Ver cálculo |
| 0-10 V | Sí | A1 a A4 | La entrada pide 32 kΩ |
| 4-20 mA de 2, 3 o 4 hilos | Sí, con su puente | A1 a A4 | 24 V directos queman la resistencia de 150 Ω |
| PT100 | Con AP Sense Temperatura | Sense 8 | 3 hilos quita el error del cable |
| Termopar | No | — | Transmisor a 4-20 mA |
| Caudalímetro o contador | Con AP Sense Pulso | Puertos 1 a 3 | Solo esos cuentan rápido |
| Celda de carga, agua, corriente | Con su tarjeta | Sense 8 | Calibrar antes de usar |
| Modbus RTU | Sí | RS-485 | `MBM 9600 8N1` es lo más común en sensores chicos |
| IO-Link | Como encendido o apagado | I1 a I12 | Sus datos completos piden un maestro con Modbus |

### Sensores de dos hilos

Aun apagados dejan pasar corriente: hasta 0.8 mA en [Omron](https://www.ia.omron.com/data_pdf/guide/41/proximity_tg_e_5_1_3-4%28further_info%29.pdf) y [Panasonic](https://na.industrial.panasonic.com/products/sensors/industrial-sensors/lineup/inductive-proximity-sensors/series/71639), y 1.5 mA en un modelo de [Telemecanique](https://www.telemecaniquesensors.com/dk/en/product/reference/XS2M18MA250). Los dos primeros piden al menos 3 mA encendidos.

Nuestra entrada, calculada con sus resistencias (6.6 kΩ en serie y 2.2 kΩ en paralelo con el optoacoplador): apagada segura abajo de 0.5 mA, encendida segura arriba de 1.2 mA. Son estimaciones, no mediciones. **Con 0.8 mA queda en duda y con 1.5 mA se lee encendida.**

Solución: **2.2 kΩ, 1 W, entre la entrada y COM.** Con 1.5 mA quedan 3.3 V, que se leen como apagado; encendido pasan unos 14 mA. Disipa 0.26 W a 24 V. Lo más fácil es comprar el sensor de 3 hilos.

### Transmisores de 4-20 mA de dos hilos

El voltaje que sobra para el transmisor es el de la fuente menos la caída en 150 Ω y en el cable. Con 21 mA, 24 V y 100 m de 18 AWG quedan **20.8 V** (calculado). La regla está en [TI SLAA866](https://ti.com/lit/pdf/SLAA866). El 0 V de la entrada es común: dos transmisores alimentados por fuentes distintas pueden necesitar un aislador.

### PT100 o termopar

Una PT100 clase B tiene ±(0.3 + 0.005·t) °C: ±0.8 °C a 100 °C ([WIKA](https://blog.wika.com/en/knowhow/pt100-in-class-b-oder-f-03-what-does-iec-60751-say/)). El termopar aguanta más temperatura y golpes, con menos exactitud ([WIKA](https://blog.wika.com/us/knowhow/rtd-vs-thermocouple-when-to-use-each-product/)).

### IO-Link

Sin maestro, el sensor trabaja como uno común ([Electronic Design](https://www.electronicdesign.com/technologies/embedded/article/21800926/whats-the-difference-between-io-link-and-discrete-sensor-interfaces)). No haremos un maestro propio por ahora: no encontramos un programa libre maduro para nuestro chip.

## Falta comprobar

- Hoja completa de la XDR-480-24: bornes, contacto, corriente de arranque, listado y reserva a 120 V.
- Precio y existencias.
- Medir umbral y consumo de las entradas en una placa real.
- Los tiempos de reintento de la fuente en el laboratorio son supuestos.
