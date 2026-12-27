# AP Sense Peso rev A (CONCEPTO)

![render](vistas/AP_SENSE_PESO_render_perspectiva.png)

Lee una celda de carga de 4 hilos: peso de una tolva, fuerza de una prensa o tensión de un cable.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Conexión | Cable de 6 hilos, 1 a 1, a un puerto del [AP Sense 8](../sen8/LEEME.md) |
| Memoria | M24C02 con modelo, serie, calibración y suma de comprobación |
| Tamaño | 50 × 50 mm. Va en su caja de riel DIN `caja_sense` |
| Convertidor | NAU7802 de 24 bits, 10 lecturas por segundo |
| Celda | Una de 350 Ω o varias de 1 kΩ (alimentación de 3.3 V, 10 mA) |
| Bornas | E+, S+, S-, 0 V y malla |
| Calibración | `SEN p CERO` y luego `SEN p PATRON 20` con un peso conocido |

## Límites

- No es báscula legal para vender por peso.
- No es un limitador de carga: no la uses para proteger a personas.
- La exactitud depende de la celda y no está medida.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
