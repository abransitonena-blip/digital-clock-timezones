/* Catálogo de la tienda: datos, no diseño. Lo usan index.html (tienda) y equipo.html (administración).
   Precio, estado de venta y nota NO van aquí: el equipo los pone en equipo.html y se guardan en la base (colección «tienda»).
   placas: carpetas de productos.json; su etapa llega de estado.js (lo escribe tools/estado.py).
   red: toca 127 V, así que solo se puede poner en venta al llegar a la etapa 7 (certificado). El resto del equipo, en la 6 (piloto). Los servicios no esperan etapa. */
window.AP_CATALOGO = [
  { id: "plc-cerebro", nombre: "PLC Cerebro", linea: "industria", grupo: "El PLC en dos piezas", placas: ["plc_cerebro"], destacado: 1,
    corto: "Piensa, mide y te muestra el proceso en su pantalla.", fotos: ["plc-cerebro", "plc-cerebro_abierto", "plc-cerebro_atras"],
    texto: "Lee tus sensores, corre tu programa en escalera y dibuja lo que pasa: valores, tendencias y alarmas. Su fuente se ajusta sola a lo que le des entre 10 y 30 V. Maneja cargas chicas; las grandes se las pide al PLC Fuerza por un cable.",
    sirve: ["Bombeo, tanques, bandas y secuencias de máquina", "Ver nivel, presión o temperatura con sus límites", "Conectar con pantallas y SCADA por Modbus TCP o RS-485"],
    necesitas: ["Fuente de 10 a 30 V CC", "El PLC Fuerza, si tus cargas pasan de medio ampere", "Un gabinete cerrado"],
    no: ["Paro de emergencia ni funciones de seguridad", "Conectar 127 o 220 V a sus bornes"],
    incluye: ["PLC con pantalla táctil y caja", "AP Lógica: programación en escalera", "Panel AP en el navegador"],
    con: [["Frente: I1 a I12 y COM", "Botones y sensores de 12 a 30 V. COM es su cable de regreso."], ["Frente: SIGUE", "Cable AP LINK al conector ENTRA del PLC Fuerza."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: Q1 a Q8", "Relevadores, pilotos y bobinas de contactor. La carga va entre +V y su Q."], ["Atrás: A1 a A4", "Sensores de 0 a 10 V. Para 4 a 20 mA se cierra un puente en la placa."], ["Atrás: RS-485", "Modbus con variadores y medidores."], ["Atrás: +V y 0V", "Alimentación de 10 a 30 V."], ["Costado: RED", "Cable Ethernet."]],
    datos: [["Entradas digitales", "12, de 12 a 30 V"], ["Entradas analógicas", "4, de 0 a 10 V o 4 a 20 mA"], ["Salidas", "8 a transistor, meta de 0.5 A cada una"], ["Pantalla", "2.8 pulgadas táctil, 320 × 240"], ["Alimentación", "10 a 30 V CC, se regula sola"], ["Red", "Ethernet, Modbus TCP y RS-485"], ["Medidas con caja", "216 × 106 × 36 mm"]], van: ["plc-fuerza"], claves: "plc automata maquina ethernet modbus escalera ladder control pantalla hmi grafica tendencia alarma presion nivel temperatura analogica bomba" },

  { id: "plc-fuerza", nombre: "PLC Fuerza", linea: "industria", grupo: "El PLC en dos piezas", placas: ["plc_fuerza"], destacado: 2,
    corto: "Mueve la corriente fuerte, con disipador de aluminio y cable grueso.", fotos: ["plc-fuerza", "plc-fuerza_disipador", "plc-fuerza_abierto", "plc-fuerza_atras"],
    texto: "Abre y cierra ocho cargas de 24 V CC. Mide la corriente de cada una y su temperatura, y corta sola la que se pase del límite que le pongas. Una barra de aluminio lleva el calor de la placa a las aletas, fuera de la caja.",
    sirve: ["Motores, válvulas y calefactores de 24 V CC", "Bobinas de contactores que mandan motores de 127, 220 o 440 V", "Saber cuánta corriente toma cada carga"],
    necesitas: ["Un PLC Cerebro que le dé órdenes", "Fuente de 24 V CC con la corriente de tus cargas", "Un fusible o interruptor de CC de 40 A antes de su borna", "Espacio libre para que el aire pase entre las aletas"],
    no: ["Conectar 127, 220 o 440 V directo: se usa un contactor", "Paro de emergencia ni funciones de seguridad", "Medir consumo para facturar"],
    incluye: ["Placa de potencia con su caja", "Barra, lámina térmica y disipador de aluminio", "Patas para tablero"],
    con: [["Atrás: 24 V CC, +V y 0V", "Entrada de potencia. Acepta cable de hasta 6 AWG."], ["Atrás: Q1 a Q8", "Cada carga va entre su Q y el 0V de al lado. Cable de hasta 10 AWG."], ["Frente: ENTRA", "Cable AP LINK que viene del Cerebro."], ["Frente: SIGUE", "A otro PLC Fuerza, si necesitas más salidas."], ["Frente: I1 a I8 y COM", "Ocho entradas más, cerca de la máquina."], ["Frente: USB", "Para cargar el programa y probar."]],
    datos: [["Salidas", "8, conmutan el positivo"], ["Corriente por salida", "Hasta 9 A, límite ajustable desde 0.5 A (diseño, sin medir)"], ["Corriente total", "40 A (diseño, sin medir)"], ["Alimentación", "24 V CC"], ["Entradas", "8 digitales"], ["Mide", "Corriente por salida, voltaje y temperatura en dos puntos"], ["Calor calculado", "5.2 W a 40 A en el peor caso"], ["Medidas con caja y disipador", "192 × 106 × 67 mm"]], van: ["plc-cerebro"], claves: "potencia corriente disipador calor motor valvula calefactor contactor amperes 24 v proceso industrial salida cable" },

  { id: "home", nombre: "AP Home", linea: "casa", grupo: "Para tu casa", placas: ["home_cerebro", "home_potencia_mini"], red: true, destacado: 1,
    corto: "Prende y apaga una luz desde el botón, tu apagador o el celular.", fotos: ["home", "home_abierto"],
    texto: "Son dos piezas chicas. El cerebro queda a la mano y trabaja solo en baja tensión. La pieza de potencia abre y cierra los 127 V dentro de su propia caja de registro. Las une un cable de cuatro hilos.",
    sirve: ["Una lámpara o un circuito de alumbrado de 127 V", "Conservar tu apagador de pared, incluso el de escalera", "Funcionar sin internet ni cuentas"],
    necesitas: ["Fase y neutro en la caja de registro", "Una caja propia para la potencia: no cabe detrás de un apagador", "Que la instale una persona competente, con el circuito apagado"],
    no: ["Atenuar el brillo", "Motores, bombas o calefactores", "Instalaciones sin neutro"],
    incluye: ["Cerebro con su caja", "Pieza de potencia con su caja", "Cable de cuatro hilos"],
    datos: [["Cerebro", "47 × 61 × 24 mm con caja"], ["Potencia", "50 × 60 × 29 mm con caja"], ["Conexión", "Wi-Fi y Bluetooth"], ["Relé", "Hongfa HF46F-G, 10 A 250 V CA resistivo según su fabricante"], ["Carga máxima del equipo", "Por determinar con pruebas"]], van: ["a-medida"], tecnica: "home", claves: "foco luz lampara apagador wifi bluetooth celular hogar 127" },

  { id: "plc-c24", nombre: "AP PLC C24", linea: "industria", grupo: "Empieza con uno", placas: ["plcb"], destacado: 2,
    corto: "El control de tu máquina en una caja: 12 entradas, 12 salidas y Ethernet.", fotos: ["plc-c24", "plc-c24_abierto"],
    texto: "Lee sensores y botones, decide con tu programa en escalera y enciende las salidas. Cuando la máquina crece, le sumas módulos con un cable; se numeran solos.",
    sirve: ["Secuencias de máquina, bandas y bombeo a 24 V", "Conectar con pantallas y SCADA por Modbus TCP", "Crecer con módulos sin cambiar de equipo"],
    necesitas: ["Fuente de 12 a 30 V CC", "Contactores o relés aparte para cargas grandes", "Un gabinete cerrado"],
    no: ["Paro de emergencia ni funciones de seguridad", "Conectar 127 o 220 V a sus bornes"],
    incluye: ["PLC con su caja", "AP Lógica: programación en escalera", "Panel AP en el navegador"],
    con: [["Frente: I1 a I12 y COM", "Botones y sensores de 12 a 30 V. COM es su cable de regreso."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE a ENTRA del primer módulo que agregues."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: Q1 a Q12", "Cada bloque lleva dos salidas y +V en medio. La carga va entre +V y su Q."], ["Atrás: RS-485", "Modbus con variadores y medidores."], ["Atrás: +V y 0V", "Alimentación de 12 a 30 V."], ["Costado: RED", "Cable Ethernet."]],
    datos: [["Entradas", "12 digitales, 12 a 30 V"], ["Salidas", "12 protegidas, corriente continua"], ["Red", "Ethernet, Modbus TCP"], ["Ampliación", "Módulos AP Rack por AP LINK"], ["Alimentación", "12 a 30 V CC"], ["Placa", "200 × 100 mm"], ["Corriente por salida", "Por determinar con pruebas"]], van: ["in16", "rl4", "ai8"], tecnica: "industrial", claves: "plc automata maquina ethernet modbus escalera ladder control" },

  { id: "7r-tour", nombre: "AP Monitor 24", linea: "industria", grupo: "Empieza con uno", placas: ["7r-tour"], red: false, destacado: 3,
    corto: "Cuenta piezas y paros de una máquina que hoy no te dice nada.", fotos: ["7r-tour"],
    texto: "Se conecta a los sensores de 24 V de la máquina. Cuenta piezas, registra causas de paro y prende la torre de luz. El tablero se ve en la red local, sin nube.",
    sirve: ["Saber cuánto produce y cuánto para una máquina", "Andon con torre de luz y avisador", "Llevar los datos por Modbus RTU"],
    necesitas: ["Fuente de 24 V CC", "Sensores PNP de 24 V", "Riel DIN en un gabinete cerrado"],
    no: ["Sensores NPN directos", "Cargas de más de 30 V en el piloto", "Funciones de seguridad"],
    incluye: ["Equipo 7R Tour 24DC", "Programa de producción", "Tablero local"],
    datos: [["Salidas", "7 relés, cada uno con su común"], ["Entradas", "8 de 24 V, PNP"], ["Bus", "RS-485 aislado, Modbus RTU"], ["Montaje", "Riel DIN"], ["Alimentación", "24 V CC"], ["Límite por canal", "Por determinar con pruebas"]], refPrecio: "Referencia en estudio: $5,000 a $7,000 MXN por máquina", van: ["piloto", "capacitacion"], tecnica: "industrial", claves: "contador piezas oee andon paro produccion rele 7r tour" },

  { id: "rack-16", nombre: "AP Rack 16", linea: "industria", grupo: "Empieza con uno", placas: ["rack16"],
    corto: "16 salidas y 8 entradas. Va al frente y manda a los demás módulos.", fotos: ["rack-16", "rack-16_atras", "rack-16_abierto", "rack-16_disipador"],
    texto: "Cuando lo que te falta son salidas. Corre el programa de toda la cadena y suma módulos con un cable.",
    sirve: ["Muchas válvulas, luces o bobinas de 24 V", "Encabezar una cadena de módulos"], necesitas: ["Fuente de 12 a 30 V CC", "Un gabinete cerrado"], no: ["Ethernet: para eso está el PLC C24", "Funciones de seguridad"],
    incluye: ["Módulo con su caja", "AP Lógica y Panel AP"], con: [["Frente: I1 a I8 y COM", "Botones y sensores de 12 a 30 V. COM es su cable de regreso."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE de un módulo a ENTRA del siguiente."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: Q1 a Q16", "Cada bloque lleva dos salidas y +V en medio. La carga va entre +V y su Q."], ["Atrás: +V y 0V", "Alimentación de 12 a 30 V. Cada módulo la recibe de la fuente, no del cable AP LINK."]],
    datos: [["Salidas", "16 protegidas, corriente continua"], ["Entradas", "8 aisladas, 12 a 30 V"], ["Ampliación", "Dos conectores AP LINK"], ["Corriente por salida", "Por determinar con pruebas"], ["Disipador", "Base de aluminio opcional; según el cálculo, solo para más de 1 A por salida"]], van: ["in16", "ai8", "led8"], tecnica: "industrial", claves: "salidas modulo rack valvulas" },

  { id: "in16", nombre: "Módulo IN16", linea: "industria", grupo: "Amplía con módulos", placas: ["in16"], corto: "16 entradas más para botones y sensores.", fotos: ["in16", "in16_abierto"],
    texto: "Suma 16 entradas digitales a tu PLC C24 o Rack 16. Cada una tiene su luz.", sirve: ["Botoneras, finales de carrera y sensores", "Señales de 12 a 30 V"], necesitas: ["Un PLC C24 o un Rack 16 al frente"], no: ["Señales analógicas: usa el AI8"], incluye: ["Módulo con su caja"],
    con: [["Atrás: I1 a I16 y COM", "Botones y sensores de 12 a 30 V."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE de un módulo a ENTRA del siguiente."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: +V y 0V", "Alimentación de 12 a 30 V. Cada módulo la recibe de la fuente, no del cable AP LINK."]],
    datos: [["Entradas", "16 optoaisladas, 12 a 30 V"], ["Conexión", "AP LINK"]], van: ["plc-c24", "ai8"], tecnica: "industrial", claves: "entradas sensores botones digitales" },
  { id: "ai8", nombre: "Módulo AI8", linea: "industria", grupo: "Amplía con módulos", placas: ["ai8"], corto: "8 entradas para medir nivel, presión o temperatura.", fotos: ["ai8", "ai8_abierto"],
    texto: "Lee transmisores de 0 a 10 V o de 4 a 20 mA. Cada canal se elige por separado.", sirve: ["Nivel, presión, temperatura y flujo", "Sensores de 0-10 V o 4-20 mA"], necesitas: ["Un PLC C24 o un Rack 16 al frente", "Unos 15 V o más para transmisores de dos hilos"], no: ["Señales que exijan aislamiento entre canales"], incluye: ["Módulo con su caja"],
    con: [["Atrás: A1 a A8, +V y 0V", "Transmisores de 0-10 V o 4-20 mA, cada uno con su alimentación al lado."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE de un módulo a ENTRA del siguiente."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: +V y 0V", "Alimentación de 12 a 30 V. Cada módulo la recibe de la fuente, no del cable AP LINK."]],
    datos: [["Entradas", "8 analógicas de 16 bits"], ["Señal", "0-10 V o 4-20 mA"], ["Aislamiento", "Ninguno"], ["Conexión", "AP LINK"]], van: ["plc-c24", "ao4"], tecnica: "industrial", claves: "analogicas nivel presion temperatura 4-20 transmisor" },
  { id: "rl4", nombre: "Módulo RL4", linea: "industria", grupo: "Amplía con módulos", placas: ["rl4"], corto: "4 relés con contacto NA y NC, y 8 entradas.", fotos: ["rl4", "rl4_atras", "rl4_abierto"],
    texto: "Para mandar señales a otro equipo sin compartir su voltaje.", sirve: ["Permisos y señales a otros equipos", "Bobinas y avisadores de hasta 30 V"], necesitas: ["Fuente de 24 V CC", "Un PLC C24 o un Rack 16 al frente"], no: ["Cargas de 127 o 220 V: la placa no está diseñada para red"], incluye: ["Módulo con su caja"],
    con: [["Frente: I1 a I8 y COM", "Botones y sensores de 12 a 30 V. COM es su cable de regreso."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE de un módulo a ENTRA del siguiente."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: NA, C y NC", "Un bloque por relé. Entre C y NA cierra al activar; entre C y NC abre al activar."], ["Atrás: +V y 0V", "Alimentación de 24 V. Cada módulo la recibe de la fuente, no del cable AP LINK."]],
    datos: [["Salidas", "4 relés de contacto seco: NA, común y NC"], ["Protección", "Supresor en cada contacto para cargas con bobina"], ["Disipador", "No lleva; tapa con ranuras"], ["Uso", "Solo cargas de hasta 30 V"], ["Entradas", "8 de 12 a 30 V"], ["Alimentación", "24 V CC"]], van: ["plc-c24", "in16"], tecnica: "industrial", claves: "rele contacto seco" },
  { id: "ao4", nombre: "Módulo AO4", linea: "industria", grupo: "Amplía con módulos", placas: ["ao4"], corto: "4 salidas de 0 a 10 V para variadores y luminarias.", fotos: ["ao4", "ao4_abierto"],
    texto: "Fija un nivel, no solo encendido o apagado.", sirve: ["Referencia para equipos con entrada de 0-10 V", "Luminarias con driver de 0-10 V"], necesitas: ["Un PLC C24 o un Rack 16 al frente", "Unos 15 V o más para llegar a 10 V"], no: ["Señales aisladas de la red"], incluye: ["Módulo con su caja"],
    con: [["Frente: I1 a I8 y COM", "Botones y sensores de 12 a 30 V. COM es su cable de regreso."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE de un módulo a ENTRA del siguiente."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: AO1 a AO4 y 0V", "Señal de 0 a 10 V para variador o driver."], ["Atrás: +V y 0V", "Alimentación de 12 a 30 V. Cada módulo la recibe de la fuente, no del cable AP LINK."]],
    datos: [["Salidas", "4 de 0 a 10 V"], ["Entradas", "8 de 12 a 30 V"], ["Exactitud", "Por determinar con pruebas"], ["Aislamiento", "Ninguno"]], van: ["plc-c24", "ai8"], tecnica: "industrial", claves: "analogica salida 0-10 variador driver" },

  { id: "led8", nombre: "Módulo LED8", linea: "luz", grupo: "Luz y letreros", placas: ["led8"], destacado: 4, corto: "8 salidas con brillo para tiras y letreros LED.", fotos: ["led8", "led8_abierto"],
    texto: "Regula tiras y letreros de 12 o 24 V desde el panel.", sirve: ["Tiras LED de 12 o 24 V", "Letreros y cajas de luz por secciones"], necesitas: ["Fuente de 12 a 30 V CC del voltaje de tu tira"], no: ["Focos de 127 V", "LED de potencia que piden corriente constante"], incluye: ["Módulo con su caja"],
    con: [["Frente: I1 a I8 y COM", "Botones y sensores de 12 a 30 V. COM es su cable de regreso."], ["Frente: ENTRA y SIGUE", "La cadena AP LINK. De SIGUE de un módulo a ENTRA del siguiente."], ["Frente: USB", "Para cargar el programa y probar."], ["Atrás: Q1 a Q8", "La tira va entre +V y su Q."], ["Atrás: +V y 0V", "Alimentación de 12 a 30 V. Cada módulo la recibe de la fuente, no del cable AP LINK."]],
    datos: [["Salidas", "8 con brillo (PWM)"], ["Entradas", "8 de 12 a 30 V"], ["Alimentación", "12 a 30 V CC"], ["Corriente por canal", "Por determinar con pruebas"]], van: ["plc-c24", "a-medida"], tecnica: "industrial", claves: "tira letrero anuncio brillo dimmer pwm" },

  { id: "piezas-3d", nombre: "Accesorios de montaje", linea: "industria", grupo: "Accesorios", placas: [], min: 6, corto: "Clips, peines y anclajes de riel DIN para un tablero ordenado.", fotos: ["piezas"],
    texto: "Piezas para sujetar cables, cubrir borneras y fijar equipos al riel.", sirve: ["Ordenar y sujetar cables", "Fijar sensores M12", "Etiquetar el riel"], necesitas: ["Decirnos qué piezas y cuántas"], no: ["Piezas de seguridad eléctrica"], incluye: ["Las piezas que elijas"],
    datos: [["Modelos", "Más de 20 piezas imprimibles"], ["Material propuesto", "PETG o ABS"], ["Estado", "Sin imprimir ni probar"]], van: ["plc-c24"], tecnica: "materiales", claves: "clip riel din cable peine soporte" },

  { id: "a-medida", nombre: "Diseño a medida", linea: "servicios", grupo: "Servicios", servicio: true, corto: "Una placa, un programa o una integración para tu caso.", foto: "img/rustico/plc_banco_general.jpg",
    texto: "Cuéntanos qué quieres controlar. Revisamos si se puede, con qué piezas y qué habría que probar, y te mandamos una propuesta.", sirve: ["Casos que el catálogo no cubre", "Conectar equipos que ya tienes"], necesitas: ["Describir la máquina o instalación", "Fotos y placa de datos, si las tienes"], no: [], incluye: ["Revisión del caso", "Propuesta con alcance y precio por escrito"], datos: [["Cómo se cobra", "Según la propuesta que aceptes"]], van: ["capacitacion"], claves: "proyecto placa programa integracion" },
  { id: "capacitacion", nombre: "Capacitación", linea: "servicios", grupo: "Servicios", servicio: true, corto: "Automatización práctica para escuelas y talleres.", foto: "img/rustico/plc_caja_madera.jpg",
    texto: "Práctica de entradas, salidas y programación en escalera con AP Studio.", sirve: ["Escuelas técnicas", "Personal de mantenimiento"], necesitas: ["Decirnos cuántas personas y su nivel"], no: [], incluye: ["Temario acordado contigo", "Ejercicios en simulación"], datos: [["Modalidad", "Por acordar"]], van: ["a-medida"], claves: "curso escuela taller aprender" },
  { id: "piloto", nombre: "Prueba piloto de 30 días", linea: "servicios", grupo: "Servicios", servicio: true, corto: "Prueba el AP Monitor 24 en una máquina real, acompañado.", foto: "img/rustico/tablero_fuente.jpg",
    texto: "Buscamos de 3 a 5 plantas o integradores. Empieza cuando las primeras placas pasen sus pruebas de banco.", sirve: ["Plantas con máquinas sin datos", "Integradores"], necesitas: ["Una máquina con sensores de 24 V", "Permiso por escrito de la planta"], no: [], incluye: ["Instalación guiada", "Revisión de resultados al final"], datos: [["Duración", "30 días"], ["Inicio", "Sin fecha todavía"]], van: ["7r-tour"], claves: "piloto prueba planta" }
];
/* VITRINA: lo único que se ve en la tienda. Los demás productos siguen completos arriba, archivados: para volver a mostrar uno, agrega su id aquí;
   para mostrarlos todos, pon null. «a-medida» no sale en la lista, pero su página sigue abierta para quien quiera contar su caso. */
window.AP_VITRINA = ["plc-cerebro", "plc-fuerza"];
window.AP_SIN_LISTAR = ["a-medida"];
/* nombres de solicitudes anteriores a la tienda */
window.AP_NOMBRES_ANTES = { "ap-monitor-24": "AP Monitor 24", "7r-tour-ca": "7R Tour CA", "ap-gate": "AP GATE", "ap-io": "AP PRO DO8 · DI8 · AI4", "ap-uno": "AP UNO", "ap-rack-16": "AP Rack 16", "ap-rack-modulos": "Módulos AP Rack", "ap-panel": "Panel AP", "ap-accesorios": "Complementos 3D", "ap-energia": "AP Energía", "home-plug": "Home Plug", "home-switch": "Home Switch", "linea-luz": "Línea Luz", "consola": "Consola AP Base", "ap-studio": "AP Studio" };
window.AP_TIENDA = {
  todo: function () { return !window.AP_VITRINA || !!window.AP_MOSTRAR_TODO; },
  enLista: function (p) { return this.todo() || window.AP_VITRINA.indexOf(p.id) >= 0; },
  abiertos: function () { var t = this; return window.AP_CATALOGO.filter(function (p) { return t.enLista(p) || window.AP_SIN_LISTAR.indexOf(p.id) >= 0; }); },
  etapa: function (p) { var e = window.AP_ETAPAS || {}; return (p.placas || []).length ? Math.min.apply(null, p.placas.map(function (c) { return e[c] || 0; })) : 0; },
  minimo: function (p) { return p.servicio ? 0 : p.red ? 7 : (p.min || 6); },
  puedeVenderse: function (p) { return p.servicio || (!!(p.placas || []).length && this.etapa(p) >= this.minimo(p)); },
  estado: function (p, d) { var e = d && d.estado; if (["venta", "agotado", "pausa", "preventa"].indexOf(e) < 0) e = "preventa"; if (e === "venta" && !this.puedeVenderse(p)) e = "preventa"; return e; },
  precio: function (d) { var n = d && Number(d.precio); return isFinite(n) && n > 0 ? n : 0; },
  pesos: function (n) { return "$" + Math.round(n).toLocaleString("es-MX") + " MXN"; }
};
