# Cómo se conecta la familia AP Rack, y cuándo lleva disipador

> **Diseño, no producto terminado.** Nada de esto se ha fabricado, impreso ni medido. Las temperaturas son cálculo.

![Tres módulos en cadena](web/img/cadena.svg)

## Agregar etapas

1. **Alimentación en paralelo.** Cada módulo recibe su +V y 0 V de la misma fuente, por atrás. El cable AP LINK no lleva alimentación.
2. **AP LINK en cadena.** Un cable de 4 hilos, 1 a 1, de **SIGUE** a **ENTRA** del siguiente. Hasta 16 módulos.
3. **Se numeran solos** por el orden del cable. Las entradas y salidas siguen la cuenta: un Rack 16 y una RL4 dan Q1-Q16 y los relés Q17-Q20.
4. **Puentes de soldadura:** JP1 (120 Ω) solo en el último módulo; JP2 y JP3 solo en el primero.
5. Apagar antes de conectar. **Nunca** meter un cable de AP BUS (lleva 24 V) en AP LINK.

La fuente debe sumar el consumo de todos los módulos y de sus cargas.

## Qué es cada ventana

La RL4 tiene **5 ventanas grandes al frente y 5 atrás**; lo que se veía eran solo las del frente:

| Pared | Ventana | Para qué |
|---|---|---|
| Frente | 3 verdes | 8 entradas (I1-I8) y su común (COM): 9 tornillos, 3 por bloque |
| Frente | 2 blancas | ENTRA y SIGUE: la cadena AP LINK. No son entradas de sensores |
| Frente | 1 chica | USB, para programar |
| Atrás | 4 verdes | Un relé por bloque: NC, C, NA |
| Atrás | 1 blanca | Alimentación de 24 V |

- **NA** (normalmente abierto): cierra con C al activar el relé.
- **NC** (normalmente cerrado): está unido a C en reposo y se abre al activar.

¿Más entradas? La IN16 suma 16. La cantidad de cada módulo la fija su placa, no la caja.

El **AP Relé 16** tiene 8 ventanas de relés atrás (dos relés y su común por bloque) y 3 de entradas al frente. El **AP Sense 8** tiene 6 puertos atrás y 2 al frente, cada uno con su número; el cable de cada sensor entra en un solo sentido.

## Letreros y estampas

El texto de cada borne sale del circuito, así que la placa, la caja y la estampa dicen lo mismo.

- **Grabado** de 0.6 mm en la caja. `accesorios/letras/` trae el relleno para impresora de dos colores.
- **Estampas** a tamaño real en `accesorios/estampas/`, una hoja por módulo. Imprimir al 100 % en papel adhesivo y medir la línea de 100 mm.

## Disipador

| Módulo | ¿Lleva? | Por qué |
|---|---|---|
| RL4 | No | 1.6 W en bobinas: basta la tapa con ranuras AP-ACC-042 |
| Relé 16 | No | 3.2 W en bobinas (calculado) repartidos en toda la placa: tapa con ranuras AP-ACC-042 |
| IN16, AI8, AO4, Sense 8 | No | No manejan potencia |
| Rack 16 rev B | Opcional | Depende de la corriente por salida (tabla) |
| LED8, PLC C24 | Todavía no se puede | Sus placas no tienen las vías térmicas; el fusible sigue en 3 A |

Rack 16 rev B, tablero a 40 °C, salidas al mismo tiempo hasta el fusible de 7.5 A (`python3 accesorios/calor.py`):

| Corriente por salida | Salidas a la vez (fusible de 7.5 A) | Unión sin disipador | Unión con disipador |
|---|---|---|---|
| 0.5 A | 15 | 45 °C | 48 °C |
| 1.0 A | 7 | 62 °C | 60 °C |
| 1.5 A | 5 | 105 °C | 83 °C |
| 2.0 A | 3 | se dispara la protección | 112 °C (sin margen) |

**Regla de diseño:** hasta 1 A por salida, sin disipador. A 1.5 A conviene. A 2 A es obligatorio y queda sin margen: no se recomienda.

![Despiece del disipador](web/img/tienda/rack-16_disipador.jpg)

De arriba hacia abajo: placa → **almohadilla térmica aislante** de 3 mm → barra de aluminio de 137 × 13.5 × 6.35 mm → placa de aluminio de 182.4 × 106.4 × 3 mm. Usa la caja AP-ACC-043; los clips de riel van atornillados al aluminio.

**La almohadilla tiene que ser aislante.** El cobre bajo cada transistor es su salida: si toca el aluminio, las 16 salidas quedan en corto entre sí.

## La caja, según la función

| Función | Caja | Tapa |
|---|---|---|
| Normal | La de cada módulo | AP-ACC-028, cerrada |
| Relés o más corriente | La de cada módulo | AP-ACC-042, con ranuras |
| Rack 16 con disipador | AP-ACC-043 | AP-ACC-042 |
| PLC C24 | AP-ACC-030 | AP-ACC-031 |

## Lo que falta

- Los tornillos de las bornas se aprietan desde arriba: **hay que quitar la tapa para cablear**.
- Imprimir una caja y comprobar que los letreros chicos se lean y que cada ventana coincida.
- Medir temperatura con carga real antes de publicar cualquier corriente.
- Es una caja de prototipo: va dentro de un gabinete cerrado.
