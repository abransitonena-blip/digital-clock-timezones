# Cómo trabajar en este repositorio

## Cuando la petición es «mejora más»

Primero investigar, después construir:

1. Buscar qué existe: estudios, normas, hojas de datos, repositorios y productos.
2. Entender cómo funciona cada pieza y qué variantes hay.
3. Comparar y elegir, con el motivo escrito.
4. Revisar qué contradice lo que ya tenemos y corregirlo.
5. Construir, probar y decir qué quedó sin comprobar.

Vale igual para lo visual: antes de cambiar una página, ver referencias, guías y componentes que existan. En control y programa, las fuentes van en `hardware/ap-electric/BASE_CIENTIFICA.md`.

## Reglas

- Nada inventado: ni medidas, ni precios, ni certificaciones, ni clientes o socios. Lo calculado se dice calculado y lo simulado, simulado.
- Códigos LCSC solo si se verificaron.
- La tienda muestra solo PLC Cerebro y PLC Fuerza.
- Textos en español claro. Los planos y la campaña de Palm Beach también van en inglés.
- `logica.h` es idéntico en sus tres copias y tiene un gemelo en JS. `modbus.h` es idéntico en AP Rack y AP1.
- Si cambia `firmware/APRack/*.h`: correr `laboratorio/construir.sh` y recompilar con `hardware/tools/compilar_esp32.sh aprack_s3` y `aprack`.
- Antes de entregar: `hardware/tools/verificar_todo.sh`.
