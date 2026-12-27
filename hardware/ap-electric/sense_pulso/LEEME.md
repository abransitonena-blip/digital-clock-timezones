# AP Sense Pulso rev A (CONCEPTO)

![render](vistas/AP_SENSE_PULSO_render_perspectiva.png)

Cuenta los pulsos de un caudalímetro, un sensor inductivo o un contador de 5 o 24 V.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Conexión | Cable de 6 hilos, 1 a 1, a un puerto del [AP Sense 8](../sen8/LEEME.md) |
| Memoria | M24C02 con modelo, serie, calibración y suma de comprobación |
| Tamaño | 50 × 50 mm. Va en su caja de riel DIN `caja_sense` |
| Señal | NPN con JP1 cerrado; PNP con JP1 abierto |
| Bornas | 24 V, S y 0 V; 5 V y 0 V para sensores de 5 V |
| Caudal | Valor de fábrica de 450 pulsos por litro, por ajustar al medidor real |

## Límites

- Para caudal va en los puertos 1, 2 o 3.
- El sensor puede tomar hasta 100 mA del puerto.
- La frecuencia máxima no está medida.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
