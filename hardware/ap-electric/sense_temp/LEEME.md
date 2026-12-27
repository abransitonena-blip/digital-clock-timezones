# AP Sense Temperatura rev A (CONCEPTO)

![render](vistas/AP_SENSE_TEMP_render_perspectiva.png)

Lee una sonda PT100 de 2 o 3 hilos: hornos, cuartos fríos, tanques y tuberías.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Conexión | Cable de 6 hilos, 1 a 1, a un puerto del [AP Sense 8](../sen8/LEEME.md) |
| Memoria | M24C02 con modelo, serie, calibración y suma de comprobación |
| Tamaño | 50 × 50 mm. Va en su caja de riel DIN `caja_sense` |
| Convertidor | NAU7802 de 24 bits en puente con resistencias de 0.1 % |
| Alcance de fábrica | -50 a 200 °C |
| Bornas | A (hilo suelto), B y 0 V (los dos del mismo color) |
| Corriente en la sonda | Cerca de 1 mA |

## Límites

- Con 2 hilos, la resistencia del cable se suma como error.
- No sustituye un termostato de seguridad de un horno o caldera.
- La exactitud no está medida.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
