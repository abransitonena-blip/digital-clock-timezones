#!/usr/bin/env python3
"""Tablas DMX, menús y manuales oficiales de SteelPro.

  python3 -I herramientas/librerias.py CARPETA            librerias.json
  python3 -I herramientas/librerias.py CARPETA --manuales y manuales en man/

CARPETA trae lista.json ([grupo, nombre, zip]) y x/NN/ con cada paquete de
https://steelpro.mx/collections/librerias ya extraído (.r20 de Avolites y .pdf).
Los textos salen en inglés de la librería y aquí pasan a español. Lo que la
librería deja sin rangos se toma del manual impreso (MANUAL).
"""
import collections
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

SAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "datasheets")
WEB = "https://steelpro.mx/collections/librerias"

# paquete -> fichas del catálogo (la segunda lista: mismo aparato con otra clave)
IDS = {0: "eq-1030bar-beam", 1: "eq-245bar-beam", 2: "eq-352bar", 3: "eq-642-bar", 4: "eq-665-bar", 5: "eq-triton-240", 6: "eq-403mpr", 7: "eq-404-mpr",
       8: "eq-om-18rm-a", 9: "eq-wp-603par", 10: "eq-andromedax", 11: "eq-gemini", 12: "eq-melody", 13: "eq-razor", 14: "eq-variolaser-01li eq-variolaser-03li eq-variolaser-05li eq-variolaser-10li",
       15: "eq-varionet-5-5", 16: "eq-3615-edge-k", 17: "eq-488-str", 18: "", 19: "eq-mini-blind-400k", 20: "eq-light-moon", 21: "eq-7rh-lite", 22: "eq-2r-max", 23: "eq-2r-sm-gold",
       24: "eq-7rh-tour", 25: "eq-9rh-tour", 26: "eq-aerostar", 27: "eq-airtrek-h", 28: "eq-beam-100-wide", 29: "eq-chroma-291", 30: "eq-fractal-1915h", 31: "eq-gobos-90h",
       32: "eq-megabeam-b", 33: "eq-nova", 34: "eq-orbital", 35: "eq-penta-120h", 36: "eq-retroball-h", 37: "eq-lumen-pro-200", 38: "eq-studio-7r", 39: "eq-crazy-pyro", 40: "eq-pyro-pocket",
       41: "eq-pyromachineii", 42: "eq-atmosphere", 43: "", 44: "eq-hurricane-dmx", 45: "eq-inlander", 46: "eq-shot-1600dmx", 47: "eq-undertaker-fx", 48: "eq-atmos4", 49: "eq-vortex-1000",
       50: "eq-party-shot", 51: "eq-co2"}
CABEZA = set(range(21, 37))
HUMO = {42, 43, 44, 45, 46, 47, 48, 49, 50, 51}


def lista(a, paso, textos):
    return [[a + i * paso, a + i * paso + paso - 1, t] for i, t in enumerate(textos)]


def medios(n):
    s = ["Blanco", "Blanco y color 1"]
    for i in range(1, n + 1):
        s += [f"Color {i}", f"Color {i} y color {i + 1}" if i < n else f"Color {n} y blanco"]
    return s


T = lambda x="De 0 a 100 %": [[0, 255, x]]
NADA = "Sin función"
PCT = T()
GIRO20 = [[0, 127, "Ángulo fijo"], [128, 190, "Gira al revés, de rápido a lento"], [191, 192, "Detenido"], [193, 255, "Gira hacia adelante, de lento a rápido"]]
PRI20 = [[0, 9, NADA], [10, 100, "Prisma 1"], [101, 199, "Prisma 2"], [200, 255, "Prisma 3"]]
INF = [[0, 127, "Posición de 0 a 360°"], [128, 191, "Giro sin fin a la derecha"], [192, 255, "Giro sin fin a la izquierda"]]
RGBW = [["Rojo", PCT], ["Verde", PCT], ["Azul", PCT], ["Blanco", PCT]]
CORTO = [[0, 199, NADA], [200, 255, "Dispara con el modo del canal 2"]], [[0, 127, "Disparo corto"], [128, 255, "Disparo largo"]]
FUEGO = [[0, 254, NADA], [255, 255, "Flama"]]

