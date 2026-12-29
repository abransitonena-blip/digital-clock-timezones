# AP Relé 16 rev A (CONCEPTO)

![render](vistas/AP_RL16_render_perspectiva.png)

Módulo de **16 relés** para la cadena [AP LINK](../AP_LINK.md), con 8 entradas de 12-30 V. Es el tipo 10. Se pone detrás del PLC Cerebro y del PLC Fuerza cuando faltan salidas.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Relés | 16 × Hongfa **HF46F/24-HS1** (LCSC C5116035), un contacto normalmente abierto |
| Bornas | 8 de 3 polos: **R1 · C · R2**, R3 · C · R4… Cada pareja comparte su común y está separada de las demás |
| Entradas | 8 de 12-30 V, iguales a las del AP Rack 16 |
| Alimentación | 24 V CC. Con los 16 relés cerrados, las bobinas piden cerca de 0.13 A (bobina de 2 880 Ω) y el módulo completo cerca de 0.23 A; las dos cifras son cálculo |
| Tamaño | 176 × 100 mm, misma caja y mismo riel que los demás módulos |
| Expansores | TCA9554 en 0x26 y 0x27: así lo reconoce el programa |

## Para qué sirve

Bobinas de contactor de 24 V, válvulas, torretas, pilotos y señales de marcha de otro equipo.

## Límites

- **Solo hasta 30 V.** El relé admite más según su hoja, pero la placa no tiene las distancias para red eléctrica.
- **No sirve para señales débiles.** La hoja del relé pide una carga mínima de unos 100 mA a 5 V.
- La corriente por contacto en la placa no está medida. Para cargas de 5 A o más usa el PLC Fuerza.
- Si se corta AP LINK, los 16 relés se abren en cerca de 1 s (simulado). No es una función de seguridad.
- Falta revisar a mano en JLCPCB la orientación de las piezas polarizadas.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
