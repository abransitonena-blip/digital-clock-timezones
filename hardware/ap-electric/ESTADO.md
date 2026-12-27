# Estado de cada placa

> Generado por `python3 tools/estado.py` con la evidencia del repositorio. **No se edita a mano.** Qué pide cada etapa: [PROCESO.md](PROCESO.md).

**22 placas · 22 verificadas por software · 0 probadas en banco · 0 certificadas.**

| Placa | Línea | Etapa cumplida | Sigue | ERC / DRC / sin unir | Pedido | Caja | Guía de banco |
|---|---|---|---|---|---|---|---|
| [7R Tour](7r-tour/LEEME.md) ⚡ | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | aparte | [sí](PUESTA_EN_MARCHA.md) |
| [AP PLC Cerebro](plc_cerebro/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP PLC Fuerza](plc_fuerza/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP PLC C24 rev A](plc/LEEME.md) (relevada por AP PLC C24 rev B) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP PLC C24 rev B](plcb/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Rack 16](rack16/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Rack IN16](in16/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Rack AI8](ai8/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Rack LED8](led8/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Rack RL4](rl4/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Relé 16](rl16/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Sense 8](sen8/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Sense Agua](sense_agua/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Sense Peso](sense_peso/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Sense Temperatura](sense_temp/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Sense Pulso](sense_pulso/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Sense Corriente](sense_corriente/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [AP Rack AO4](ao4/LEEME.md) | Industrial | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | falta |
| [Home Cerebro](home_cerebro/LEEME.md) | Home | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | [sí](BANCO_HOME.md) |
| [Home Potencia Mini](home_potencia_mini/LEEME.md) ⚡ | Home | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | 3D comprobada | [sí](BANCO_HOME.md) |
| [Home Potencia](home_potencia/LEEME.md) ⚡ | Home | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | sin caja | falta |
| [AP Home (una pieza)](home/LEEME.md) ⚡ (relevada por Home Cerebro) | Home | 2 · Verificado por software | Revisado por una persona | 0 / 0 / 0 | sin errores | aparte | falta |

⚡ = toca la red de 127 V: su banco lo hace una persona competente.

## Cómo leerlo

- «Verificado por software» quiere decir que los archivos son coherentes entre sí. **No quiere decir que la placa funcione**: ninguna se ha fabricado mientras la columna no diga lo contrario.
- De la etapa 3 en adelante se avanza con un registro en `banco/registros/` (copiar `banco/PLANTILLA.json`), con responsable, fecha, evidencia y mediciones con su instrumento.
