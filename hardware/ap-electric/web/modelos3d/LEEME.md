# Modelos 3D de las placas AP Rack

Archivos GLB (glTF binario, en metros) de las seis placas de la cadena AP Rack tal como salen del diseño en KiCad, y de la caja imprimible:

| Archivo | Qué es |
|---|---|
| `AP_RACK16.glb` | AP Rack 16 (16 salidas, 8 entradas) |
| `AP_IN16.glb` | AP Rack IN16 (16 entradas) |
| `AP_AI8.glb` | AP Rack AI8 (8 analógicas) |
| `AP_LED8.glb` | AP Rack LED8 (8 salidas con brillo) |
| `AP_RL4.glb` | AP Rack RL4 (4 relés de contacto seco) |
| `AP_RACKAO4.glb` | AP Rack AO4 (4 salidas 0-10 V) |
| `AP_RL16.glb`, `AP_SEN8.glb` | AP Relé 16 y AP Sense 8 |
| `AP_SENSE_AGUA.glb`, `AP_SENSE_PESO.glb`, `AP_SENSE_TEMP.glb`, `AP_SENSE_PULSO.glb`, `AP_SENSE_CORRIENTE.glb` | Tarjetas de sensor AP Sense |
| `AP_CABLE_APLINK.glb`, `AP_CABLE_APLINK_DETALLE.glb`, `AP_CABLE_24V.glb`, `AP_BORNE_KF128.glb`, `AP_CONTACTO_RELE.glb`, `AP_CONEXION_24V.glb` | Cables, borne y contacto con materiales por parte ([materiales](../../materiales/MATERIALES.md)) |
| `AP_SOPORTE_GENERATIVO.glb`, `AP_TAPA_VENTILADA.glb` | Piezas de [diseño generativo](../../generativo/LEEME.md) |
| `AP_PLC_C24.glb`, `AP_PLC_C24B.glb` | AP PLC C24 rev A y rev B |
| `AP_HOME_CEREBRO.glb`, `AP_HOME_POT_MINI.glb`, `AP_HOME_POTENCIA.glb` | Placas de AP Home |
| `AP_HOME_DOS_PIEZAS.glb`, `AP_PLC_EN_CAJA.glb` | Home y PLC dentro de su caja, con la tapa levantada |
| `AP_CAJA_RACK.glb` | Caja, tapa y unión impresas en 3D ([accesorios](../../accesorios/LEEME.md), piezas AP-ACC-027 a 029) |

Se ven con el visor de la web (`../ingenieria.html`, sección «Modelos 3D»), con Blender o con cualquier visor de glTF.

Cómo se generan: `bash tools/exportar_modelos3d.sh` exporta los GLB con `kicad-cli` y `tools/colorear_glb.py` les pone color por tipo de pieza (KiCad los exporta sin material en las piezas). `tools/completar_glb.py` agrega las que KiCad omite: relés, fuente Hi-Link y RJ45 con su modelo propio; botón, conector de alimentación, USB-C y fusible con un cuerpo sencillo. Los colores son solo de apariencia.

**Límites:** son modelos de diseño. El cuerpo del relé G2RL es una caja del tamaño del contorno de la huella (`tools/modelos_propios/`), no el modelo del fabricante; las bornas y los conectores usan los modelos de la librería de KiCad. Nada está fabricado ni medido.

## AP Híbrido y tablero

Los genera `accesorios/hibrido.py`: `AP_HIBRIDO_CORTE`, `AP_HIBRIDO_CONECTOR`, `AP_HIBRIDO_DESPIECE`, `AP_PUERTO`, `AP_TABLERO` (con los PLC), `AP_TABLERO_SIN_PLC`, `AP_TABLERO_PUERTA` y el ampliado `AP_TABLERO_GRANDE` con `AP_TABLERO_GRANDE_PUERTA`. La puerta tiene su origen en la bisagra: se coloca a 0.2355 m en Z y se abre girando en Y. El nombre de cada malla, antes de `__`, dice qué pieza es.
