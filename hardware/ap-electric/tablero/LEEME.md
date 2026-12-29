# Planos del tablero AP

Para pedir cotización a un taller. **Nada está fabricado, medido ni autorizado para construirse.**

- `AP_Tablero_planos_en.pdf` y `_es.pdf`: gabinete de 600 × 600 mm con los dos PLC.
- `AP_Tablero_planos_ampliado_en.pdf` y `_es.pdf`: el [tablero ampliado](../SISTEMA_AMPLIADO.md) de 600 × 1000 mm, con Relé 16, Sense 8 y cinco tarjetas.
- `planos.py`: una sola lista de hilos genera dibujos y tablas en `laboratorio/web/planos_es.html` y `planos_en.html`, y se revisa sola. `--revisar` no escribe archivos.
- `planos_ampliado.py`: toma lo anterior y agrega los módulos.
- `pdf.cjs`: pasa los planos a PDF y busca textos encimados.

## Qué revisa

- Cada hilo llega a la señal correcta de la placa (lee los archivos de KiCad).
- Ningún punto une dos voltajes y ningún circuito queda suelto.
- Cada hilo aguanta más que la protección que lo cuida.
- Las bornas de los planos son las mismas del modelo 3D.
- El Cerebro no comparte fuente con la parte de fuerza.
- El reparto no pasa de 16 A, 80 % de la fuente.

## Decisiones

- **Dos fuentes.** PS1, de 20 A, mueve Fuerza, sensores, módulos y puerto. PS2, de 1.5 A, solo alimenta al Cerebro, para que siga avisando si hay un corto en la otra parte.
- **Dos interruptores de 20 A en 24 V.** Uno separa el Fuerza y otro el cable AP Híbrido. PS1 no da la corriente que necesitan para dispararse rápido: la protección electrónica por ramal queda como pregunta al taller. Ver [COMPARACION.md](../COMPARACION.md#fuentes).
- **Fusibles de 2 A para el Cerebro y los sensores.** Un interruptor de 20 A no protege un hilo 18 AWG.
- **Salidas del Fuerza en 12 AWG.** Es el calibre que corresponde a 20 A.
- **PARO usa contacto cerrado.** Si se corta el hilo, se lee como paro. No es paro de emergencia.
- **El contacto «24 V bien» de PS1 llega a I10.** Si se apaga, el programa sabe que falló la fuerza y no el Cerebro.

### Solo en el ampliado

- **F3, de 2 A, alimenta las ocho válvulas** (R1 a R8). R9 a R16 quedan como contactos secos para otro equipo.
- **X4 junta los 0 V** de módulos y válvulas en el riel 5.
- **El Pulso va en el puerto 1**, porque solo los puertos 1 a 3 cuentan rápido.
- **La cadena de datos pasa por los módulos** antes de llegar al puerto AP Híbrido.
- El reparto cambia: 10 A de cargas, 3 A de sensores, módulos y válvulas y 3 A por el puerto.

## Supuestos por confirmar

- Calor: 5.5 W/m²K, superficie útil de 0.98 m² y el consumo del Cerebro, contactores e interruptores.
- Tipo de interruptores, corriente de cortocircuito, colores y unión de 0 V con tierra: los define el taller.
- Límites de 15, 20 y 30 A para 14, 12 y 10 AWG: [boletín de Eaton](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/fuses/solution-center/bus-ele-tech-lib-conductor-ampacities.pdf), visto en buscador.
- Bornes de las dos fuentes, nombre del contacto «24 V bien» y si PS2 lleva tierra: se confirman con la [hoja XDR-480](https://www.meanwell.co.uk/assets/pdf/XDR-480.pdf) y la HDR-30.
