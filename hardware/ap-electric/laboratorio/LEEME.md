# AP Laboratorio

Simulador para probar el PLC Cerebro y el PLC Fuerza sin placas. Corre los mismos archivos del programa real (`firmware/APRack/*.h`) compilados para el navegador; la fuente, el cable, el calor y los seis procesos son modelos con valores supuestos.

- `lab.cpp`: equipo simulado, procesos y 16 pruebas automáticas.
- `construir.sh`: corre las pruebas en PC y genera `web/motor.js` (pide Emscripten en el PATH).
- `web/`: página. `web/ecosistema.html`: fuente y cable.
- `web/modelos.html` y `visor.js`: tablero, puerto, conector y cable en 3D. Leen los GLB de `../web/modelos3d` como `m3d/` y las fotos de `../blender/renders/tablero` como `img/`; al subir la página se copian con esos nombres.
- `pruebas/prueba_modelos.cjs`: prueba del visor. Con `TRES=<carpeta del paquete three@0.128.0>` no necesita internet.
- `pruebas/prueba_lab.cjs`: prueba en navegador, computadora y celular.

Si cambia el programa del PLC, hay que volver a correr `construir.sh`: `motor.js` es una copia compilada.

El laboratorio encontró una falla real: al cortar el cable de datos, la alarma «sin respuesta» se borraba sola. Corregida en `proceso.h`.