# Tablas leídas del manual impreso, porque la librería no trae los rangos.
MANUAL = {
    0: {13: [["Tilt (eje Y)", T("Posición")], ["Velocidad del eje Y", T("Velocidad")], ["Dímer general", PCT], ["Strobo", T("Strobo")], *RGBW, ["Patrón", T("Elige el patrón")], ["Velocidad del patrón", T("Velocidad")],
              ["Color de fondo", T("Elige el color de fondo")], ["Tono de fondo", T("Luz del tono de fondo")], ["Reset", [[0, 149, NADA], [150, 255, "Reset"]]]]},
    17: {15: [["Dímer general", PCT], *RGBW, ["Cambio de color del modo RGB", T("Elige el color")], ["Modo RGB", T("Elige el programa")], ["Velocidad del modo RGB", T("Velocidad")], ["Modo blanco", T("Elige el programa")],
               ["Velocidad del modo blanco", T("Velocidad")], ["Strobo", T("Strobo")], ["Modo RGBW", T("Elige el programa")], ["Velocidad del modo RGBW", T("Velocidad")], ["Color del modo sombra", T("Elige el color")], ["Modo sombra", T("Modo sombra")]]},
    26: {17: [["Pan", T("Posición de 0 a 540°")], ["Tilt 1", [INF[0], [128, 191, "Giro sin fin, de rápido a lento"], [192, 255, "Giro sin fin al revés, de lento a rápido"]]],
              ["Tilt 2", [INF[0], [128, 191, "Giro sin fin, de rápido a lento"], [192, 255, "Giro sin fin al revés, de lento a rápido"]]], ["Velocidad de pan y tilt", T("Velocidad")], ["Dímer", PCT],
              ["Strobo", [[0, 10, "Apagado"], [11, 255, "Strobo"]]], *RGBW, ["Luz dorada", PCT], ["Láser rojo", [[0, 0, "Apagado"], [1, 255, "Encendido"]]], ["Láser verde", [[0, 0, "Apagado"], [1, 255, "Encendido"]]],
              ["Macro de luz", [[0, 6, NADA], [7, 132, "Efecto 1"], [133, 255, "Efecto 2"]]], ["Macro de motores", [[0, 6, NADA], [7, 132, "Rápido"], [133, 255, "Lento"]]],
              ["Macro completa", [[0, 49, "Obedece a los demás canales"], [50, 99, "Automático 1"], [100, 149, "Automático 2"], [150, 255, "Audiorítmico"]]], ["Reset", [[0, 240, NADA], [241, 255, "Reset después de 3 segundos"]]]]},
    29: {20: [["Color", lista(0, 5, medios(14)) + [[150, 200, "Giro continuo al revés, de rápido a lento"], [201, 255, "Giro continuo, de lento a rápido"]]],
              ["Strobo", [[0, 3, "Cerrado"], [4, 103, "Strobo, de lento a rápido"], [104, 107, "Abierto"], [108, 207, "Strobo de pulso, de lento a rápido"], [208, 212, "Abierto"], [213, 251, "Strobo al azar, de lento a rápido"], [252, 255, "Abierto"]]],
              ["Dímer", PCT], ["Gobos", lista(0, 5, ["Abierto"] + [f"Gobo {i}" for i in range(1, 14)]) + [[70, 125, "Giro continuo, de rápido a lento"], [126, 130, "Detenido"], [131, 190, "Giro continuo al revés, de lento a rápido"]]
                               + lista(191, 5, [f"Gobo {i} temblando" for i in range(1, 14)])],
              ["Prisma 1", PRI20], ["Giro de prisma 1", GIRO20], ["Prisma 2", PRI20], ["Giro de prisma 2", GIRO20], ["Frost", [[0, 9, NADA], [10, 100, "Frost 1"], [101, 199, "Frost 2"], [200, 255, "Frost 3"]]],
              ["Enfoque", T("De cerca a lejos")], ["Enfoque fino", T("Ajuste fino")], ["Pan", T("Posición de 0 a 450°")], ["Pan fino", T("Ajuste fino de 0 a 2.1°")], ["Tilt", T("Posición de 0 a 270°")], ["Tilt fino", T("Ajuste fino de 0 a 1°")],
              ["Velocidad de pan y tilt", T("De rápido a lento")], ["Aro LED", [[0, 9, "Apagado"], [10, 49, "Encendido"], [50, 89, "Strobo"], [90, 129, "Pulso que sube"], [130, 169, "Pulso que baja"], [170, 209, "Se ilumina o se apaga poco a poco"], [210, 249, "Strobo de la máquina"], [250, 255, "Encendido"]]],
              ["Efecto del aro", T("Efectos")], ["Velocidad del aro", T("Detenido, luego de lento a rápido")],
              ["Lámpara y reset", [[0, 99, NADA], [100, 105, "Apaga la lámpara"], [106, 149, NADA], [150, 155, "Encendido, si lo tiene"], [156, 199, NADA], [200, 205, "Enciende la lámpara (espera 30 segundos)"], [206, 254, NADA], [255, 255, "Reset"]]]]},
    34: {28: [["Pan", T("Posición de 0 a 540°")], ["Pan fino", T("Ajuste fino de 0 a 2.1°")], ["Tilt", T("Posición de 0 a 270°")], ["Tilt fino", T("Ajuste fino de 0 a 1°")], ["Velocidad de pan y tilt", T("De rápido a lento")],
              ["Reset", [[0, 250, NADA], [251, 255, "Reset después de 5 segundos"]]], ["Dímer", [[0, 9, "Cerrado"], [10, 255, "Abierto"]]], ["Láser rojo", PCT], ["Láser verde", PCT], ["Láser azul", PCT],
              ["Strobo", [[0, 9, NADA], [10, 255, "Strobo, de lento a rápido"]]],
              ["Color del dibujo", [[0, 34, "Color fijo: blanco, rojo, azul, morado, cian, amarillo, verde"], [35, 39, "Cambio de color general"], [40, 44, "Color original del dibujo"], [45, 46, "Arcoíris"], [47, 214, "De 2 a 32 segmentos de color"], [215, 247, "Mezclas de color simuladas"], [248, 255, "Degradado"]]],
              ["Velocidad del color", [[0, 9, "Color quieto"], [10, 127, "Cambio de color, de lento a rápido"], [128, 255, "Cambio al revés, de lento a rápido"]]],
              ["Grupo de dibujos", [[0, 24, "Geométricos 1"], [25, 49, "Geométricos 2"], [50, 74, "Con borde resaltado"], [75, 99, "De puntos"], [100, 124, "Animaciones"], [125, 255, NADA]]],
              ["Dibujo", T("Elige el dibujo del grupo")], ["Tamaño del dibujo", T("Tamaño a mano")],
              ["Tamaño automático", [[0, 15, "Tamaño del dibujo"], [16, 55, "Crece"], [56, 95, "Se encoge"], [96, 135, "Acercamiento"], [136, 175, "Ciclo de dos puntos"], [176, 215, "Ciclo de tres puntos"], [216, 255, "Ciclo de cuatro puntos"]]],
              ["Giro en el centro", [[0, 127, "Ángulo"], [128, 191, "Velocidad de giro"], [192, 255, "Velocidad de giro al revés"]]], ["Giro horizontal", [[0, 127, "Posición"], [128, 255, "Velocidad"]]], ["Giro vertical", [[0, 127, "Posición"], [128, 255, "Velocidad"]]],
              ["Posición horizontal del dibujo", T("Posición")], ["Posición vertical del dibujo", T("Posición")], ["Onda", [[0, 1, "Sin ondas"], [2, 255, "Tamaño y velocidad de la onda"]]],
              ["Trazo gradual", [[0, 1, NADA], [2, 63, "Trazo a mano 1"], [64, 127, "Trazo a mano 2"], [128, 153, "Aumenta solo"], [154, 179, "Disminuye solo"], [180, 255, "Aumenta y luego disminuye"]]],
              ["Programa integrado", [[0, 1, NADA], [2, 202, "Un efecto, cabeza a mano"], [203, 234, "Líneas, animación o exterior, cabeza a mano"], [235, 242, "Líneas, cabeza automática"], [243, 255, "Todos los efectos, cabeza automática"]]],
              ["Velocidad del programa", [[0, 1, "La del equipo"], [2, 255, "De lento a rápido"]]], ["Luz auxiliar", [[0, 1, "Apagada"], [2, 69, "Color"], [70, 79, "Cambio de color"], [80, 89, "Degradado"], [90, 255, "Macros"]]], ["Velocidad de la luz auxiliar", T("De lento a rápido")]]},
    35: {15: [[n, T("El manual no da los números")] for n in ["Pan", "Tilt", "Dímer", "Strobo", "Color", "Gobos", "Giro del disco de gobos", "Giro del gobo", "Enfoque", "Prisma", "Velocidad de pan y tilt", "Pan fino", "Tilt fino", "Efecto del aro", "Reset"]]},
    36: {16: [["Pan", T("Posición de 0 a 540°")], ["Pan fino", T("Ajuste fino")], ["Tilt", INF], ["Tilt fino", T("Ajuste fino")], ["Velocidad de pan y tilt", T("De lento a rápido")], ["Dímer general", PCT],
              ["Strobo", [[0, 9, "Abierto"], [10, 249, "Strobo, de lento a rápido"], [250, 255, "Abierto"]]], *RGBW,
              ["Aro de color (LED 5050)", [[0, 15, NADA], [16, 31, "Rojo"], [32, 47, "Verde"], [48, 63, "Azul"], [64, 79, "Amarillo"], [80, 95, "Rosa"], [96, 111, "Cian"], [112, 127, "Todo el brillo"], [128, 255, "Cambio de color, de rápido a lento"]]],
              ["Luz automática", [[0, 5, NADA], [6, 10, "Efecto 1"], [11, 20, "Efecto 2"], [21, 189, "Efecto 3"], [190, 240, "Efecto 4"], [241, 255, "Efecto 5"]]], ["Motores automáticos", [[0, 15, NADA], [16, 127, "Automático"], [128, 255, "Audiorítmico"]]],
              ["Velocidad de motores automáticos", [[0, 15, NADA], [16, 127, "De lento a rápido"], [128, 255, "Sensibilidad al sonido"]]], ["Reset", [[0, 249, NADA], [250, 255, "Reset después de 5 segundos"]]]]},
    39: {5: [["Flama 1", FUEGO], ["Flama 2", FUEGO], ["Flama 3", FUEGO], ["Todas las flamas", FUEGO], ["Tiempo del efecto", T("De 0.5 a 6 segundos")]]},
    40: {2: [["Disparo", CORTO[0]], ["Tipo de disparo", CORTO[1]]]},
    41: {2: [["Disparo", CORTO[0]], ["Tipo de disparo", CORTO[1]]]},
    45: {3: [["Niebla", T("Apagar o prender")], ["Ventilador", T("Velocidad del ventilador")], ["Salida de humo", T("Cantidad de humo")]]},
}
MANUAL[36][14] = [f for i, f in enumerate(MANUAL[36][16]) if i not in (1, 3)]

