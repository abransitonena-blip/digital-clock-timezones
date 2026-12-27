# AP Sense Agua rev A (CONCEPTO)

![render](vistas/AP_SENSE_AGUA_render_perspectiva.png)

Dice hasta dónde llega el agua con 4 electrodos y un común. Sirve para cisternas, tanques, cárcamos y detección de fugas.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Conexión | Cable de 6 hilos, 1 a 1, a un puerto del [AP Sense 8](../sen8/LEEME.md) |
| Memoria | M24C02 con modelo, serie, calibración y suma de comprobación |
| Tamaño | 50 × 50 mm. Va en su caja de riel DIN `caja_sense` |
| Medida | 4 pasos: 25, 50, 75 y 100 % |
| Electrodos | Corriente alterna de cerca de 1 kHz (sin medir): con corriente continua se corroen |
| Bornas | 1, 2, 3, 4 y COM |

## Límites

- Solo agua que conduzca. No sirve para agua destilada ni aceite.
- **No es apta para combustible** ni para lugares con riesgo de explosión.
- Los umbrales de fábrica son un punto de partida: hay que ajustarlos con el agua real.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
