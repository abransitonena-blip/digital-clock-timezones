# Ecosistema AP Electric

Red eléctrica → **AP Fuente** → **PLC Cerebro** → **PLC Fuerza** → cargas de 24 V y contactores. Se unen con el cable **AP Híbrido**. Todo se ensaya antes en [AP Laboratorio](laboratorio/LEEME.md).

Estado: propuesta en papel. Nada está fabricado, medido ni certificado.

## AP Fuente

No diseñamos un convertidor de red: se integra una fuente industrial de riel ya listada.

| Modelo | Red | Salida | Fuente propuesta | Entrada según catálogo |
|---|---|---|---|---|
| AP Fuente 20 | 120/127/220/240 V, 1 fase | 24 V, 20 A | MEAN WELL NDR-480-24 | 90-264 V CA |
| AP Fuente 40 | 208/220/240 V, 2 hilos | 24 V, 40 A | MEAN WELL SDR-960-24 | 180-264 V CA |
| AP Fuente 40 T | 440/480 V, 3 fases | 24 V, 40 A | MEAN WELL TDR-960-24 | 340-550 V CA |

Por confirmar en la hoja vigente antes de comprar: los manuales de instalación dan intervalos más estrechos (200-240 V para la SDR y 380-500 V para la TDR), y faltan la certificación de cada modelo, su conducta en sobrecarga y el contacto «24 V bien».

Gabinete: desconectador con candado, interruptor y supresor en la red, fuente, interruptor de CC a la salida. Calibres y protecciones los define una persona electricista con el código local.

**Media tensión (miles de volts): nunca directo.** La compañía eléctrica o un contratista autorizado instala un transformador a 480 o 208 V y la AP Fuente va después.

## Cable

Ver [CABLE_HIBRIDO.md](CABLE_HIBRIDO.md).

## Fuentes consultadas (extractos de búsqueda, no las hojas completas)

- [Catálogo MEAN WELL, SDR](https://www.meanwell.com/catalog/product/files/basic-html/page31.html) y [TDR](https://www.meanwell.com/catalog/product/files/basic-html/page32.html)
- [NDR-480-24 en DigiKey](https://azcus.digikey.com/en/products/detail/mean-well-usa-inc/NDR-480-24/7705224)
- [Manual SDR](https://meanwell.com/Upload/PDF/SDR%20DIN%20rail.pdf)