# Menú de la pantalla: [clave, opciones, qué hace]
TFT = [["Address", "001 a 512", "Dirección DMX"], ["All Reset", "Annu / Exec", "Reset de todo el equipo. Exec es hacerlo"], ["XY Reset", "Annu / Exec", "Reset solo de pan y tilt"], ["EFF Reset", "Annu / Exec", "Reset solo de los efectos"],
       ["RunMode", "DMX / Musc / Auto1 / Auto2", "Quién manda: consola, sonido o programa"], ["Dmx Clear", "Open / Off", "Al perder la señal: Open regresa al inicio, Off se queda como estaba"],
       ["LampDefa", "Open / Off", "Lámpara encendida al arrancar"], ["ShortCut", "Open / Off", "Los discos buscan el camino más corto"], ["XSet · Yreverse", "Off / Open", "Invierte pan o tilt"], ["XY Speed", "Fast / Norm / Slow", "Velocidad de pan y tilt"],
       ["XY Fback", "Open / Off", "Regresa a su lugar si alguien mueve la cabeza (usa los encoder)"], ["Dis_Reve", "Natu / Revl", "Voltea la pantalla"], ["Language", "Engh / Chin", "Idioma"], ["TFT saver", "Open / Off", "Apaga la pantalla después de 60 segundos"],
       ["Manual", "000 a 255", "Mueve cada motor sin consola"], ["Settings / Tools", "", "Ajustes del fabricante, con clave"]]
LEDP = lambda ch: [["ADDR", "A001 a A512", "Dirección DMX"], ["CHND", ch, "Cantidad de canales"]]
INV = [["PAN · TILT", "NO / YES", "Invierte cada eje"], ["DISP", "NO / YES", "Voltea la pantalla"]]
MENU = {
    21: TFT, 24: TFT, 25: [x for x in TFT if x[0] not in ("Dmx Clear", "TFT saver")] + [["Dmx Mode", "16CH / 20CH", "Cantidad de canales"], ["DmxLamp", "Off / Open", "Deja prender la lámpara desde la consola"], ["DMX Level", "", "Enseña los números que llegan de la consola"]],
    22: LEDP("16CH") + [["SLND", "DMX / AUTO / SOUD / SLOW", "Quién manda"]] + INV + [["SENS", "0 a 100", "Sensibilidad al sonido"], ["LED", "ON / OFF", "Pantalla siempre prendida"], ["TEMP", "", "Temperatura"], ["VER", "", "Versión del programa"], ["FACT", "NO / YES", "Ajustes de fábrica"]],
    23: LEDP("10CH / 14CH") + [["SHND", "SLAV / SOUD / AUTO", "Esclavo, sonido o automático"], ["SENS", "0 a 100", "Sensibilidad al sonido"], ["LED", "ON / OFF", "Prende o apaga la lámpara"]] + INV + [["MANU", "PAN, TILT, COLOR, GOBO, PRIS, DIMM, STROB", "Mueve cada motor sin consola"], ["TEMP", "", "Temperatura de la lámpara"], ["LOAD", "YES / NO", "Ajustes de fábrica"]],
    26: LEDP("17CH") + [["SHND", "DMX / ATO1 / ATO2 / SOUD", "Quién manda"], ["PAN · TIL1 · TIL2", "YES / NO", "Invierte cada eje"], ["SENS", "0 a 100", "Sensibilidad al sonido"], ["LED", "ON / OFF", "Luz de la pantalla"], ["VER", "V104", "Versión del programa"], ["RSET", "YES / NO", "Ajustes de fábrica"]],
    27: LEDP("26CH") + [["Shou", "d512", "Obedece a la consola"], ["Shou", "rEd, GrEE, bLuE, Uht1, LESr, LESG, Uht2", "Prende un color, láser o strobo para probarlo"], ["Shou", "A1, A2, A3, S1, S2", "Automático o sonido"], ["SPEd", "A1 a A9", "Velocidad del automático"], ["irc", "On / Off", "Control remoto"], ["rSt", "NO / YES", "Reset del equipo"]],
    28: LEDP("17CH") + [["SLnd", "Auto / Soun / Dmx", "Quién manda"]] + INV + [["Temp", "", "Temperatura de la luz"], ["Fact", "No / Yes", "Ajustes de fábrica"], ["Ajuste fino: Pan · Tilt · Fr", "-127 a 128", "Corre el cero de pan, tilt y enfoque"]],
    29: [["Standard", "Address / DMX mode", "Dirección y modo de canales"], ["Effect mode", "No / Yes", "Los discos buscan el camino más corto"], ["Started lamp", "Off / On", "Lámpara encendida al arrancar"], ["No signal", "Clear / Hold", "Qué hace al perder la señal"], ["XY encoder", "No / Yes", "Corrige solo el error de pan y tilt"],
         ["X · Y · Focus · Zoom inversion", "No / Yes", "Invierte cada eje"], ["Info → Error List", "", "Lista de errores: léela antes de abrir la cabeza"], ["Info → Lamp timer", "", "Horas de la lámpara"], ["Info → Equip TEMP / Head TEMP", "", "Temperaturas"], ["Info → FAN Speed", "RPM", "Velocidad de cada ventilador"], ["Reset", "", "Reset"], ["Advanced", "", "Ajustes del fabricante, con permiso"]],
    30: [["DMX Addr", "001 a 512", "Dirección DMX"], ["Encoder", "Yes / No", "Regresa a su lugar si alguien mueve la cabeza"], ["Pan · Tilt Reverse", "Yes / No", "Invierte cada eje"], ["No Signal", "Close / Hold", "Sin señal: regresa al inicio o se queda"], ["Run Mode", "DMX / Auto / Sound", "Quién manda"], ["Channel", "16 / 22 / 30CH", "Cantidad de canales"],
         ["Manual", "000 a 255", "Mueve cada función sin consola"], ["Info → HALL", "01101", "Enseña qué sensores Hall ven su imán: un 0 o un 1 por sensor"], ["Factory", "", "Ajustes con clave"]],
    31: LEDP("10CH / 12CH") + [["SLnd", "Auto / SL 1 / SL 2", "Maestro, consola o esclavo"], ["SHnd", "SH 0 a SH 3", "Efecto automático"], ["Soud", "on / oFF", "Audiorítmico"], ["bLnd", "bLAc / Hold / Soun / Auto", "Qué hace al perder la señal"], ["rPAN · rTiL", "no / YES", "Invierte cada eje"], ["rEst", "rst", "Reset"]],
    32: [["Ajuste fino", "Sostén MENU 5 segundos", "Corre el cero de pan y tilt"]],
    33: LEDP("14CH") + [["ATO1 a ATO3", "", "Automáticos"], ["SOUND", "SND1 a SND9", "Audiorítmico"], ["PAN · TIL1", "YES / NO", "Invierte cada eje"], ["Menú oculto", "Sostén MENU", "Abre MTO1 a MTO5"], ["MTO1 a MTO5", "0 a 255", "Corre el cero de cada motor"]],
    34: [["Address Code", "1 a 512", "Dirección DMX"], ["Mode Settings", "0 a 9", "Consola, red, azar, líneas, animación, texto, programa, dibujo, exterior o espera"], ["Shake Head Setting", "Automatic / Manual", "Movimiento de la cabeza"], ["Level · Vertical Calibration", "0 a 255", "Corre el cero de pan y tilt"], ["Motor Phase", "X+ / Y+", "Invierte los motores"]],
    36: LEDP("14CH / 16CH") + [["SLND", "NAST / SLAV", "Maestro o esclavo"], ["Shnd", "sound / auto", "Audiorítmico o automático"]] + INV + [["Manu", "pan, tilt, 5050, red, green, blue, white, dimmer, strobe", "Mueve cada función sin consola"], ["Test", "", "Prueba automática"], ["RSET", "yes / no", "Ajustes de fábrica"]],
    42: [["A001 a A255", "", "Dirección DMX"], ["P000 a P100", "", "Potencia de humo"], ["L1 · L2 · L3", "1 a 9", "Cambio de color: pulso, gradual o dímer"], ["r · G · b", "000 a 255", "Rojo, verde y azul"]],
    43: [["Addr", "001 a 512", "Dirección DMX"], ["Pump", "001 a 100 %", "Cantidad de niebla (bomba)"], ["Wind", "001 a 100 %", "Aire (ventilador)"], ["Interval", "001 a 200 s", "Espera entre disparos"], ["Duration", "001 a 200 s", "Duración del disparo"], ["-UP-", "", "Está calentando"], ["---", "", "Lista"]],
    44: [["A001 a A512", "", "Dirección DMX"], ["P001 a P100", "", "Potencia de humo"], ["d001 a d900", "", "Duración del disparo"], ["I001 a I900", "", "Espera entre disparos"], ["Led0 a Led9", "", "Luces automáticas"]],
    45: [["Warming up", "", "Está calentando"], ["Ready Haze", "", "Lista para disparar"], ["Interval set", "", "Espera entre disparos"], ["Duration set", "", "Duración del disparo"], ["DMX512", "", "Dirección DMX"], ["Volume Set", "", "Cantidad de humo"], ["FLUID Set", "", "Sensor de líquido"], ["FanSpeed Set", "", "Velocidad del ventilador"]],
    46: [["A001 a A512", "", "Dirección DMX"], ["P001 a P100", "", "Potencia de humo"], ["L101 a L109", "", "Strobo"], ["L201 a L309", "", "Cambio de color automático"], ["r · G · b", "000 a 255", "Rojo, verde y azul"]],
    47: [["Interval", "1 a 200", "Espera entre disparos"], ["Duration", "1 a 200", "Duración del disparo"], ["DMX512", "ADD 1 a ADD 512", "Dirección DMX"], ["Fluid", "ON / OFF", "Sensor de líquido"], ["Volume", "1 a 100", "Cantidad de niebla"], ["FanSpeed", "1 a 100", "Velocidad del ventilador"]],
    48: [["Warm Up: xx%", "", "Está calentando"], ["Ready start", "", "Lista"], ["Work Mode", "A / B / C", "Niebla y burbujas, solo niebla o solo burbujas"], ["Fog volume", "1 a 100 %", "Cantidad de niebla"], ["Wind for fog", "1 a 9", "Aire para la niebla"], ["Bubbles moto", "1 a 9", "Velocidad de las aspas"], ["DC pump set", "1 a 9", "Líquido de burbujas"],
         ["Fluid sensor", "on / off", "Protección por falta de líquido"], ["Heating Failed!", "", "Falla: no calentó"], ["Heat Over!", "", "Falla: se pasó de temperatura"]],
    49: [["A", "001 a 512", "Dirección DMX"], ["P", "001 a 100", "Cantidad de niebla"], ["R · G · B", "001 a 255", "Rojo, verde y azul"], ["-UP-", "", "Está calentando"], ["---", "", "Lista"]],
}
NOTA = {
    25: "En la librería oficial, los nombres de los canales 14 y 15 no coinciden con sus rangos: el 14 se llama velocidad y describe el aro, y el 15 se llama aro y describe el reset. Aquí van tal cual; confírmalos en el equipo.",
    23: "La lámpara tarda en enfriar. LED en este menú prende y apaga la lámpara, no la pantalla.",
    29: "El manual impreso se salta el renglón «Color 1» y repite un número en frost. Aquí van con el paso de 5 en 5 que usan los demás modelos.",
    35: "El manual de este modelo solo da el orden de los canales.",
    43: "Tarda de 4 a 5 minutos en calentar. El sensor debe quedar cubierto de agua.",
    47: "Tarda de 4 a 5 minutos en calentar. El sensor debe quedar cubierto de agua.",
    49: "Tarda de 4 a 5 minutos en calentar.",
}

