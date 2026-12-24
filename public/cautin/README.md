# Cautín 0.4

Lenguaje de programación en español con unidades eléctricas.

- `cautin.js`: valores, leer y armar. No usa `eval` ni bibliotecas.
- `motor.js`: compila el árbol a funciones y lo corre; también revisa sin correr (`analiza`). Una función nueva va en `FN` (y en `arduino.js` si pasa a la tarjeta).
- `arduino.js`: convierte un programa en un sketch de Arduino Uno.
- `pantalla.js`: corre un programa en la página y simula los pines. También la usa el cuaderno de DATASHEET AP (`public/datasheets/cautin.js`, que arma `herramientas/biblioteca.py`).
- `ejemplos.js`: programas de muestra.
- `index.html`: editor y manual.
- `prueba.mjs`: pruebas. Se corren con `node public/cautin/prueba.mjs`.
