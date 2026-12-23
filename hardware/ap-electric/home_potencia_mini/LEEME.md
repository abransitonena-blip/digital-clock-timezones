# AP Home POTENCIA MINI rev A (CONCEPTO)

La parte de **127 V CA** de AP Home en **45 × 44 mm** (la [POTENCIA](../home_potencia/LEEME.md) normal mide 55 × 68: esta ocupa el 53 % del área). Mismo circuito y mismo cable al [CEREBRO](../home_cerebro/LEEME.md); cambian el relé y la fuente.

> **Estado: CONCEPTO.** ERC 0, DRC 0 (con las reglas de aislamiento de red de 6.4 mm), 0 uniones pendientes, paridad 0 y pedido «sin errores». **Nada fabricado ni medido; sin certificación; el límite de carga está por determinar.** Instalación por una persona competente con el circuito desenergizado.

| | POTENCIA | POTENCIA MINI |
|---|---|---|
| Tamaño | 55 × 68 mm | **45 × 44 mm** |
| Relé | Omron G2RL-1A-E-HA (16 A 250 V CA resistivo) | Hongfa **HF46F-G/5-HS1**, C165255 (10 A 250 V CA resistivo, bobina 5 V 40 mA, 4000 V CA bobina-contacto) |
| Fuente | Mean Well IRM-03-5 (5 V 600 mA) | Hi-Link **HLK-2M05**, C209909 (5 V 400 mA) |
| Piezas | 12 tipos, 14 piezas | 12 tipos, 14 piezas; ~21 USD de cargo por 7 tipos Extended, o ~6 USD soldando a mano 6 piezas |
| Bornes | N, L, SW, LS | iguales |
| Cable | JST XH: 5 V · 0 V · RELE · SWO | igual, pata a pata (`tools/revisar_pines.py`) |

## Lo que se paga por el tamaño

- **Fuente con menos respaldo.** La hoja de Hi-Link dice que el diseño *cumple* requisitos UL/CE y deja la certificación al cliente. Además se contradice en el aislamiento: 3000 V CA en características y 2500 V CA en seguridad. Tómese el menor hasta ensayarlo. Trabaja hasta 60 °C: dentro de una caja cerrada hay que medir la temperatura.
- **Relé con contactos AgNi.** El fabricante recomienda AgSnO2 para el pico de encendido de las lámparas. Esa variante (HF46F-G/5-HS1T, C185872) tiene la misma huella, pero LCSC marcaba 0 existencias. **Para focos LED o de filamento conviene la «T»**; con la AgNi el contacto puede pegarse.
- **Fusible.** Lleva el T2A de la placa normal; la hoja de la HLK-2M05 sugiere uno lento de 1 A. Falta decidirlo con la corriente de arranque medida.
- **Sin filtro EMI.** Para certificar, Hi-Link pide capacitor X y choque de modo común; no caben en esta placa.

## ¿Cabe en la caja de la pared?

Comprobado con el modelo 3D (`accesorios/ensamble.py`), **no con piezas reales**. Con su caja aislante mide 49.6 × 59.8 × 29.2 mm.

| Caja de registro (medida publicada) | Resultado | Sobra (largo · ancho · fondo) |
|---|---|---|
| Chalupa 2 × 4 in, fondo 38 mm | Cabe **sola**, justa de ancho | 33 · 2.4 · 7.9 mm |
| Chalupa 2 × 4 in, fondo 48 mm | Cabe **sola** | 33 · 2.4 · 17 mm |
| Cuadrada 4 × 4 in, fondo 40 mm | Cabe con lugar al lado | 40 · 50 · 9.5 mm |

- **No cabe detrás de un apagador** en la misma chalupa: necesita su propia caja con tapa ciega, o una de 4 × 4.
- Los 2.4 mm de ancho no cuentan las orejas ni los conectores del tubo, que varían por marca. Medir la caja antes de comprar.
- Los cables salen por los lados cortos de la chalupa, donde sobran 33 mm en total.
- Medidas exteriores de [Home Depot México](https://www.homedepot.com.mx/b/electrico/conduit-cajas-y-accesorios/cajas-electricas-y-tapas?storeId=10351), [Syscom](https://www.syscom.mx/products/204001) y [Hubbell](https://www.hubbell.com/hubbellmexico/es_MX/c/191/p/1670113); se descuenta 1 mm de lámina por pared (supuesto).

Caja, tapa y botones: AP-ACC-037 a 041 en [accesorios](../accesorios/LEEME.md). Pruebas en orden: [BANCO_HOME.md](../BANCO_HOME.md).

## Límites

- **La caja impresa no es para dejarla con 127 V**: falta un material con flamabilidad ensayada y medir la temperatura con la tapa puesta (quedan 1.1 mm entre la fuente y la tapa).
- Dibujos de la fuente y del relé hechos a partir de sus hojas de datos (huellas propias en `tools/huellas/`): verificar con la pieza en la mano antes de pedir.
- Sin función de seguridad ni protección contra falla a tierra.

Regenerar (borra el ruteo y lo rehace): `bash tools/rutear_rapido.sh ap-electric/home_potencia_mini AP_HOME_POT_MINI` desde `hardware/`.
