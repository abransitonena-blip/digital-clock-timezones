# Cómo avanza un equipo: del dibujo al producto

> Dónde va cada placa hoy: **[ESTADO.md](ESTADO.md)** (se calcula solo). Hoy ninguna se ha fabricado.

Una placa solo está en una etapa si cumplió **todas** las anteriores. Las dos primeras las comprueba la computadora. Desde la tercera hace falta una persona que firme un registro con evidencia: el programa no puede inventarlo.

| # | Etapa | Qué se hace | Para pasar | Quién |
|---|---|---|---|---|
| 1 | **Diseño** | Esquema, placa y ficha (`LEEME.md`) | Los tres archivos existen y la placa está en `productos.json` | Diseño |
| 2 | **Verificado por software** | `bash tools/verificar_todo.sh --kicad` | ERC 0, DRC 0, 0 uniones pendientes, pedido a JLCPCB sin errores, caja 3D sin choques | Computadora |
| 3 | **Revisado por una persona** | Contestar la lista ([Home](REVISION_HOME.md)). Leer esquema y placa contra las hojas de datos; imprimir la placa a escala 1:1 y poner encima las piezas dudosas | Registro `revision` con la lista de lo que se miró | Alguien con experiencia que **no** la dibujó |
| 4 | **Pedido y recibido** | Pedir 5 placas; revisar la orientación en la pantalla de JLCPCB; inspección al recibir | Registro `pedido` con fotos | Compras y taller |
| 5 | **Probado en banco** | La guía de banco de esa placa, de menos a más riesgo | Registro `banco` con mediciones e instrumento, todas dentro de su meta | Taller. Con 127 V: persona competente |
| 6 | **Piloto** | Pocas unidades en un lugar real, con permiso por escrito y retiro acordado | Registro `piloto` con horas de uso y fallas | Ventas y taller |
| 7 | **Certificado** | Ensayos de la norma que aplique ([plan de verificación](PLAN_VERIFICACION.md)) | Registro `certificacion` con el informe del laboratorio | Laboratorio acreditado |

**Si algo falla, la placa regresa:** manda el último registro. Un registro de banco con «fallo» la baja a la etapa 4 hasta que otro diga «paso». Si cambia el cobre, es una revisión nueva (rev B, rev C) con su propia carpeta y empieza otra vez.

## Reglas

1. **No se vende ni se instala** nada por debajo de la etapa 7 en red de 127 V.
2. **Primero lo que no puede lastimar:** sin energía → USB de 5 V → baja tensión → 127 V.
3. **Un número sin instrumento no es una medición.** El registro se rechaza si falta el instrumento, la evidencia, la fecha o el responsable.
4. **Los datos viven una sola vez.** Las cajas 3D toman agujeros y conectores de KiCad (`accesorios/placas.json`); la tabla de la web y `ESTADO.md` salen de la evidencia.

## Registrar una prueba

1. Copiar `banco/PLANTILLA.json` a `banco/registros/AAAA-MM-DD_placa_etapa_unidad.json`.
2. Poner fotos o capturas en `banco/registros/evidencia/` y escribir su ruta en `evidencia`.
3. `python3 tools/estado.py` (desde `hardware/`). Si el registro está incompleto, dice qué falta y no avanza.

## Agregar una placa nueva

1. Carpeta con `gen/`, `kicad/`, `fabricacion/` y `LEEME.md`.
2. Una línea en `productos.json`. Desde ese momento entra en todas las comprobaciones; si se olvida, `estado.py` se detiene.
3. `bash tools/exportar_modelos3d.sh` (modelo 3D y datos para la caja) y su caja en `accesorios/accesorios.py`.
4. `bash tools/verificar_todo.sh --kicad` y `python3 tools/estado.py`.

## Órdenes

| Orden (desde `hardware/`) | Para qué |
|---|---|
| `bash tools/verificar_todo.sh [--kicad]` | Todo: programa, pines, pedidos, piezas 3D, ensambles, web y estado |
| `python3 tools/estado.py [--kicad]` | Recalcular en qué etapa va cada placa |
| `bash tools/exportar_modelos3d.sh` | Modelos 3D con todas sus piezas, datos para las cajas y ensambles |
| `python3 ap-electric/accesorios/ensamble.py` | Solo las cajas: postes, choques, salidas de conectores y tapa |
| `python3 tools/paquete_banco.py` | Rehacer el paquete para pedir y probar Home |
