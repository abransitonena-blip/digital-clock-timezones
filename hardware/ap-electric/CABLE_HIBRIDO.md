# AP Híbrido: 24 V y datos en un cable

Propuesta sin fabricar. Dibujos y calculadora: `laboratorio/web/ecosistema.html`. Modelo 3D que se gira: `laboratorio/web/modelos.html`.

| Contacto | Hilo | Función |
|---|---|---|
| P1 | 10 AWG rojo | +24 V |
| P2 | 10 AWG negro | 0 V de potencia |
| 1 | 22 AWG amarillo | SENSE |
| 2 / 3 | 22 AWG blanco y azul, par trenzado | B / A (RS-485) |
| 4 | 22 AWG verde | 0 V de señal, con fusible propio |
| 5 | malla | unida en un solo extremo |

Señales iguales a [AP LINK](AP_LINK.md): SENSE, B, A y 0 V.

## Reglas

- Límite de diseño: 20 A. El Fuerza a 40 A usa sus bornas grandes. Falta ensayo de calentamiento.
- Caída: `2 × largo × 3.28 mΩ/m × corriente`. Con 15 A y 5 m: 0.49 V.
- Contactos hembra del lado con energía. No se desconecta con carga.
- Riesgo principal: si se abre P2, la corriente de retorno busca el hilo 4 y puede quemarlo junto con la placa. Mitigación en la placa del PLC Fuerza: F2, fusible rearmable de 100 mA y 60 V (nSMD010, LCSC C70065) entre el hilo 4 y la tierra. Falta ensayarlo.
- AP LINK no está aislado: el cable no une equipos con tierras distintas.

## Modelo 3D

`accesorios/hibrido.py` dibuja cable, conector, capucha, puerto y tablero con medidas en milímetros. Al correrlo revisa que nada choque.

- Cable de 12.4 mm de diámetro: los seis hilos y la malla caben.
- Capucha en dos mitades que aprieta la cubierta. Placa, caja y tapa contra polvo para el puerto. Las cinco piezas tienen STL en `accesorios/stl/ap_h_*`.
- Cada medida del código lleva una marca: `[N]` normalizada, `[C]` de catálogo, `[H]` supuesta.
- **Antes de imprimir:** comparar las medidas `[H]` y la posición de los siete contactos con el plano del conector comprado.

## Etapas

1. Conector existente de la familia 7W2 (dos potencias y cinco señales), con tapa, color y numeración AP. Hay contactos de potencia de 10 a 40 A según fabricante; por confirmar el par exacto. No es el DB-15/DB-9 común ni sirve para red eléctrica.
2. Cable armado por un proveedor en 0.5, 1, 3 y 5 m, con prueba de continuidad, caída y aislamiento en cada pieza.
3. Molde propio, solo si el volumen lo paga: búsqueda de patentes, ensayo de laboratorio y listado.

Con las placas actuales se usa una punta abierta: hilos gruesos a bornas, delgados a AP LINK.

Fuentes: [conector 7W2 en RS](https://uk.rs-online.com/web/p/d-sub-connectors/1217453), [versión de 40 A en Arrow](https://www.arrow.com/en/products/dao7w2p500g40lf/amphenol-fci).
