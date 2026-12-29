# Base científica del programa

Qué modelos y normas usa el PLC Cerebro, de dónde salen y hasta dónde valen.

> **Cómo se leyeron las fuentes.** Muchos documentos originales no se pudieron abrir desde el entorno de trabajo. Los datos salen de extractos de búsqueda que citan esos documentos. Antes de fabricar hay que confirmarlos en el original. Nada se ha medido en una placa.

## Lo que está integrado

| Tema | Modelo o norma | Dónde se usa |
|---|---|---|
| Ajuste del lazo | **SIMC** (Skogestad, 2003) | `regula.h` |
| Autoajuste | Prueba de **relé** (Åström y Hägglund, 1984) | `regula.h` |
| Saturación | Retrocálculo de la integral | `regula.h` |
| Falla del transmisor | **NAMUR NE 43** | `proceso.h` |
| Retardo y zona muerta de alarmas | **EEMUA 191**, ISA-18.2 | `proceso.h` |
| Equipos de otras marcas | **Modbus RTU** V1.02 | `maestro.h` |
| Bomba con variador | Leyes de afinidad | `laboratorio/lab.cpp` |

### Lazo PID

- **Regla SIMC:** `Kc = τ / (k (τc + θ))` y `Ti = min(τ, 4(τc + θ))`, con `τc = θ`. `k` es la ganancia, `τ` la constante de tiempo y `θ` el retraso. [Skogestad, *Probably the best simple PID tuning rules*](https://skoge.folk.ntnu.no/publications/2003/tuningPID/) · [versión mejorada](https://skoge.folk.ntnu.no/publications/2012/skogestad-improved-simc-pid/old-submitted/simcpid.pdf)
- **Por qué esa y no Ziegler-Nichols:** Ziegler-Nichols resulta agresiva en procesos lentos ([Shamsuzzoha y Skogestad](https://skoge.folk.ntnu.no/publications/2010/shamsuzzoha_pid_jpc/jpc-article.pdf)). En una [comparación sobre un sistema de temperatura real](https://www.academia.edu/24869810/Comparing_PI_Tuning_Methods_in_a_Real_Benchmark_Temperature_Control_System), la de Skogestad fue la más efectiva.
- **Autoajuste:** la salida sube y baja y el proceso oscila poco. El método clásico calcula `Ku = 4h / (πa)` ([Cambridge](https://assets.cambridge.org/97811070/58712/excerpt/9781107058712_excerpt.pdf) · [Hägglund y Åström](https://lup.lub.lu.se/search/ws/files/48381659/TFRT_7398.pdf)). El nuestro mide pendientes y retraso y aplica SIMC. **Esa variante es nuestra:** solo está comprobada contra plantas simuladas.
- **Otros detalles:** la derivada se toma de la medida, filtrada, para que un cambio de consigna no golpee la salida. Se estudió [Arduino-PID-Library](https://github.com/br3ttb/Arduino-PID-Library) como referencia; el código se escribió desde cero.
- **Salida repartida:** con un ciclo de 10 s, 40 % son 4 s encendido. Los ciclos cortos piden relé de estado sólido; un relé mecánico se gasta ([Omega](https://it.omega.com/temperature/z/pdf/z110-114.pdf)).

### Señal 4-20 mA

NE 43 reserva de 3.8 a 20.5 mA para medir. Por debajo de 3.6 o por encima de 21 mA el transmisor avisa que falló ([Baumer](https://media.baumer.com/mamfile_1820890.pdf) · [Beckhoff](https://infosys.beckhoff.com/content/1033/el3751/1607529995.html)).

### Alarmas

| Medida | Retardo | Zona muerta |
|---|---|---|
| Temperatura | 60 s | 1 % |
| Presión | 15 s | 2 % |
| Flujo | 15 s | 5 % |
| Nivel (se pide con `N`) | 60 s | 5 % |
| Otra | 3 s | 1 % |

Las cuatro primeras son puntos de partida de EEMUA 191 ([*Optimal Alarm Design*](http://congres.cran.univ-lorraine.fr/2009/Safe%20Process%202009/data/papers/ThA3-03.pdf) · [Rockwell](https://literature.rockwellautomation.com/idc/groups/literature/documents/wp/proces-wp013_-en-p.pdf)). Quien conoce el proceso debe ajustarlas. La última es nuestra. Una alarma con 60 s de retardo **no protege**: el corte va en el programa y en un termostato aparte.

### Modbus y variadores

- Pausas entre tramas según la [guía serie V1.02](https://modbus.org/modbus-specifications). Esperamos 0.5 s y hacemos tres intentos: menos que el segundo que sugiere la guía, por decisión nuestra.
- El laboratorio simula un variador con los registros del SINAMICS V20: 40100 marcha, 40101 velocidad, 40110 estado y 40111 velocidad real ([manual](https://www.manualslib.com/manual/1203313/Siemens-Sinamics-V20.html?page=142)). El variador real debe tener activo su propio paro por falta de comunicación.

### Bomba

El caudal va con la velocidad, la presión con su cuadrado y la potencia con su cubo ([DOE](https://www.energy.gov/sites/prod/files/2014/05/f16/variable_speed_pumping.pdf)). El cubo solo vale con poca presión fija. **Con presión constante no se cumple**, así que no prometemos un ahorro.

## Lo que dio la simulación

| Prueba | Resultado |
|---|---|
| Horno, todo o nada contra PID | Varía 23.7 °C contra 0.4 °C, pero el PID enciende 180 veces en 30 min y el otro 11 |
| Horno, autoajuste | Termina en 11 min; después se aparta 0.3 °C |
| Presión, cambio de consumo | Se mueve 0.84 bar y vuelve a 3 bar |
| Variador sin comunicación | Avisa en 1.6 s y la bomba para |

Son modelos con valores supuestos. Un horno real tiene otros números.

## Contradicciones que se quitaron

- «Entra casi cualquier sensor industrial»: un sensor NPN no entra directo.
- Relé 16: 0.13 A son las bobinas; el módulo completo pide cerca de 0.23 A.
- El RS-485 del Cerebro ya puede preguntar; antes solo respondía, aunque se decía que recibía equipos de otras marcas.
- Una sola regla de 3 s para todas las alarmas, y 21 mA leídos como 106 %.
- El laboratorio decía 15 pruebas en un lugar y 21 en otro. Hoy son 29.

- El Cerebro colgaba del mismo ramal que el Fuerza: un corto lo apagaba y nadie avisaba. Ahora tiene su propia fuente.
- Dos interruptores de 20 A tras una fuente de 20 A se daban por protección contra cortos. Sirven para separar; ver [COMPARACION.md](COMPARACION.md#fuentes).

## Lo que no se integró

- **Corte anticipado al dosificar por peso:** solo encontramos patentes y artículos de fabricantes, no un estudio sólido.
- **Control predictivo o con redes neuronales:** no hay datos de un proceso real para ajustarlo ni para comprobarlo.
- **Ahorro de energía:** falta medir.
