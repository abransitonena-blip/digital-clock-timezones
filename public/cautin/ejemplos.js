/* Programas de muestra de Cautín. */
globalThis.EJEMPLOS = [
{ n: 'Revisar una main', c: `# Revisa la main antes de conectar la pantalla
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
` }
];
