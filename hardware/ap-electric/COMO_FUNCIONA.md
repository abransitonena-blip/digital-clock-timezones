# Cómo queremos que funcione

Versión visual: `laboratorio/web/funciona.html`. Estado: diseño y simulación. Nada está fabricado, medido ni certificado.

## El recorrido normal

1. **Llega la luz.** Pasa por el desconectador, el interruptor y el supresor.
2. **Dos fuentes la bajan a 24 V.** Una chica solo para el Cerebro; una grande para lo que consume: Fuerza, sensores, módulos y puerto.
3. **El Cerebro revisa.** Arranca con todo apagado, numera los módulos por el orden del cable y comprueba «24 V bien» en I10.
4. **Los sensores informan.** Encendido o apagado, 0-10 V, 4-20 mA, tarjetas AP Sense o equipos por Modbus.
5. **El programa decide.** Lógica, tiempos, horarios y lazos PID, siempre en el mismo orden: leer, decidir, escribir.
6. **El Fuerza actúa.** Enciende cargas de 24 V y contactores, mide cada salida y corta sola la que se pasa.
7. **La persona ve y ajusta.** Pantalla, red local y Modbus TCP hacia un sistema SCADA.

**Cada quien cuida lo suyo:** el Cerebro decide, el Fuerza se protege sin preguntarle, y si pierde al Cerebro se apaga.

## Qué pasa si algo falla

| Falla | Qué hace el equipo | Qué ve la persona | Cómo vuelve |
|---|---|---|---|
| Corto en una carga | El Fuerza corta solo esa salida | Alarma con su número | Apagar y encender esa salida |
| Corto en el cable del Fuerza o del puerto | Baja la fuente de fuerza; Fuerza, sensores y módulos se apagan. **El Cerebro sigue** | «Sin respuesta» y I10 apagada | Al quitar el corto, si la fuente se recupera sola |
| Se corta el cable de datos | Los módulos que siguen se apagan en cerca de 1 s | «Sin respuesta» | Al reconectar |
| Sensor de 4-20 mA roto | 3.6 mA o menos es falla, no medida | «Cable abierto» | Al reparar |
| Variador sin respuesta | El Cerebro avisa; el variador debe parar por su propia vigilancia | «Modbus sin respuesta» | Al volver la comunicación |
| Se va la luz | Todo se apaga | Pantalla apagada | Arranca solo y reconstruye la cadena |
| Falla la fuente del Cerebro | Se apaga el Cerebro y después el Fuerza | Pantalla apagada | Al cambiar la fuente |

Las respuestas se simularon en AP Laboratorio, menos la última, que se deduce del diseño. **Ninguna es una función de seguridad para personas.** Un paro de emergencia va aparte, cableado y elegido por una persona calificada.

## Qué cambió al revisar

El tablero anterior alimentaba al Cerebro desde el mismo ramal que el Fuerza. Un corto en ese cable apagaba también a quien debía avisar. Ver [COMPARACION.md](COMPARACION.md#fuentes).

Sigue pendiente: un corto en la lámpara de la puerta (salida Q1 del Cerebro) todavía puede bajar su fuente chica.