FIJAS = {
    "no function": NADA, "not specified": NADA, "unspecified": NADA, "generic": NADA, "movement position": "Posición", "pulse slow-fast": "Pulso, de lento a rápido", "auto pan": "Pan automático", "auto tilt": "Tilt automático", "auto pan tilt": "Pan y tilt automáticos",
    "sound sensitivity near-far": "Sensibilidad al sonido", "ring strobe": "Strobo del aro", "w/y strobe slow-fast": "Strobo, de lento a rápido", "auto colour": "Color automático", "auto color": "Color automático", "single colour": "Un solo color", "select colour": "Elige el color",
    "flash off": "Strobo apagado", "direct colour change": "Cambio directo de color", "colour pulse": "Pulso de color",
    "full bright": "Todo el brillo", "open": "Abierto", "closed": "Cerrado", "hold": "Se queda como está", "maintain": "Se queda como está", "stop": "Detenido", "stopped": "Detenido", "off": "Apagado", "rainbow": "Arcoíris", "rainbow effect": "Arcoíris",
    "jump": "Salto de color", "gradual": "Cambio gradual", "slow change": "Cambio lento", "frost": "Frost", "prism": "Prisma", "angle": "Ángulo fijo", "no rotation": "Sin giro", "reverse rotation": "Gira al revés", "forward rotation": "Gira hacia adelante",
    "white": "Blanco", "red": "Rojo", "green": "Verde", "blue": "Azul", "yellow": "Amarillo", "purple": "Morado", "magenta": "Magenta", "cyan": "Cian", "orange": "Naranja", "pink": "Rosa", "turquoise": "Turquesa", "amber": "Ámbar", "cold": "Frío",
    "sync strobe": "Strobo parejo", "pulse strobe": "Strobo de pulso", "open pulse": "Pulso que abre", "closed pulse": "Pulso que cierra", "random strobe": "Strobo al azar", "gradual strobe": "Strobo gradual", "reverse change": "Giro continuo al revés",
    "colour change": "Giro continuo", "gobo change": "Giro continuo", "reverse gobo change": "Giro continuo al revés", "reverse colour change": "Giro continuo al revés", "colour rotation": "Giro continuo", "colour reverse slow-fast": "Giro continuo al revés, de lento a rápido",
    "gobo reverse slow-fast": "Giro continuo al revés, de lento a rápido", "reverse gobo slow-fast": "Giro continuo al revés, de lento a rápido", "colour rotate fast-slow": "Giro continuo, de rápido a lento", "gobo rotate fast-slow": "Giro continuo, de rápido a lento",
    "gobo change fast-slow": "Giro continuo, de rápido a lento", "colour change fast-slow": "Giro continuo, de rápido a lento", "colour change slow-fast": "Giro continuo, de lento a rápido", "gobo change slow-fast": "Giro continuo, de lento a rápido",
    "prism rotate fast-slow": "Prisma girando, de rápido a lento", "warm to cool": "De cálido a frío", "random mode": "Al azar", "strobe closed": "Strobo cerrado",
    "motor reset hold": "Reset de motores", "counter slow-fast": "Giro sin fin al revés, de lento a rápido", "counterclockwise slow-fast": "Giro sin fin al revés, de lento a rápido", "ccw slow-fast": "Giro sin fin al revés, de lento a rápido",
    "clockwise slow-fast": "Giro sin fin, de lento a rápido", "cw slow-fast": "Giro sin fin, de lento a rápido", "rotation fast-slow": "Giro sin fin, de rápido a lento", "reverse fast-slow": "Giro sin fin al revés, de rápido a lento", "reverse slow-fast": "Al revés, de lento a rápido",
    "rotate fast-slow": "Gira, de rápido a lento", "rotate slow-fast": "Gira, de lento a rápido", "all blades together": "Todas las aspas", "air flow for bubbles": "Aire para las burbujas", "zoom small-large": "De chico a grande", "focus near-far": "De cerca a lejos",
    "air column closed-open": "De cerrada a abierta", "single strobe": "Strobo simple", "multi strobe": "Strobo múltiple", "multi strob": "Strobo múltiple", "strobe effect": "Strobo", "led colour speed": "Velocidad del color", "effects": "Efectos",
    "full colour": "Todos los colores", "master dimmer": "De 0 a 100 %", "master dim": "De 0 a 100 %", "dimmer": "De 0 a 100 %", "see ch mode table": "Lo que hace depende del canal de modo", "effects (details not shown)": "Efectos",
}
CAN = {
    "ring auto fx": ["Efectos automáticos del aro", "aro"], "ring fx speed": ["Velocidad del aro", "aro"], "ring strobe": ["Strobo del aro", "aro"], "led strobe": ["Strobo", "stroboled"], "led speed": ["Velocidad del color", "vel"], "led mode": ["Modo de color", "macro"], "strobe color": ["Color del strobo", "stroboled"], "colour bar": ["Color de la barra", "macro"],
    "pattern lib": ["Biblioteca de dibujos", "patron"], "pattern select": ["Dibujo", "patron"], "shape select": ["Dibujo", "patron"], "feature select": ["Función", "macro"], "dynamic fx": ["Efecto en movimiento", "patron"], "rotate centre": ["Giro en el centro", "patron"], "rotate y": ["Giro vertical", "patron"], "rotate x": ["Giro horizontal", "patron"],
    "gradual draw": ["Trazo gradual", "patron"], "draw gradient": ["Trazo gradual", "patron"], "h wave": ["Onda horizontal", "patron"], "auto scale": ["Tamaño automático", "patron"], "speed sens": ["Velocidad y sensibilidad", "vel"], "programs sound": ["Programas con sonido", "macro"], "auto sound": ["Automático y sonido", "macro"], "colour program": ["Programa de color", "macro"],
    "horizontal rot": ["Giro horizontal", "patron"], "vertical rot": ["Giro vertical", "patron"], "pattern rotate": ["Giro del dibujo", "patron"], "horizontal mov": ["Movimiento horizontal", "patron"], "vertical mov": ["Movimiento vertical", "patron"], "mode colour": ["Color del modo", "macro"], "text fx": ["Efecto de texto", "macro"], "laser fx": ["Efecto de láser", "laser"],
    "eye dim": ["Dímer del ojo", "dimerled"], "auto macro": ["Macro automática", "macro"], "colour speed": ["Velocidad del color", "vel"], "laser speed": ["Velocidad del láser", "vel"], "smd colour": ["Color del aro", "aro"], "led": ["LED", "mezcla"],
    # nombre del canal (sin números, en minúsculas) -> [nombre en español, clave de FN_DMX]
    "tilt": ["Tilt", "tilt"], "y motor": ["Tilt (eje Y)", "tilt"], "speed": ["Velocidad", "vel"], "y speed": ["Velocidad del tilt", "vel"], "tilt speed": ["Velocidad del tilt", "vel"], "reset": ["Reset", "reset"], "shutter": ["Strobo", "strobo"],
    "red": ["Rojo", "mezcla"], "green": ["Verde", "mezcla"], "blue": ["Azul", "mezcla"], "white": ["Blanco", "mezcla"], "amber": ["Ámbar", "mezcla"], "purple": ["Morado", "mezcla"], "yellow": ["Amarillo", "mezcla"], "cool white": ["Blanco frío", "mezcla"], "warm white": ["Blanco cálido", "mezcla"],
    "master dim": ["Dímer general", "dimer"], "dimmer": ["Dímer", "dimer"], "fine light": ["Luz fina", "dimer"], "strobe": ["Strobo", "strobo"], "flash": ["Strobo", "strobo"], "shutter strobe": ["Strobo", "strobo"], "speed strobe": ["Velocidad y strobo", "strobo"], "pan": ["Pan", "pan"],
    "pan fine": ["Pan fino", "fino"], "tilt fine": ["Tilt fino", "fino"], "xy speed": ["Velocidad de pan y tilt", "vel"], "move speed": ["Velocidad de movimiento", "vel"], "pan speed": ["Velocidad de pan", "vel"], "gobo speed": ["Velocidad de gobos", "vel"], "focus speed": ["Velocidad de enfoque", "vel"],
    "colour wheel": ["Color", "color"], "gobo wheel": ["Gobos", "gobo"], "gobos": ["Gobos", "gobo"], "gobo": ["Gobos", "gobo"], "prism": ["Prisma", "prisma"], "prism rotate": ["Giro de prisma", "giro"], "prism rot": ["Giro de prisma", "giro"], "frost": ["Frost", "frost"],
    "frost rainbow": ["Frost y arcoíris", "frost"], "rainbow fx": ["Arcoíris", "arco"], "focus": ["Enfoque", "foco"], "zoom": ["Zoom", "zoom"], "fine zoom": ["Zoom fino", "zoom"], "lamp reset": ["Lámpara y reset", "lampara"], "smd ring": ["Aro de adorno", "aro"], "smd ring fx": ["Efecto del aro", "aro"],
    "smd speed": ["Velocidad del aro", "aro"], "macro reset": ["Macros y reset", "macro"], "macro mode": ["Quién manda", "macro"], "macro fx": ["Efectos de color", "macro"], "auto mode": ["Automático", "macro"], "xy effects": ["Efectos de pan y tilt", "macro"], "led spin": ["Giro de los LED", "infinito"],
    "z rotate": ["Giro sin fin", "infinito"], "motor rotate": ["Giro del motor", "infinito"], "tilt rotate": ["Tilt", "infinito"], "panel rot": ["Giro del panel", "tilt"], "red laser": ["Láser rojo", "laser"], "green laser": ["Láser verde", "laser"], "blue laser": ["Láser azul", "laser"],
    "gold strobe": ["Strobo", "stroboled"], "gold light": ["Luz dorada", "dimerled"], "colour temp": ["Temperatura de color", "temp"], "auto colour": ["Color automático", "macro"], "fx speed": ["Velocidad del efecto", "vel"], "smoke": ["Humo", "humo"], "fog density": ["Cantidad de niebla", "humo"],
    "fog output": ["Cantidad de niebla", "humo"], "smoke output": ["Cantidad de humo", "humo"], "fan speed": ["Ventilador", "aire"], "air": ["Aire", "aire"], "air bubble": ["Aire de las burbujas", "aire"], "air column": ["Columna de CO2", "gas"], "bubbles": ["Burbujas", "burbuja"], "bubble blades": ["Aspas de burbujas", "burbuja"],
    "motor mode": ["Motores automáticos", "macro"], "mode select": ["Modo", "macro"], "move y": ["Tilt", "tilt"], "move x": ["Pan", "pan"], "x speed": ["Velocidad", "vel"], "move position": ["Posición del motor", "tilt"], "built colors": ["Colores integrados", "macro"],
}
CPAL = {"colour": "color", "color": "color", "colours": "colores", "speed": "velocidad", "mode": "modo", "strobe": "strobo", "effect": "efecto", "fx": "efecto", "effects": "efectos", "programs": "programas", "program": "programa", "pattern": "dibujo", "laser": "láser", "led": "LED", "rgb": "RGB", "smd": "aro",
        "ring": "aro", "red": "rojo", "green": "verde", "blue": "azul", "white": "blanco", "dim": "dímer", "dimmer": "dímer", "auto": "automático", "sound": "sonido", "text": "texto", "wave": "onda", "waves": "ondas", "rotate": "giro", "rot": "giro", "size": "tamaño", "scale": "tamaño", "select": "elegido", "shape": "figura",
        "horizontal": "horizontal", "vertical": "vertical", "mov": "movimiento", "lib": "biblioteca", "dynamic": "dinámico", "draw": "trazo", "gradual": "gradual", "gradient": "gradual", "group": "grupo", "graphic": "dibujos", "centre": "centro", "area": "zona", "beam": "haz", "panel": "panel", "change": "cambio", "chg": "cambio",
        "direction": "dirección", "dir": "dirección", "macro": "macro", "eye": "ojo", "sens": "sensibilidad", "bar": "barra", "feature": "función", "w": "blanco", "y": "ámbar", "x": "X", "h": "horizontal", "light": "luz"}
