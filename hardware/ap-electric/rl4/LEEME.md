# AP Rack RL4 rev B (CONCEPTO)

![render](vistas/AP_RL4_render_perspectiva.png)

Módulo de **4 relés de contacto seco** para la cadena [AP LINK](../AP_LINK.md), con las mismas 8 entradas de 12-30 V del [AP Rack 16](../rack16/LEEME.md). Se anuncia en la cadena como tipo 5 (4 salidas, 8 entradas).

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0, pedido sin errores) y el programa pasa sus pruebas en la PC. Nada fabricado ni medido.

| | |
|---|---|
| Relés | 4 × Omron **G2RL-1-E DC24**, conmutado (LCSC C6048328; bobina 24 V, ≈16.7 mA); cada bobina la maneja una salida protegida NCV8406A con diodo SS14 y LED, como en el Rack 16 |
| Contactos | Un bloque de 3 polos por relé, rotulado **NA · C · NC**. Pistas de 2.0 mm en las dos caras y tronco del común de 3 mm |
| Protección | Un supresor bidireccional SMAJ33CA entre NA y C y otro entre C y NC, contra la chispa de bobinas de CC |
| Calor | Las 4 bobinas suman 1.6 W (calculado): **no lleva disipador**; se usa la tapa con ranuras AP-ACC-042 |
| Entradas | 8 × LTV-217 de 12-30 V (igual que el Rack 16), TCA9554 0x22 |
| Alimentación | **24 V CC** (21.6 a 26.4 V por la bobina del relé), fusible mini de 3 A y supresor SMBJ33A |
| Tamaño | 176 × 100 mm, 2 capas, 2 oz |
| Piezas | 47 tipos, 170 piezas, todas con código LCSC verificado |

El programa lo reconoce solo: tiene el expansor 0x20 pero no el 0x21 del Rack 16. Con un Rack 16 al frente, los relés son Q17-Q20.

## Límites

- El relé tiene 16 A 250 VCA resistivo **según la hoja del fabricante**, pero la placa **no está diseñada ni validada para tensión de red** (sin distancias de aislamiento de red): usar solo cargas de hasta 30 V, como en el piloto del 7R Tour. La corriente por canal en la placa no está medida.
- El supresor recorta por encima de 33 V: es otra razón para no usar estos contactos con más de 30 V.
- El relé conmutado tenía pocas existencias en LCSC al revisarlo (diciembre de 2026). Los mismos agujeros aceptan el G2RL-1A-E (C231362), pero entonces **NC no funciona**.
- A 12 V la bobina de 24 V no cierra: el programa avisa si la tensión sale de ≈20-27.5 V.
- Sin aislamiento de AP LINK ni protección ESD en SENSE (ver [AP_LINK.md](../AP_LINK.md)).
- No es una función de seguridad: un relé de esta placa no sustituye un paro de emergencia ni un relé de seguridad.
- Falta revisar a mano en JLCPCB la orientación de las piezas polarizadas.

Archivos: `kicad/` · `gen/make.py` (hereda las piezas comunes del Rack 16) · `fabricacion/` · `vistas/`.

**Cambios de la rev B:** contacto NC, supresores, bornas de 3 polos y letreros de cada borne junto a su conector (salen del circuito, `tools/letreros.py`). La rev A queda en el historial de git; nunca se fabricó.
