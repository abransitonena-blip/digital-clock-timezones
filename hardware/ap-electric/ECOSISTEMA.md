# Ecosistema AP Electric

Red eléctrica → **AP Fuente** → **PLC Cerebro** → **PLC Fuerza** → cargas de 24 V y contactores. Se unen con el cable **AP Híbrido**. Todo se ensaya antes en [AP Laboratorio](laboratorio/LEEME.md).

Estado: propuesta en papel. Nada está fabricado, medido ni certificado.

## AP Fuente

No diseñamos un convertidor de red: se integra una fuente industrial de riel ya listada.

| Modelo | Red | Salida | Fuente propuesta | Entrada según catálogo |
|---|---|---|---|---|
| AP Fuente 20 | 120/127/220/240 V, 1 fase | 24 V, 20 A | MEAN WELL XDR-480-24 | 85-305 V CA |
| AP Fuente 40 | 208/220/240 V, 2 hilos | 24 V, 40 A | MEAN WELL SDR-960-24 | 180-264 V CA |
| AP Fuente 40 T | 440/480 V, 3 fases | 24 V, 40 A | MEAN WELL TDR-960-24 | 340-550 V CA |

El Cerebro lleva además su propia fuente chica (MEAN WELL HDR-30-24, 1.5 A): un corto en la parte de fuerza no lo apaga. Motivos y alternativas en [COMPARACION.md](COMPARACION.md); el funcionamiento completo en [COMO_FUNCIONA.md](COMO_FUNCIONA.md).

Por confirmar en la hoja vigente antes de comprar: los manuales de instalación dan intervalos más estrechos (200-240 V para la SDR y 380-500 V para la TDR), y falta la certificación de cada modelo. De las de 40 A faltan también su conducta en sobrecarga y el contacto «24 V bien».

Gabinete: desconectador con candado, interruptor y supresor en la red, fuente, interruptor de CC a la salida. Calibres y protecciones los define una persona electricista con el código local.

**Media tensión (miles de volts): nunca directo.** La compañía eléctrica o un contratista autorizado instala un transformador a 480 o 208 V y la AP Fuente va después.

## Tablero

Gabinete de 600 × 600 × 250 mm con platina de 540 × 540 mm: desconectador, interruptor, supresor, dos fuentes, dos interruptores de 24 V, Cerebro, Fuerza, dos contactores, 36 bornas y el puerto AP Híbrido en la pared derecha. La puerta lleva ventana, tres botones, cerradura y porta planos. Modelo en `accesorios/hibrido.py`, imágenes en `blender/renders/tablero/` y vista que se gira en `laboratorio/web/modelos.html`.

El programa revisa que los aparatos no choquen y que la puerta cierre: quedan 73 mm entre el aparato más hondo y los botones. No revisa radios de doblez ni distancias eléctricas de norma. Eso lo define el taller que lo arme. El botón PARO es de operación, no de emergencia.

El **tablero ampliado** mide 600 × 1000 × 250 mm y suma el AP Relé 16, el AP Sense 8 y cinco tarjetas de sensor: ver [SISTEMA_AMPLIADO.md](SISTEMA_AMPLIADO.md).

Los [planos para cotizar](tablero/LEEME.md) traen conexiones, hilos, materiales y calor.

## Cable

Ver [CABLE_HIBRIDO.md](CABLE_HIBRIDO.md).

## Fuentes consultadas (extractos de búsqueda, no las hojas completas)

- [Catálogo MEAN WELL, SDR](https://www.meanwell.com/catalog/product/files/basic-html/page31.html) y [TDR](https://www.meanwell.com/catalog/product/files/basic-html/page32.html)
- [Hoja XDR-480](https://www.meanwell.co.uk/assets/pdf/XDR-480.pdf) y [manual HDR](https://meanwell.com/Upload/PDF/HDR%20DIN%20rail%20power%20supply.pdf)
- [Manual SDR](https://meanwell.com/Upload/PDF/SDR%20DIN%20rail.pdf)