PATRON = {"pattern", "waves", "wave", "draw", "shape", "graphic", "scale", "rotate", "horizontal", "vertical", "dynamic"}


def cap(s):
    return s[:1].upper() + s[1:]


def canal(n):
    n = n.strip().replace("RGB S", "RGB s")
    nums = re.findall(r"\d+(?:-\d+)?", n)
    k = re.sub(r"\s+", " ", re.sub(r"\s*[Ss]?\d+(?:-\d+)?", "", n)).strip().lower()
    suf = " " + nums[0] if nums and n != "5050 RGB" else ""
    if k in CAN:
        return [CAN[k][0] + suf, CAN[k][1]]
    m = re.fullmatch(r"(red|green|blue|white) (?:g|total)|(?:g|total) (red|green|blue|white)", k)
    if m:
        return [cap(CPAL[m[1] or m[2]]) + (" general" if "total" in k else " del grupo" + suf), "mezcla"]
    p = k.split()
    if len(p) == 2 and p[1] in ("dim", "dimmer", "led") or len(p) == 2 and p[0] in ("dimmer", "beam", "panel", "ring", "auto"):
        color = next((x for x in p if x in ("red", "green", "blue", "white", "w", "y")), None)
        if color:
            de = {"beam": " del haz", "panel": " de los paneles", "ring": " del aro"}.get(p[0], "")
            return [cap(CPAL[color]) + de + suf, "aro" if p[0] == "ring" else "mezcla"]
    t = [CPAL.get(x, x) for x in p]
    if len(t) == 2 and p[1] in ("speed", "mode", "strobe", "size", "rot", "rotate", "mov", "scale", "macro", "fx", "chg", "change", "dir", "direction", "select", "lib", "group", "sens"):
        t = [t[1], "de" if p[1] not in ("mov", "rot") or p[0] == "pattern" else "", t[0]]
    cl = "patron" if p and p[0] in PATRON else "vel" if "speed" in p else "aro" if p and p[0] in ("ring", "smd") else "strobo" if "strobe" in p else "laser" if "laser" in p else "dimer" if "dim" in p or "dimmer" in p else "macro"
    return [cap(re.sub(r"\s+", " ", " ".join(t))).strip() + suf, cl]


