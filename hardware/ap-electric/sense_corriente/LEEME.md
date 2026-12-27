# AP Sense Corriente rev A (CONCEPTO)

![render](vistas/AP_SENSE_CORRIENTE_render_perspectiva.png)

Mide cuánto consume un motor de corriente alterna con una pinza cerrada sobre un cable aislado.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Conexión | Cable de 6 hilos, 1 a 1, a un puerto del [AP Sense 8](../sen8/LEEME.md) |
| Memoria | M24C02 con modelo, serie, calibración y suma de comprobación |
| Tamaño | 50 × 50 mm. Va en su caja de riel DIN `caja_sense` |
| Pinza | Salida de **1 V**, por ejemplo una de 30 A = 1 V |
| Cálculo | Valor eficaz de la señal |
| Bornas | P1, P2 y malla |

## Límites

- **Nunca una pinza con salida en corriente**: abierta produce voltajes peligrosos.
- La red eléctrica no llega a la tarjeta. La pinza la coloca un electricista con el circuito apagado.
- No es un medidor para cobrar energía ni una protección del motor.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
