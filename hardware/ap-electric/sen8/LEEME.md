# AP Sense 8 rev A (CONCEPTO)

![render](vistas/AP_SEN8_render_perspectiva.png)

Módulo con **8 puertos para tarjetas AP Sense**: agua, peso, temperatura, pulso y corriente. Se une a la cadena [AP LINK](../AP_LINK.md) como tipo 11. Cada tarjeta dice quién es y trae su calibración.

> **Estado: CONCEPTO.** Cierra por software (ERC 0, DRC 0, sin pistas sin unir, paridad 0). Nada fabricado, medido ni certificado.

| | |
|---|---|
| Puertos | 8 JST XH de 6 patas: 24 V, 5 V, 0 V, SDA, SCL y PULSO |
| Protección | Dos rearmables de 100 mA y un supresor por puerto |
| Selector | TCA9548A en 0x71: cada puerto es una rama aparte, así que las tarjetas pueden repetir dirección |
| Contar rápido | Puertos 1, 2 y 3. En los demás PULSO solo dice si está activo |
| Lo que entrega | 8 analógicas de 0 a 10 y 8 entradas digitales |
| Alimentación | 12-30 V CC. El pin de 24 V de los puertos repite la entrada |
| Tamaño | 176 × 100 mm, misma caja y mismo riel |

| Tarjeta | Mide |
|---|---|
| [AP Sense Agua](../sense_agua/LEEME.md) | 4 niveles de agua o fuga |
| [AP Sense Peso](../sense_peso/LEEME.md) | Peso o fuerza con celda de carga |
| [AP Sense Temperatura](../sense_temp/LEEME.md) | PT100 |
| [AP Sense Pulso](../sense_pulso/LEEME.md) | Caudal, piezas o vueltas |
| [AP Sense Corriente](../sense_corriente/LEEME.md) | Consumo de un motor con pinza |

## Qué es nuestro y qué queda abierto

El conector, la ficha de identidad y la calibración son de AP Electric: el equipo reconoce la tarjeta sin configurar nada y avisa si falta. La memoria **identifica, no es una cerradura**. El PLC sigue hablando Modbus TCP y Modbus RTU, para que el cliente pueda conectar equipos de otras marcas.

## Límites

- Cable de hasta 1 m por diseño; el largo real está por probar.
- Los puertos no están aislados entre sí ni de la fuente.
- Una tarjeta quitada o dañada marca falla; nunca se lee como 0.
- No es una función de seguridad.

Archivos: `kicad/` · `gen/make.py` · `fabricacion/` · `vistas/`.