def valor(t):
    t = t.strip().rstrip("%").strip() if t.strip().startswith("%") else t.strip()
    if re.search(r"%\d*d", t):
        t = re.sub(r"%\d*d.*", "", t).strip()
        if not t:
            return "De 0 a 100 %"
    t = re.sub(r"\s*\(ranges not supplied\)", "", t)
    b = re.sub(r"\bcolor\b", "colour", t.lower())
    if b in FIJAS:
        return FIJAS[b]
    m = re.fullmatch(r"(?:motor )?reset(?: after| hold)? ?(\d+)? ?s?(?:ec)?", b)
    if m:
        q = " de los motores" if b.startswith("motor") else ""
        return "Reset" + q + ("" if not m[1] else f" (sostén {m[1]} segundos)" if "hold" in b else f" después de {m[1]} segundos")
    m = re.fullmatch(r"lamp (on|off)(?: hold (\d+)s?)?(?: (xy|colour|gobos))?", b)
    if m:
        return ("Enciende" if m[1] == "on" else "Apaga") + " la lámpara" + (f" (sostén {m[2]} segundos)" if m[2] else {"xy": " y mueve pan y tilt", "colour": " y mueve color", "gobos": " y mueve gobos"}.get(m[3], ""))
    m = re.fullmatch(r"(open|white|colour ?\d+) ?\+ ?(open|white|colour ?\d+|\d+)", b)
    if m:
        f = lambda x: "color " + re.search(r"\d+", x)[0] if re.search(r"\d", x) else "blanco"
        return cap(f(m[1])) + " y " + f(m[2])
    m = re.fullmatch(r"colour ?(\d+)", b)
    if m:
        return "Color " + m[1]
    m = re.fullmatch(r"gobo shake (\d+)|gobo (\d+) shake", b)
    if m:
        return f"Gobo {m[1] or m[2]} temblando"
    m = re.fullmatch(r"(\d+) face prism", b)
    if m:
        return f"Prisma de {m[1]} caras"
    m = re.fullmatch(r"(?:gobo|frost|colour change|automatic|auto|effect|sound mode|sound|program|warm|prism|jump|gradual|jump change|colour fade|laser fx|auto colour|auto dimmer|auto dim|colour chg|multi auto) ?(\d+)", b)
    if m:
        k = b[:m.start(1)].strip()
        return {"gobo": "Gobo", "frost": "Frost", "colour change": "Cambio de color", "colour chg": "Cambio de color", "automatic": "Automático", "auto": "Automático", "effect": "Efecto", "sound mode": "Audiorítmico", "sound": "Audiorítmico", "program": "Programa", "warm": "Cálido", "prism": "Prisma", "jump": "Salto",
                "gradual": "Cambio gradual", "jump change": "Salto de color", "colour fade": "Cambio gradual", "laser fx": "Efecto de láser", "auto colour": "Color automático", "auto dimmer": "Dímer automático", "auto dim": "Dímer automático", "multi auto": "Automático múltiple"}[k] + " " + m[1]
    m = re.fullmatch(r"(jump|gradient|pulse) (\d+)-(\d+)", b)
    if m:
        return {"jump": "Saltos", "gradient": "Degradados", "pulse": "Pulsos"}[m[1]] + f" {m[2]} a {m[3]}"
    m = re.fullmatch(r"all (jump|gradient|pulse)", b)
    if m:
        return "Todos los " + {"jump": "saltos", "gradient": "degradados", "pulse": "pulsos"}[m[1]]
    m = re.fullmatch(r"(pan|tilt)( fine)? 0-([\d.]+) deg|(?:rotate|position|tilt|rotation) (?:0-)?(\d+)(?: deg)?|(pan|tilt)( fine)? ([\d.]+) deg", b)
    if m:
        g = m[3] or m[4] or m[7]
        return (f"Ajuste fino de 0 a {g}°" if m[2] or m[6] else f"Posición de 0 a {g}°") if g not in ("255",) else "Posición"
    m = re.fullmatch(r"manual ch(\d+)-(\d+)", b)
    if m:
        return f"Obedece a los canales {m[1]} a {m[2]}"
    if b == "manual 5ch":
        return "Obedece a los canales 1 a 5"
    m = re.fullmatch(r"blades? (.+)", b)
    if m:
        return "Aspa " + m[1] if "+" not in m[1] else "Aspas " + m[1].replace("+", ", ")
    m = re.fullmatch(r"(\d+) segments?(?: (\d+) steps)?", b)
    if m:
        return m[1] + " segmentos de color"
    col = {"red": "rojo", "green": "verde", "blue": "azul", "white": "blanco", "yellow": "amarillo", "cyan": "cian", "purple": "morado", "orange": "naranja"}
    p = b.split()
    if len(p) > 1 and all(x in col for x in p):
        return cap(", ".join(col[x] for x in p[:-1]) + " y " + col[p[-1]])
    if re.fullmatch(r"(red|green|blue|white) (group \d+ 0-100%|s\d)", b) or re.fullmatch(r"(red|green|blue) laser 0-255|fog output 1-100%", b):
        return "De 0 a 100 %"
    if re.fullmatch(r"(flash|gold strobe( 2)?) 0-255.*", b):
        return "Strobo" + (" (0 es apagado)" if "off" in b else "")
    if b == "reset 0-255":
        return "Reset"
    orden = ""
    for a, o in (("slow-fast", ", de lento a rápido"), ("fast-slow", ", de rápido a lento"), ("dark-bright", ", de oscuro a brillante")):
        if a in b:
            b, orden = b.replace(a, "").strip(), o
    if b == "slow to fast": return "De lento a rápido"
    if b == "fast to slow": return "De rápido a lento"
    if orden and re.fullmatch(r"(rgb|white|colour|scale|fx|effect|xy|pan|tilt|gobo|focus|motor|pan tilt|vertical|horizontal|)\s*(speed|)", b.strip()):
        return cap(orden[2:])
    if b in ("strobe", "blasting flash", "flash frequency", "flash", "strobe speed"):
        return "Strobo" + orden
    if b in ("jump", "gradual"):
        return ("Salto de color" if b == "jump" else "Cambio gradual") + orden
    if re.fullmatch(r"[a-z /0-9]*\b(dimmer|dim|red|green|blue|white|amber|purple|yellow|light|dimm?er)\b[ \d]*(0-(100%|255|100)|\(0=off\)|0=off|[\d=\-()off ]*|)", b) and "strobe" not in b:
        return "De 0 a 100 %"
    if re.search(r"\b0-255$", b):
        b = b[:-5].strip()
    if re.fullmatch(r".*\bspeed\b.*", b) or b.endswith("sens"):
        return "Velocidad o sensibilidad" if "sens" in b else "Velocidad y strobo" if "strobe" in b else "Velocidad" + orden
    if b in ("pan", "tilt", "y motor") or b.startswith("panel rot") or b.startswith("tilt position"):
        return "Posición"
    if b in ("pan fine", "tilt fine"):
        return "Ajuste fino"
    x = {"focus": "De cerca a lejos", "zoom": "Abre o cierra el haz", "smd ring effects": "Efectos del aro", "strobe": "Strobo", "all effects": "Todos los efectos", "colour select": "Elige el color", "select colour": "Elige el color", "single colour": "Un solo color", "option colour": "Elige el color", "static": "Quieto",
         "air on": "Aire encendido", "air off": "Aire apagado", "strobe off": "Strobo apagado", "laser off": "Láser apagado", "gradual colour change": "Cambio gradual de color", "colour jump": "Salto de color", "auto colour change": "Cambio de color automático", "acoustic strobe": "Strobo con el sonido", "rotation speed": "Velocidad de giro",
         "manual": "A mano", "positive dir": "Hacia adelante", "negative dir": "Hacia atrás", "master dim": "De 0 a 100 %"}.get(b)
    if x:
        return x + orden
    return "?" + t


