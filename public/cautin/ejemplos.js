/* Programas de muestra de Cautín. */
globalThis.EJEMPLOS = [
{ n: 'Revisar una main', d: 1, c: `# Revisa la main antes de conectar la pantalla
sea v3 = pregunta("¿Cuánto da 3V3 contra GND?", V)

si v3 dentro de 3.2V a 3.4V {
  escribe "3V3 bien:", v3
} sino si v3 > 3.6V {
  alerta "Apaga. 3V3 está alto:", v3
  escribe "Sospecha del regulador 1117."
} sino {
  alerta "3V3 fuera de rango:", v3
  escribe "Revisa el 1117 o busca un corto."
}

sea v5 = pregunta("¿Cuánto da 5V en DISP?", V)
si v5 dentro de 5V ± 5% {
  escribe "5V bien:", v5
} sino {
  alerta "5V fuera de rango:", v5
}

si confirma("Apagada: ¿pita 5V con alguna señal?") {
  alerta "Hay corto. No conectes la pantalla."
} sino {
  escribe "Sin corto entre 5V y las señales."
}
` },
{ n: 'Resistencia para un LED', c: `# Calcula la resistencia de un LED
sea fuente = 12V
sea led = 2.1V
sea corriente = 15mA

sea r = (fuente - led) / corriente
sea p = (fuente - led) * corriente

escribe "Resistencia:", r
escribe "Potencia:", p

# Busca el valor comercial que sigue
para cada c en [470ohm, 560ohm, 680ohm, 820ohm, 1kohm] {
  si c >= r {
    escribe "Usa", c, "y pasan", (fuente - led) / c
    sal
  }
}
` },
{ n: '¿Se cae la fuente?', c: `# Compara la fuente quieta y con el motor en marcha
funcion revisa(nombre, quieta, moviendo, minimo) {
  sea caida = quieta - moviendo
  escribe nombre, "baja", caida, "(", redondea(caida / quieta * 100, 1), "% )"
  si moviendo < minimo {
    alerta nombre, "queda debajo de", minimo
    regresa falso
  }
  regresa verdadero
}

sea a = revisa("28 V", 28V, 26.1V, 26V)
sea b = revisa("5 V", 5.02V, 4.98V, 4.75V)

si a y b {
  escribe "La fuente no explica la falla."
} sino {
  escribe "Revisa fuente, cables y capacitores."
}
` },
{ n: 'Divisor con señal de 5 V', c: `# Baja una señal de 5V para una entrada de 3.3V
funcion divisor(v, arriba, abajo) {
  regresa v * abajo / (arriba + abajo)
}

sea pares = [[1kohm, 2kohm], [4.7kohm, 10kohm], [10kohm, 10kohm]]
para cada p en pares {
  sea sale = divisor(5V, p[1], p[2])
  si sale dentro de 2.4V a 3.6V {
    escribe p[1], "y", p[2], "dan", sale, "- sirve"
  } sino {
    escribe p[1], "y", p[2], "dan", sale, "- no sirve"
  }
}
` },
{ n: 'Cautín detecta el error', c: `# El lenguaje no deja mezclar unidades
sea v = 5V
sea i = 20mA

escribe "Dividir sí se puede:", v / i
escribe "Multiplicar también:", v * i
escribe "Sumar no:"
escribe v + i
` },
{ n: 'Arduino: vigila los 5 V', c: `# Avisa con un LED si los 5V se salen de rango.
# Une GND con GND. En A0 nunca pases de 5V.
# El divisor de 10k y 10k entrega la mitad.
sea led = 13

siempre {
  sea v = lee(A0) * 2
  si v dentro de 4.75V a 5.25V {
    apaga(led)
    escribe "Bien:", v
  } sino {
    prende(led)
    alerta "Fuera de rango:", v
  }
  espera(500ms)
}
` },
{ n: 'Arduino: ¿Habla esta señal?', c: `# Escucha una señal entre main y pantalla. Solo escucha, no manda nada.
# GND con GND. La señal al pin A0 con 1k en serie. Nunca más de 5V.
# Un pulso muy corto se puede escapar: repite la prueba.
siempre {
  escucha(A0, 2s)
  sea bajo = minimo(A0)
  sea alto = maximo(A0)
  sea n = cambios(A0)
  escribe "De", bajo, "a", alto, "- cambios:", n
  si n > 0 {
    escribe "Se mueve: esta línea lleva datos."
  } sino si bajo > 2V {
    escribe "Quieta en alto: en reposo, o es la que escucha."
  } sino si alto < 1V {
    escribe "Quieta en bajo: sin señal o en corto."
  } sino {
    escribe "Quieta a medio voltaje: revisa cable y GND."
  }
}
` },
{ n: 'Arduino: encoder A y B', c: `# A del encoder a A0 y B a A1. Une GND con GND.
# Gira el eje despacio, a mano. Deben salir las cuatro combinaciones.
sea vistas = [falso, falso, falso, falso]
sea cuenta = 0

siempre {
  sea a = lee(A0) > 2.5V
  sea b = lee(A1) > 2.5V
  sea k = 1
  si a { k = k + 2 }
  si b { k = k + 1 }
  si no vistas[k] {
    vistas[k] = verdadero
    cuenta = cuenta + 1
    escribe "A alta:", a, "- B alta:", b
    si cuenta == 4 {
      escribe "Salieron las cuatro: el encoder trabaja."
    }
  }
  espera(1ms)
}
` },
{ n: 'Arduino: guarda el mínimo', c: `# Mide cuánto se cae la fuente de 28V al mover un motor.
# Divisor: 82k arriba y 10k abajo, al pin A0.
funcion fuente() {
  regresa lee(A0) * (82kohm + 10kohm) / 10kohm
}

sea menor = fuente()
siempre {
  sea v = fuente()
  si v < menor {
    menor = v
    escribe "Nuevo mínimo:", menor
  }
  espera(5ms)
}
` },
{ n: 'Arduino: prueba un ventilador', c: `# El pin 9 manda la compuerta de un MOSFET, no el ventilador directo.
para cada n en [25%, 50%, 75%, 100%] {
  escribe "Potencia:", n * 100, "%"
  pulso(9, n)
  espera(2s)
}
apaga(9)
escribe "Listo"
` },
{ n: 'Señales del display en 5 V', d: 1, c: `# Main sola: las dos señales de DISP marcan 5V. ¿De dónde salen?
# Negro del multímetro en GND de la main.
sea r3 = pregunta("Encendida: ¿cuánto da 3V3 contra GND?", V)

si r3 > 3.6V {
  alerta "Apaga. 3V3 está alto:", r3
  escribe "Revisa el regulador de 3.3V y si 3V3 pita con 5V."
} sino si r3 < 3.2V {
  alerta "3V3 está bajo:", r3
  escribe "Mide la entrada del regulador y busca qué se calienta."
} sino {
  escribe "3V3 bien:", r3
  sea r = pregunta("Apagada: ohms entre 5V y la señal más baja", ohm)
  si r < 10ohm {
    alerta "Corto entre 5V y la señal:", r
  } sino {
    escribe "Sin corto:", r
    sea v = pregunta("Encendida, con 1k de la señal a GND: ¿cuánto queda?", V)
    si v < 1V {
      escribe "Es una señal débil: la sube una resistencia, no un corto."
      escribe "Prueba el display con 470 ohms en serie en cada señal."
    } sino si v > 4V {
      alerta "Algo empuja 5V con fuerza a la señal:", v
      escribe "No conectes el display. Revisa esa línea en la main."
    } sino {
      escribe "Queda en", v, "- anótalo y repite en la otra señal."
    }
  }
}
` },
{ n: 'Main y pantalla no se comunican', d: 1, c: `# Los cambios de hilos, siempre apagado. Usa 470 ohms en serie en cada señal.
si no confirma("¿3V3 de la main da de 3.2 a 3.4 V?") {
  alerta "Arregla primero 3V3. No conectes la pantalla."
} sino si confirma("Apagada: ¿pita 5V con alguna señal?") {
  alerta "Hay corto. No conectes la pantalla."
} sino si confirma("Señales en el primer orden: ¿mover Tilt en manual mueve la cabeza?") {
  escribe "Responde. Marca los hilos y deja ese orden."
} sino si confirma("Señales cruzadas: ¿ahora sí mueve?") {
  escribe "Responde cruzado. Marca los hilos y deja ese orden."
} sino si confirma("Main sola: ¿mueve los motores al encender?") {
  escribe "La main trabaja, pero no se entiende con esa pantalla."
  escribe "Pide al vendedor el diagrama del juego o el cambio."
} sino {
  alerta "La main no arranca sola."
  escribe "Revisa sus voltajes antes de culpar a la pantalla."
}
` },
{ n: 'Encoder de X o Y', d: 1, c: `# Encendido, sin mover el eje con motor. Mide cada señal contra GND.
sea v5 = pregunta("5V del encoder contra GND", V)

funcion cambia(nombre) {
  sea libre = pregunta(nombre + " con la ranura libre", V)
  sea tapada = pregunta(nombre + " con la ranura tapada", V)
  si abs(libre - tapada) > 2V {
    escribe nombre, "cambia bien"
    regresa verdadero
  }
  alerta nombre, "casi no cambia:", libre, "y", tapada
  regresa falso
}

si no (v5 dentro de 4.75V a 5.25V) {
  alerta "Arregla primero la alimentación:", v5
} sino {
  sea a = cambia("A")
  sea b = cambia("B")
  si a y b {
    si confirma("Gira muy lento: ¿hay un punto donde A y B son distintas?") {
      escribe "El encoder trabaja. Revisa polea, prisionero y orden de A y B."
    } sino {
      alerta "A y B van iguales: la main no sabe hacia dónde gira."
      escribe "Apagado, mide si A y B están unidas. Luego centra el disco."
    }
  } sino {
    escribe "Limpia la ranura y revisa esa señal hasta la main."
    escribe "Si en la main está bien el cable, cambia el encoder."
  }
}
` },
{ n: 'Sensor Hall de origen', d: 1, c: `# Encendido. Mide S contra GND y acerca el imán por sus dos caras.
sea v5 = pregunta("5V del sensor contra GND", V)
si no (v5 dentro de 4.75V a 5.25V) {
  alerta "Arregla primero la alimentación:", v5
} sino {
  sea lejos = pregunta("S sin imán", V)
  sea cerca = pregunta("S con el imán pegado", V)
  si abs(lejos - cerca) > 2V {
    escribe "El sensor cambia bien."
    si confirma("¿Cambia igual midiendo en el conector de la main?") {
      escribe "Sensor y cable bien. Revisa que el imán del eje pase cerca."
    } sino {
      alerta "El cable no lleva la señal hasta la main."
    }
  } sino si lejos < 1V {
    alerta "S se queda baja:", lejos
    escribe "Desconecta S de la main. Si sube, el corto está en la main."
  } sino {
    alerta "S se queda alta:", lejos
    escribe "Compara GND, S y 5V con los rótulos y prueba otro sensor."
  }
}
` },
{ n: 'Motor a pasos', d: 1, c: `# Apagado y con el motor desconectado de la main.
sea a = pregunta("Ohms de la primera bobina", ohm)
sea b = pregunta("Ohms de la segunda bobina", ohm)

si a < 0.3ohm o b < 0.3ohm {
  alerta "Bobina en corto. No conectes este motor."
} sino si a > 1kohm o b > 1kohm {
  alerta "Bobina abierta, o esos hilos no son pareja."
} sino si no (b dentro de a ± 10%) {
  alerta "Las bobinas no son iguales:", a, "y", b
  escribe "Mide otra vez con las puntas limpias. Si sigue, cambia el motor."
} sino si confirma("¿Algún hilo tiene continuidad con la carcasa?") {
  alerta "Bobina a carcasa. Cambia el motor."
} sino {
  escribe "Bobinas bien:", a, "y", b
  si confirma("Suelto de la banda: ¿el motor gira parejo?") {
    escribe "El motor está bien. Busca lo que atora la mecánica."
  } sino {
    escribe "Pruébalo en otra salida igual de la main."
    escribe "Si la falla se va con él, es motor o cable. Si no, es el driver."
  }
}
` },
{ n: 'Fuente mientras se mueve', d: 1, c: `# Pon el multímetro en MIN, mueve el eje y anota el menor valor.
funcion prueba(nombre, minimo) {
  sea v = pregunta("Mínimo de " + nombre, V)
  si v >= minimo {
    escribe nombre, "aguanta:", v
    regresa 0
  }
  alerta nombre, "se cae a", v, "y debe quedar en", minimo, "o más"
  regresa 1
}

sea malas = prueba("28V", 26V) + prueba("12V", 11.4V)
malas = malas + prueba("5V", 4.75V) + prueba("3V3", 3.2V)

si malas == 0 {
  escribe "La fuente aguanta. Busca la falla en motor, sensor o main."
} sino {
  escribe "Prueba otra vez con los motores desconectados."
  escribe "Si ya no se cae, algo consume de más. Si sigue, es la fuente."
}
` },
{ n: 'Lee la hoja de una pieza', d: 1, c: `# Busca en el catálogo de DATASHEET AP lo que trae impreso la pieza
sea marca = pregunta("¿Qué dice la pieza?", texto)
sea h = hoja(marca)
si h == nada {
  alerta "No está en el catálogo:", marca
} sino {
  escribe h.parte, "-", h.nombre
  para cada d en h.datos { escribe d + ":", h.datos[d] }
  escribe "Para medirla:"
  para cada m en h.medir { escribe m }
}
` },
{ n: 'Compara con la medida anterior', c: `# «guarda» y «recuerda» conservan datos aunque cierres la página
sea antes = recuerda("fuente")
sea ahora = pregunta("¿Cuánto da la fuente?", V)
si antes == nada {
  escribe "Primera medida:", ahora
} sino {
  sea cambio = ahora - antes
  escribe "Antes", antes, "y ahora", ahora
  si abs(cambio) > antes * 5% { alerta "Cambió", cambio en mV }
  sino { escribe "Sigue igual" }
}
guarda("fuente", ahora)
` },
{ n: 'Compara mediciones con fichas', c: `# Cada punto es una ficha: nombre, lo que debe dar y lo que midió
sea puntos = [
  {nombre: "28V", debe: 28V, midio: 27.6V},
  {nombre: "12V", debe: 12V, midio: 10.9V},
  {nombre: "5V", debe: 5V, midio: 5.04V},
  {nombre: "3V3", debe: 3.3V, midio: 3.29V}
]
funcion falla(p) = no (p.midio dentro de p.debe ± 5%)

sea malos = filtra(puntos, falla)
para cada p en malos {
  alerta p.nombre, "da", p.midio, "y debe dar", p.debe
}
escribe largo(puntos) - largo(malos), "de", largo(puntos), "bien"
escribe "Revisa primero:", une(transforma(malos, funcion(p) = p.nombre), ", ")
` },
{ n: 'Un programa que se prueba solo', c: `# «comprueba» detiene el programa si algo no se cumple
funcion divisor(v, arriba, abajo) = v * abajo / (arriba + abajo)

comprueba divisor(10V, 1kohm, 1kohm) == 5V
comprueba divisor(28V, 82kohm, 10kohm) < 5V, "cabe en Arduino"
escribe "La función está bien"

# «intenta» sigue aunque haya un error
intenta {
  escribe divisor(5V, 1kohm, 2V)
} sino {
  escribe "Lo detecté:", error
}
` }
];
