# La web de AP Electric y la placa base: cómo se hablan

> **Estado: concepto con prototipo de software.** La consola y la web funcionan en demostración y con pruebas automáticas en un navegador; **no se han probado con una placa real**. La API HTTP y la consola USB ya existen en el firmware (sin probar en hardware).

## Idea
La web de la empresa explica y vende lo que hay; la **consola** controla y configura la placa. La consola **no conoce productos**: le pregunta a la placa qué sabe hacer y dibuja solo eso. Así un modelo nuevo no obliga a rehacer la página.

## Tres caminos de conexión
| Camino | Cómo | Origen para el equipo | Cuándo sirve |
|---|---|---|---|
| **USB** | Web Serial (Chrome o Edge) a 115200 baudios, una orden por línea; la placa contesta con una línea JSON | **local**: puede reanudar la máquina, dar el permiso remoto (`PK REMOTO 1`) y correr `TEST` | Puesta en marcha, taller, desde la web pública (https) |
| **Red local** | `GET /api` lee el estado sin clave; `GET /api?c=ORDEN&k=CLAVE` manda una orden y **exige la clave del equipo** (la de la etiqueta; sin ella, 401) | **red**: solo Stop, Hold y Abort; no da permisos | Cuando la consola se abre desde la propia placa (`http://IP/`) o desde un archivo local. Un sitio `https://` **no puede** llamar a un `http://` de la red (regla del navegador) |
| **Demostración** | Simulador dentro de la página | — | Conocer el panel sin equipo |

Una conexión **remota por internet** (nube, MQTT) no existe y no es necesaria. Si se agrega, será opcional, con TLS, credenciales por equipo y escritura restringida (ver `ESTUDIO_MERCADO_INDUSTRIAL.md`, §7.6).

## Contrato placa ↔ consola (API 2)
La respuesta JSON de `/api` y de la línea USB trae, además del estado:
- `api`: versión del contrato (2).
- `cap`: lista de capacidades, por ejemplo `salidas`, `entradas`, `packml`, `plc`, `modbus_esclavo`, `rs485`, `rtc`, `conteo_rapido`, `autoprueba`.
- `cfg`: configuración editable (pulso y acción de comunicación por canal, modo/canal/antirrebote por entrada, entradas del monitor, ciclo nominal) y `mb.par` (paridad).
La consola muestra una sección **solo si** la capacidad existe. **Para sumar un modelo:** el firmware declara sus `cap` y reutiliza las órdenes existentes (`C`, `A`, `T`, `P`, `X`, `E`, `MB`, `PK …`, `GUARDAR`); si trae una función nueva, se agrega una tarjeta a la consola con su capacidad.

## Qué se puede hacer desde la consola
Alternar salidas; ver bobinas, forzado manual y maniobras; ver entradas; configurar canales (carga, arranque, pulso, acción al perder Modbus) y entradas; estado PackML, OEE, piezas, causa de paro y órdenes; Modbus; poner la hora; autoprueba y prueba de relés (solo USB, con confirmación de que no hay cargas); guardar o restaurar a fábrica; **perfiles de aplicación** (listas de órdenes como datos); respaldo de configuración como lista de órdenes.

## Reglas de seguridad que la consola no puede saltarse
- Por red solo se aceptan Stop, Hold y Abort; reanudar es local (USB, botón o `PK REMOTO 1` por USB).
- Un canal de **proceso** arranca apagado y se apaga al perder la comunicación; el equipo lo impone aunque la consola pida otra cosa.
- `TEST RELES` pide confirmación y exige que la unidad esté detenida.
- No es una función de seguridad.

## La web: tienda, administración e ingeniería

| Página | Para quién | Qué hace |
|---|---|---|
| `web/index.html` | Clientes | Tienda: elegir por lo que se quiere controlar, buscar, ficha de producto, carrito, pedido **sin pago** con folio y «Mis pedidos» |
| `web/equipo.html` | Quien administra | Responder pedidos, poner precio y disponibilidad, proveedores y nombres |
| `web/ingenieria.html` | Técnicos | Cadena, panel, modelos 3D, acabados, materiales, límites y estado de cada placa |
| `web/consola.html`, `web/panel.html` | Usuarios del equipo | Consola AP Base y pantalla del PLC |

- **Agregar un producto:** una entrada en `web/catalogo.js` y sus fotos en `web/img/tienda/` (`python3 blender/render_tienda.py`).
- **Precio y disponibilidad:** en `equipo.html`, sin tocar archivos. Sin precio, la tienda dice «Precio por definir».
- **Candado:** «En venta» solo se habilita con la etapa que marca `ESTADO.md`: 7 (certificado) si toca 127 V, 6 (piloto terminado) en los demás. La tienda lo comprueba otra vez al mostrar.
- **No cobra.** Para cobrar hace falta un sitio propio con un servicio de pago, términos de venta y aviso de privacidad revisados.
- **No manda correos.** El cliente ve la respuesta en «Mis pedidos»; además hay que escribirle por el contacto que dejó.

### Datos y reglas (en la página publicada)
| Ruta | Quién lee | Quién escribe | Contenido |
|---|---|---|---|
| `tienda/{producto}` | Todos | **Solo el equipo** | Precio, disponibilidad y nota |
| `solicitudes/{usuario}` | Equipo y el propio usuario | El propio usuario | Sus pedidos, hasta 20 (con contacto) |
| `confirmaciones/{usuario}` | Equipo y el propio usuario | **Solo el equipo** | Estado y respuesta de cada folio |
| `proveedores`, `nombres` | Todos los que abren la página | Equipo | Panel de proveedores y marca |
| `interes/{usuario}` | Todos los que abren la página | El propio usuario | Lista de interés anterior; ya no se piden datos nuevos |

Sin base de datos la tienda avisa que el pedido **no se envió** y deja copiarlo. El carrito se guarda en el navegador; el contacto, no.

## Pendiente y siguiente
- Probar la consola USB con una placa real (el protocolo línea a línea y los tiempos de `TEST`).
- Mover la web a un sitio propio con base de datos y correo reales, y un contrato para la política de datos (ver asesoría legal; el contacto de los solicitantes es dato personal).
- API 3 con bitácora, historial por turno y firmas de actualización (OTA firmada).
- Perfiles de aplicación como archivos compartibles.
