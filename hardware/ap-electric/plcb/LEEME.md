# AP PLC C24 rev B (CONCEPTO: ruteada, sin fabricar)

Rev B del [AP PLC C24](../plc/LEEME.md) con **ESP32-S3-WROOM-1 (N8)** para quitar los límites de la rev A:

| | Rev A (ESP32-C3) | Rev B (ESP32-S3) |
|---|---|---|
| Tensión de entrada | no se mide (IO0 es el CS del W5500) | **se mide** (IO7, divisor 100 k / 10 k) |
| Reloj | sin reloj con pila (solo NTP) | **PCF8563T con batería externa** (I2C 0x51), como el 7R Tour rev B; se fija la hora del sistema al arrancar y se corrige con NTP cada hora |
| W5500 | sin INT; reset por RC | **INT en IO38 y RST en IO2** manejados por el programa (el RC queda como respaldo) |
| Modbus | TCP por Ethernet | TCP **y RTU** por un **segundo RS-485** independiente de AP LINK (SP3485, borne A, B, 0 V; IO4 RX, IO5 TX, IO6 DE; terminación por puente JP4) |
| Interrupción de los expansores | IO4 (INT) | **sin cablear** (el programa consulta cada 5 ms); IO10 libre |
| Pines evitados | — | IO0 solo para MODO; IO3, IO45, IO46 (arranque) y IO26-IO37 (memoria) |

## Estado, sin adornos

- **Hecho y probado por software:** generador `gen/make.py` (esquema, placa sin choques de cortesía), mapa de pines del módulo contra el programa (`tools/revisar_pines.py`, con una prueba de que detecta un pin cambiado), **programa compilado para el ESP32-S3** (`bash tools/compilar_esp32.sh aprack_s3`; 32 % de la memoria; deja `firmware/binarios/APPLC_C24B_*.bin`), conversión del reloj PCF8563 y Modbus RTU en la PC (19 comprobaciones).
- **Ruteo: cerrado** (diciembre 2026). ERC 0, DRC 0, 0 uniones pendientes, paridad 0 y pedido «sin errores» (60 tipos, 280 piezas; 21 tipos Extended, ~63 USD de cargo; o ~45 USD soldando a mano 18 piezas de patas). Archivos en `fabricacion/`.
- **Qué lo desatoró:** no hizo falta mover piezas. Freerouting 2.1.0 terminaba el ruteo (0 pendientes en su registro) pero el archivo de sesión que guardaba salía con pistas de longitud cero y KiCad mostraba 24 uniones abiertas. Con **Freerouting 1.9.0** la sesión se importa completa: `FR=/ruta/fr1.9.0.jar bash tools/rutear_rapido.sh ap-electric/plcb AP_PLC_C24B`. Quedó un solo aviso (una vía a 0.22 mm del borde), corregido moviéndola 0.1 mm en la sesión antes de importarla; si se vuelve a rutear hay que revisar el DRC de nuevo.
- **Sin revisar por una persona:** es ruteo automático. Antes de fabricar conviene mirar a mano los pares del Ethernet (TXP/TXN, RXP/RXN) y del USB (D+/D-), que no se rutearon como pares de impedancia controlada, y los retornos de tierra de los reguladores.
- **Nada fabricado ni medido; sin certificación.** El Modbus RS-485 **no está aislado**.
- **Códigos LCSC:** ESP32-S3-WROOM-1-N8 = C2913198, confirmado en lcsc.com (diciembre 2026). El reloj reutiliza los códigos ya verificados del 7R Tour rev B.
- **Antena:** el módulo queda en el borde derecho con su antena asomada 0.75 mm fuera de la placa y una zona sin cobre bajo la antena (x ≥ 193.4 mm); sus esquinas GND (pines 1 y 40) quedan justo al lado de esa zona.

## Qué del programa ya sirve en las dos revisiones

`firmware/APRack` compila para ESP32-C3 (rev A y los módulos AP Rack) y para ESP32-S3 (rev B) con el mismo código: el bloque `#if CONFIG_IDF_TARGET_ESP32S3` de `APRack.ino` fija los pines de la rev B; `rtc_pcf8563.h` y `modbusRtu()` (en `modbus_tcp.h`) son portables y están probados en la PC (`firmware/pruebas/prueba_rtc_rtu.cpp`).
