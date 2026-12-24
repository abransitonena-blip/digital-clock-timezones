# Banco de AP Home: Cerebro + Potencia Mini

> **Procedimiento propuesto, sin ejecutar.** No existe ninguna placa física. Las metas son de diseño (hojas de datos y cálculo); no son mediciones. Primero va la etapa 3 de [PROCESO.md](PROCESO.md): que otra persona revise el esquema y la placa con [REVISION_HOME.md](REVISION_HOME.md).

**La idea clave:** la fuente de 127 V (PS1) se suelda **al final**. Así el cerebro, el cable, el relé y el programa se prueban completos con los 5 V del USB, sin nada peligroso conectado.

## 1. Qué pedir

Todo está en `banco/AP_HOME_BANCO.zip` (`python3 tools/paquete_banco.py` lo rehace).

| Qué | Cuánto | Archivo |
|---|---|---|
| Placa Cerebro, montaje SMD | 5 placas, 2 armadas | `1_pedir/AP_HOME_CEREBRO_*` |
| Placa Potencia Mini, montaje SMD | 5 placas, 2 armadas | `1_pedir/AP_HOME_POT_MINI_*` |
| Piezas de patas para soldar a mano | para 2 juegos y repuesto | `1_pedir/COMPRAS.csv` |
| Cajas, tapas y botón en 3D | 1 juego | `2_imprimir/*.stl` |

Antes de pagar: correr `python3 tools/revisar_pedido.py` y revisar en «Component Placement» de JLCPCB la orientación de D1 y OK1 (Mini) y de D2, D3, D4, U1 y U2 (Cerebro). Confirmar existencias.

**Al recibir,** antes de soldar: poner la fuente HLK-2M05 y el relé HF46F-G sobre sus agujeros. Sus huellas se dibujaron a partir de la hoja de datos y nunca se han comparado con la pieza.

## 2. Herramienta

Multímetro, cautín, cable USB-A con las cuatro puntas sueltas, computadora con un terminal serie. Para la parte E: medidor de aislamiento, transformador de aislamiento, interruptor diferencial, fusible y una persona competente.

## 3. Pruebas

Anotar cada valor con el instrumento. **Si un paso falla, parar.**

### A. Sin energía

| # | Prueba | Meta |
|---|---|---|
| A1 | Cerebro: resistencia entre J1-1 (5 V) y J1-2 (0 V), y entre 3.3 V (C4) y 0 V | Sin corto |
| A2 | Mini: soldar J1, J2, J4, K1 y RV1. **PS1 no se suelda todavía** | — |
| A3 | Mini: continuidad entre L (J1-1) y LS (J2-1) | Abierto (relé en reposo) |
| A4 | Mini: continuidad de cada borne de red (L, N, LS, SW) a cada pata de J4 | Abierto en las 16 combinaciones |
| A5 | Cable de 4 hilos: 1 con 1, 2 con 2, 3 con 3, 4 con 4 | Sin cruces |

### B. Cerebro solo, con USB

Cable USB al conector J3: **1 = rojo (5 V), 2 = blanco (D−), 3 = verde (D+), 4 = negro (0 V)**. Confirmar los colores con el multímetro antes de conectar.

| # | Prueba | Meta |
|---|---|---|
| B1 | Tensión en J1-1 respecto a J1-2 | 4.5 a 5.0 V (el USB menos la caída de D4) |
| B2 | Tensión en C4 | 3.3 V ± 5 % |
| B3 | Programar: mantener el botón al conectar el USB (entra al modo de carga) y `python -m esptool --chip esp32c3 write_flash 0x0 APControl_completo_0x0.bin` | Termina sin error |
| B4 | Reconectar y abrir el terminal a 115200 | Escribe versión, «AP Home», «1 canales» e identificador |
| B5 | Escribir `?` | Responde un texto JSON con `"placa":"AP Home"` |
| B6 | Escribir `C 1 1` y después `C 1 0` | `"s"` pasa a 1 y a 0; el LED verde lo sigue; J1-3 mide ~3.3 V y 0 V |
| B7 | Toque corto al botón | Cambia el estado |
| B8 | Unir un momento J1-4 con J1-2 (simula el apagador) | `"e"` pasa a 1; según la configuración puede cambiar también la salida |
| B9 | Desconectar y reconectar el USB con la salida encendida | Arranca apagado; J1-3 no da pulsos (mejor con osciloscopio) |
| B10 | `CLAVE` y luego `WIFI AP` | Muestra la clave de 8 dígitos y abre la red `APElectric-…` |

`TEST` no aplica: esa autoprueba es solo de la 7R Tour y aquí contesta que no.

### C. Cerebro + Mini, sin fuente de 127 V

Con **PS1 todavía sin soldar**, unir las dos placas con el cable. El USB alimenta también al relé.

| # | Prueba | Meta |
|---|---|---|
| C1 | Tensión en J4-1 de la Mini, con el relé apagado y encendido | 4.5 V o más en los dos casos |
| C2 | `C 1 1` | Se oye el relé; L y LS quedan unidos, menos de 0.5 Ω descontando las puntas |
| C3 | `C 1 0` | L y LS abiertos |
| C4 | 200 cambios seguidos | Los 200 responden |
| C5 | Quitar el cable con el relé encendido | El relé se abre (R1 lo mantiene apagado) |
| C6 | Alcance de Wi-Fi con el cerebro en su caja y al lado de una caja metálica | Anotar la señal; no hay meta todavía |

### D. Montaje

Imprimir caja, tapa y botón. Comprobar que la placa entra sin forzar, que los cables llegan a los bornes y que el botón y las luces funcionan con la tapa puesta. En la Mini usar **tornillos de nailon M3 × 6**.

### E. Con 127 V: solo una persona competente

El plástico de una impresora común **no** está ensayado contra fuego. Para esta parte la Mini va en una caja de registro cerrada, no en la caja impresa sola.

| # | Prueba | Meta |
|---|---|---|
| E1 | Desenergizado: soldar PS1 y repetir A3 y A4 | Igual que antes |
| E2 | Aislamiento a 500 V CC entre los bornes de red unidos y las 4 patas de J4 unidas | La fija quien prueba; propuesta: más de 10 MΩ |
| E3 | **USB desconectado y prohibido desde aquí.** Alimentar con transformador de aislamiento, fusible y diferencial, sin carga | J4-1 entre 4.75 y 5.25 V |
| E4 | Encender y apagar por Wi-Fi una lámpara de 60 W o menos | Responde; nada se calienta de forma anormal |
| E5 | Fase en SW (J2-2) | `"e"` cambia |
| E6 | Lámpara encendida 4 horas en la caja cerrada | Temperatura de PS1, K1 y bornes; PS1 trabaja hasta 60 °C de ambiente según su hoja |

**La carga máxima no está determinada.** El 10 A del relé es de su hoja, no de este equipo.

## 4. Registrar

Copiar `banco/PLANTILLA.json`, llenar un registro por unidad y correr `python3 tools/estado.py`. El Cerebro pasa de etapa con A y B. La Mini necesita también C y E. Un «parcial» se guarda, pero no la hace avanzar.
