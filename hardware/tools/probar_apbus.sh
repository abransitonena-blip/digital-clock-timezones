#!/bin/bash
# Pruebas en la PC del protocolo AP BUS (apbus.h), del maestro Modbus RTU (modbus.h), de AP LIGHT (luz.h)
# y del programa tipo PLC AP LÓGICA (logica.h). Requiere g++.
set -e
cd "$(dirname "$0")/../ap1-prog/firmware/pruebas"
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_apbus prueba_apbus.cpp
/tmp/prueba_apbus
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_modbus prueba_modbus.cpp
/tmp/prueba_modbus
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_luz prueba_luz.cpp
/tmp/prueba_luz
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_logica prueba_logica.cpp
/tmp/prueba_logica
node ../../../ap-studio/pruebas/prueba_logica.cjs      # el mismo motor en AP Studio (JS)
cd ../../../ap-electric/firmware/pruebas
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_control prueba_control.cpp
/tmp/prueba_control
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_link prueba_link.cpp
/tmp/prueba_link
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_rack prueba_rack.cpp
/tmp/prueba_rack
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_plc_rack prueba_plc_rack.cpp
/tmp/prueba_plc_rack
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_cerebro prueba_cerebro.cpp      # PLC Cerebro y PLC Fuerza: medidas, alarmas, tendencias, pantalla y fusible electrónico
/tmp/prueba_cerebro
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_sense prueba_sense.cpp      # AP Sense 8 y sus tarjetas, AP Relé 16 y la cadena combinada
/tmp/prueba_sense
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_regula prueba_regula.cpp      # lazo PID, anti-saturación y autoajuste contra plantas conocidas
/tmp/prueba_regula
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_campo prueba_campo.cpp        # maestro Modbus RTU y lazos con el programa del PLC
/tmp/prueba_campo
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_modbus_tcp prueba_modbus_tcp.cpp
/tmp/prueba_modbus_tcp
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_ejemplos_plc prueba_ejemplos_plc.cpp
/tmp/prueba_ejemplos_plc
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_rtc_rtu prueba_rtc_rtu.cpp
/tmp/prueba_rtc_rtu
python3 probar_rack.py
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_packml prueba_packml.cpp
/tmp/prueba_packml
# JSON del equipo (API 2): se extrae del programa real y se valida
python3 - <<'PY'
import re
src = open("../APControl/APControl.ino", encoding="utf-8").read()
i = src.index("const char* NOMBRE_FALLA[]"); j = src.index("\n}\n", src.index("String estadoJSON() {")) + 3
open("/tmp/estado_json.inc", "w", encoding="utf-8").write(src[i:j])
PY
g++ -std=c++17 -Wall -Wextra -Werror -o /tmp/prueba_json prueba_json.cpp
/tmp/prueba_json
python3 probar_json.py
cmp ../APLink/ap_link.h ../APRack/ap_link.h && echo "ap_link.h: la copia de AP Rack es la misma"
cmp ../APControl/logica.h ../APRack/logica.h && echo "logica.h: la copia de AP Rack es la misma"
cmp ../APControl/logica.h ../../../ap1-prog/firmware/LetreroLabAP1/logica.h && echo "logica.h: la copia de AP Control es la misma"
cmp ../APRack/modbus.h ../../../ap1-prog/firmware/LetreroLabAP1/modbus.h && echo "modbus.h: la copia de AP Rack es la misma"
# AP Laboratorio: 26 pruebas del equipo simulado con el programa real
g++ -std=c++17 -O2 -DPC -o /tmp/prueba_lab ../../laboratorio/lab.cpp && /tmp/prueba_lab
