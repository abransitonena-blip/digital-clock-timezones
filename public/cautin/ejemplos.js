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
para n de 25% a 100% por 25% {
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
` }
];
