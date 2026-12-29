# El Cerebro y el Fuerza juntos, y con muchas más entradas y salidas

> **CONCEPTO.** Los diseños cierran por software y el programa pasa sus pruebas en la computadora. Nada está fabricado, impreso, medido ni certificado.

![Tablero ampliado](blender/renders/tablero/ampliado.jpg)

## Cuánto maneja

| Equipo | Entradas digitales | Salidas | Analógicas |
|---|---|---|---|
| [PLC Cerebro](plc_cerebro/) | 12 | 8 a transistor | 4 |
| [PLC Fuerza](plc_fuerza/) | 8 | 8 de potencia | 8 corrientes de sus salidas |
| **Los dos juntos** | **20** | **16** | **12** |
| [AP Relé 16](rl16/LEEME.md) | 8 | 16 relés | 0 |
| [AP Sense 8](sen8/LEEME.md) | 8 | 0 | 8 sensores |
| **Tablero ampliado** | **36** | **32** | **20** |

El Cerebro lo ve como un solo equipo: E1 a E36, Q1 a Q32 y A1 a A20, numerados en el orden del cable. La cadena acepta hasta 16 módulos. También sirven los de la familia Rack: [IN16](in16/LEEME.md) suma 16 entradas y [AI8](ai8/LEEME.md) suma 8 analógicas de 0-10 V o 4-20 mA.

## Sensores AP Sense

| Tarjeta | Qué lee | Para qué |
|---|---|---|
| [Agua](sense_agua/LEEME.md) | 4 niveles con electrodos | Cisternas, tanques y fugas |
| [Peso](sense_peso/LEEME.md) | Celda de carga | Peso, fuerza y dosificación |
| [Temperatura](sense_temp/LEEME.md) | PT100 | Hornos, cuartos fríos y tuberías |
| [Pulso](sense_pulso/LEEME.md) | Caudalímetro, inductivo o contador | Litros, piezas y vueltas |
| [Corriente](sense_corriente/LEEME.md) | Pinza de 1 V | Saber si un motor trabaja y cuánto pide |

Cada tarjeta guarda en su memoria qué es, su número de serie y su calibración. Se enchufa y el equipo la reconoce. Si se quita o se daña, marca falla; nunca la lee como cero.

### Depender de la marca sin atrapar al cliente

- **Lo propio:** puerto AP SENSE, ficha de identidad, calibración guardada en la tarjeta, cajas y programa.
- **Lo abierto:** Modbus TCP, Modbus RTU por RS-485 (el Cerebro pregunta o responde, según se configure), entradas de 12-30 V, 0-10 V y 4-20 mA. Un sensor NPN no entra directo: pide uno PNP o un relé intermedio. La compatibilidad con cada marca está por probar.
- La memoria identifica; **no bloquea** tarjetas de otros. El motivo para comprar la nuestra debe ser que se conecta y funciona, no que la otra se niegue.

## Procesos listos en [AP Laboratorio](laboratorio/LEEME.md)

- **Dosificar por peso:** llena una tolva hasta el peso pedido.
- **Cuarto de bombas:** nivel, caudal y consumo de dos bombas que se turnan.
- **Horno de secado:** temperatura con ventilador, resistencias y alarma.
- **Horno con PID:** temperatura estable y autoajuste.
- **Presión constante:** bomba con variador por Modbus.

## Cómo se sostiene en el gabinete

Gabinete de 600 × 1000 × 250 mm con platina de 540 × 940 mm y cinco rieles DIN de 35 mm. Se arma en la mesa y se mete completo.

| Riel | Lleva |
|---|---|
| 1 | Desconectador, protecciones, fuente y tierra |
| 2 | PLC Cerebro y PLC Fuerza |
| 3 | Contactores y bornas |
| 4 | AP Relé 16 y AP Sense 8 |
| 5 | Las cinco tarjetas AP Sense y la regleta X4 |

1. **Riel atornillado a la platina**, nunca solo a la lámina de la puerta o del fondo.
2. **Dos clips por módulo**, con 4 tornillos M3 ([AP-ACC-026](accesorios/LEEME.md)). Las tarjetas AP Sense llevan uno corto (AP-ACC-053).
3. **Topes en los extremos** de los rieles 4 y 5 (AP-ACC-008), para que nada se recorra.
4. **Canaleta arriba y abajo** de cada fila. El cable se sujeta en la canaleta o con brida; el conector no debe cargar su peso.
5. **Prensaestopas abajo** para todo cable que sale a campo.
6. El Fuerza va separado del riel con sus dos patas, para que el disipador tenga aire.

El clip impreso entra **por la punta del riel**: para sacar un módulo de en medio hay que recorrer los vecinos. Para el producto final conviene un clip metálico con resorte, por elegir y probar con vibración.

Al relé 16 y al Sense 8 los cuida el fusible F2 de 2 A del tablero. Las 16 bobinas piden cerca de 0.13 A (el módulo completo, con su circuito, cerca de 0.23 A) y los ocho puertos hasta 0.8 A en total, por cálculo. El fusible F3, también de 2 A, alimenta ocho válvulas de 24 V de hasta 0.2 A cada una; los otros ocho relés quedan como contactos secos.

## Qué revisa el programa

`accesorios/hibrido.py` comprueba que los 31 aparatos, canaletas y topes no choquen y quepan en la platina. `accesorios/ensamble.py` comprueba que cada placa entre en su caja y que sus conectores queden libres. No revisan peso, vibración, radios de doblez ni distancias eléctricas de norma.

## Qué falta

1. Fabricar una de cada placa y probarla.
2. Calibrar cada sensor con un patrón: los valores de fábrica son solo un punto de partida.
3. Cotizar con un taller los [planos del tablero ampliado](tablero/LEEME.md), en español e inglés.
4. Revisar el calor del gabinete grande con las cargas reales.
5. Que un taller autorizado confirme montaje, protecciones y calibres.