LASER = {  # palabra por palabra, para los láser de dibujos
    "fixed colours": "Colores fijos", "fixed colour": "Color fijo", "preset colour": "Color original del dibujo", "pattern colour": "Color original del dibujo", "general change": "Cambio de color general", "general colour": "Cambio de color general", "gradual colour": "Degradado", "pattern selection": "Elige el dibujo", "shape selection": "Elige el dibujo",
    "size selection": "Elige el tamaño", "manual pattern size": "Tamaño a mano", "manual size": "Tamaño a mano", "pattern size": "Tamaño del dibujo", "dynamic fx size": "Efecto en movimiento", "random line fx": "Líneas al azar", "random anim fx": "Animaciones al azar", "random gravity fx": "Efectos de gravedad al azar", "max random fx": "Efectos grandes al azar",
    "all random fx": "Todos al azar", "all random effects": "Todos al azar", "rotation angle": "Ángulo", "horizontal angle": "Ángulo", "vertical angle": "Ángulo", "horizontal rotation": "Ángulo", "vertical rotation": "Ángulo", "horizontal position": "Posición", "vertical position": "Posición", "wave amplitude": "Tamaño de la onda", "no waves": "Sin ondas",
    "auto draw increase": "Trazo que aumenta", "auto draw decrease": "Trazo que disminuye", "auto draw inverse": "Aumenta y disminuye al revés", "auto draw same dir": "Aumenta y disminuye igual", "auto draw same direction": "Aumenta y disminuye igual", "no draw": "Sin trazo gradual", "double loop": "Ciclo doble", "triple loop": "Ciclo triple", "quad loop": "Ciclo cuádruple",
    "double irregular loop": "Ciclo doble", "triple irregular loop": "Ciclo triple", "quadruple irregular loop": "Ciclo cuádruple", "circle effect": "Círculos", "circular effect": "Círculos", "animation effect": "Animación", "line effect": "Líneas", "exterior effect": "Exterior", "pattern centre fx": "Dibujo en el centro", "extend pattern fx": "Dibujo extendido",
    "horizontal fast-slow": "Movimiento horizontal, de rápido a lento", "vertical slow-fast": "Movimiento vertical, de lento a rápido", "colour effect": "Efectos de color", "rgb auto fx": "Efectos automáticos", "rgb sound": "Audiorítmico", "white auto fx": "Efectos automáticos", "white sound": "Audiorítmico", "strobe moving": "Strobo con movimiento",
    "running moving": "Corre con movimiento", "strobe no move": "Strobo sin movimiento", "running no move": "Corre sin movimiento", "fx direction": "Dirección", "colour chg": "Cambio de color", "sound active": "Audiorítmico", "automatic": "Automático", "sound mode": "Audiorítmico", "static characters": "Letras quietas", "built-in colours": "Colores integrados", "sound random": "Audiorítmico al azar", "random sound": "Audiorítmico al azar",
    "led ring fx": "Efectos del aro", "smd ring fx": "Efectos del aro",
}


def texto(t):
    b = re.sub(r"\bcolor\b", "colour", t.strip().lower())
    if b in LASER:
        return LASER[b]
    for p, f in ((r"(\d+) (?:colour mixes|mixed colours)", "{} mezclas de color"), (r"static (?:group|graphics) (\d+)", "Dibujos quietos {}"), (r"ilda (?:group|animation) (\d+)", "Animaciones {}"), (r"manual draw (\d+)", "Trazo a mano {}"), (r"repeat (\d+) points", "Repite {} puntos"),
                 (r"moving (\d+) directions", "Se mueve en {} direcciones"), (r"area (\d+)", "Zona {}"), (r"sound (\d+) moving", "Audiorítmico {} con movimiento"), (r"sound (\d+) no move", "Audiorítmico {} sin movimiento"), (r"(\d+) to (\d+) degrees", "Posición de {} a {}°"), (r"effects (\d+-\d+).*", "Efectos {}"), (r"rotation (\d+)", "Posición de 0 a {}°"),
                 (r"dmx ch(\d+) mode", "Obedece a los canales DMX"), (r"see ch.*", "Depende del canal de modo"), (r"(\d+) colour str.*", "{} colores con strobo"), (r"gobo \d+ rt|gobo rotate|shutter strobe|colour|gobo|led ring fx", "El manual no da los números")):
        m = re.fullmatch(p, b)
        if m:
            return f.format(*[x for x in m.groups()])
    return valor(t)


def leer_xml(f):
    r = ET.parse(f).getroot()
    A = {}
    for a in r.iter():
        if a.tag.endswith("Attribute") and a.get("ID") and a.get("Name"):
            v = [[*(int(x) for x in q.get("Dmx").split("~")), q.get("Name")] for q in a if q.tag.endswith("Function") and "~" in (q.get("Dmx") or "")]
            A.setdefault(a.get("ID"), [a.get("Name"), v])
    for m in r.iter():
        if m.tag.endswith("Mode") and m.get("Channels"):
            c = {}
            for a in m.iter():
                if a.tag.endswith("Attribute") and a.get("ChannelOffset"):
                    c[int(a.get("ChannelOffset").split(",")[0])] = A[a.get("ID")]
            return [c[k] for k in sorted(c)]


def leer(f):
    t = open(f, encoding="latin1").read().replace("\r\n", "\n").replace("\r", "\n")
    if "<" in t[:10]:
        return leer_xml(f)
    d = re.search(r"^DMX\s*\n(.*?)^\s*END", t, re.S | re.M)
    if not d:
        return None
    C = {}
    for l in d[1].split("\n"):
        q = re.match(r'\s*(\S+)\s+(\S+)\s+(\S+)\s+([\d,]+)\s+.*?"([^"]*)"', l)
        if q:
            C.setdefault(q[4], q[5])
    R = {k: [[int(a), int(b), x.strip()] for a, b, x in re.findall(r'^\s*(\d+)\s+(\d+)\s+"([^"]*)"', v, re.M)] for k, v in re.findall(r"^\s*RANGE\s+(\d+)\s*\n(.*?)^\s*REND", t, re.S | re.M)}
    return [[C[k], R.get(str(j + 1), [])] for j, k in enumerate(C)]


MCL = [("velocidad", "vel"), ("fino", "fino"), ("láser", "laser"), ("giro de prisma", "giro"), ("giro del gobo", "gobo"), ("giro del disco", "gobo"), ("arcoíris", "arco"), ("prisma", "prisma"), ("lámpara", "lampara"), ("reset", "reset"), ("strobo", "strobo"), ("aro ", "aro"), ("del aro", "aro"), ("aro de", "aro"), ("dímer", "dimer"), ("color fondo", "macro"), ("dibujo", "patron"),
       ("onda", "patron"), ("trazo", "patron"), ("giro ", "patron"), ("tamaño", "patron"), ("pan", "pan"), ("tilt", "tilt"), ("gobo", "gobo"), ("frost", "frost"), ("enfoque", "foco"), ("flama", "fuego"), ("disparo", "fuego"), ("tiempo del efecto", "fuego"), ("ventilador", "aire"), ("humo", "humo"), ("niebla", "humo"), ("luz dorada", "dimerled"), ("rojo", "mezcla"),
       ("verde", "mezcla"), ("azul", "mezcla"), ("blanco", "mezcla"), ("color", "color")]


def de_manual(i, filas):
    s = []
    for n, r in filas:
        k = next((c for p, c in MCL if p in n.lower()), "macro")
        if n in ("Blanco", "Rojo", "Verde", "Azul"): k = "mezcla"
        if k == "tilt" and any("sin fin" in x[2] for x in r): k = "infinito"
        if k == "color" and i in (0, 17, 34): k = "macro" if i != 34 else "patron"
        if n.startswith("Modo"): k = "macro"
        s.append([n, k, r])
    return s


def hacer(base):
    L = json.load(open(base + "/lista.json"))
    S, falta = [], collections.Counter()
    for i, (g, nombre, url) in enumerate(L):
        modos, vistos = [], set()
        for f in sorted(glob.glob(f"{base}/x/{i:02d}/*.r20")):
            c = leer(f)
            if not c or not any(x[1] for x in c):
                continue
            s = []
            for n, r in c:
                nn, k = canal(n)
                rr = [[a, b, texto(x)] for a, b, x in r]
                if not rr: rr = T("La librería no da los números")
                if k == "tilt" and any("sin fin" in x[2] for x in rr): k = "infinito"
                if k in ("strobo", "dimer") and i not in CABEZA: k = {"strobo": "stroboled", "dimer": "dimerled"}[k]
                if k in ("strobo", "dimer") and i in (26, 27, 28, 30, 32, 33, 36): k = {"strobo": "stroboled", "dimer": "dimerled"}[k]
                if nn == "Color" and k == "macro" and i in CABEZA: k = "color"
                for x in rr:
                    if x[2][0] == "?": falta[x[2]] += 1; x[2] = x[2][1:]
                s.append([nn, k, rr])
            if len(s) in (MANUAL.get(i) or {}) or repr(s) in vistos:
                continue
            vistos.add(repr(s))
            modos.append({"n": len(s), "c": s})
        for n, filas in (MANUAL.get(i) or {}).items():
            assert n == len(filas), (i, n, len(filas))
            c = de_manual(i, filas)
            if i in (26, 36, 17, 0): c = [[a, {"strobo": "stroboled", "dimer": "dimerled"}.get(b, b), r] for a, b, r in c]
            modos.append({"n": n, "c": c, "m": 1})
        modos.sort(key=lambda m: m["n"])
        nom = re.sub(r"^Manual y Librer[ií]as\s*", "", nombre).strip()
        o = {"i": i, "n": nom, "g": "cabeza" if i in CABEZA else "humo" if i in HUMO else "luz", "ids": IDS[i].split(), "zip": url, "modos": modos}
        if i in MENU: o["menu"] = MENU[i]
        if i in NOTA: o["nota"] = NOTA[i]
        if os.path.exists(f"{SAL}/man/{i:02d}.pdf"): o["man"] = f"man/{i:02d}.pdf"
        S.append(o)
    json.dump({"web": WEB, "l": S}, open(SAL + "/librerias.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print(len(S), "paquetes,", sum(len(o["modos"]) for o in S), "tablas,", os.path.getsize(SAL + "/librerias.json") // 1024, "KB; sin tabla:", [o["n"] for o in S if not o["modos"]])
    if falta: print("SIN TRADUCIR", dict(falta))


def un_manual(par):
    """PDF ligero: cada página como imagen de 24 colores, texto buscable y sin la póliza de garantía."""
    import io
    import pymupdf
    from PIL import Image
    base, i = par
    f = sorted(glob.glob(f"{base}/x/{i:02d}/*.pdf"))[:1]
    if not f:
        return 0
    d, s = pymupdf.open(f[0]), pymupdf.open()
    for n, p in enumerate(d):
        if n and n == len(d) - 1:
            continue  # la última siempre es la garantía
        z = 1500 / max(p.rect.width, p.rect.height * .66)
        x = p.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=False)
        im = Image.frombytes("RGB", (x.width, x.height), x.samples).quantize(24, dither=Image.Dither.NONE)
        b = io.BytesIO()
        im.save(b, "PNG")
        q = s.new_page(width=p.rect.width, height=p.rect.height)
        q.insert_image(q.rect, stream=b.getvalue())
        w = pymupdf.TextWriter(q.rect)
        for x0, y0, x1, y1, t, *_ in p.get_text("words"):
            w.append((x0, y1 - (y1 - y0) * .2), t + " ", fontsize=max(3, (y1 - y0) * .75))
        w.write_text(q, render_mode=3)
    o = f"{SAL}/man/{i:02d}.pdf"
    s.save(o, garbage=3, deflate=True, use_objstms=1)
    return os.path.getsize(o)


def manuales(base):
    import multiprocessing
    os.makedirs(SAL + "/man", exist_ok=True)
    with multiprocessing.Pool() as p:
        print("manuales:", sum(p.map(un_manual, [(base, i) for i in IDS], chunksize=1)) // 1024, "KB")


if __name__ == "__main__":
    if "--manuales" in sys.argv: manuales(sys.argv[1])
    hacer(sys.argv[1])
