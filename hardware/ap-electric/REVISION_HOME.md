# Lista para quien revisa: Home Cerebro + Potencia Mini

> Para una persona con experiencia en electrónica **que no dibujó estas placas**. Es la etapa 3 de [PROCESO.md](PROCESO.md), antes de pedir nada. Todo está verificado solo por software: ERC 0, DRC 0. Eso no dice si el diseño es correcto.

**Qué abrir:** `*_esquema.pdf` y `*_ensamble.pdf` (carpeta `3_guia` del paquete de banco) y las hojas de datos de los fabricantes. Imprime el ensamble al 100 % y mídelo con regla.

**Cómo contestar:** Sí / No / No sé. Con un solo «No» en la parte 1, no se pide la placa.

## 1. Lo que puede dañar a alguien (Potencia Mini, 127 V)

| # | Pregunta | Qué hay en el diseño | Respuesta |
|---|---|---|---|
| 1 | **¿Es aceptable que la línea de la carga no tenga fusible propio?** | F1 (T2A) solo protege la fuente y el varistor. L va directo del borne J1-1 al relé K1 y sale por LS: en un corto de la lámpara solo actúa el interruptor del circuito de la casa | |
| 2 | ¿Las pistas y los bornes de L y LS aguantan un corto hasta que dispare ese interruptor? | No está calculado. El límite de carga está por determinar | |
| 3 | ¿El aislamiento de la fuente basta para que alguien toque el Cerebro? | HLK-2M05: su hoja dice 3000 V CA en una parte y 2500 V CA en otra | |
| 4 | ¿El relé y el optoacoplador dan ese mismo nivel de aislamiento? | K1 HF46F-G (4000 V CA bobina-contacto según su hoja) y OK1 LTV-814S | |
| 5 | ¿Hay 6.4 mm entre red y baja tensión en todos lados, también bajo OK1, K1 y PS1? | Regla del DRC: 6.4 mm. Mídelo en la hoja impresa | |
| 6 | ¿Bastan 2.0 mm en aire y 2.4 mm en superficie entre conductores de red distintos? | Regla del DRC entre L, N, LS, SW y LF | |
| 7 | ¿El fusible es del valor correcto? | T2A puesto; la hoja de la fuente sugiere 1 A lento | |
| 8 | ¿Las resistencias del apagador soportan el voltaje y el calor? | RW1 y RW2, 100 kΩ cada una, en serie entre SW y OK1 | |
| 9 | ¿El varistor es el adecuado y está del lado correcto del fusible? | RV1 10D471K entre LF y N, después de F1 | |

## 2. Lo que haría que no funcione

| # | Pregunta | Qué hay en el diseño | Respuesta |
|---|---|---|---|
| 10 | ¿Las patas de la fuente coinciden con su hoja? | PS1: 1 = N, 2 = L con fusible, 3 = 0 V, 4 = 5 V. Huella dibujada por nosotros | |
| 11 | ¿Las patas del relé coinciden con su hoja? | K1: A1 = 5 V, A2 = transistor, 13 = L, 14 = LS. Huella dibujada por nosotros | |
| 12 | ¿El optoacoplador enciende con tan poca corriente? | Unos 0.6 mA a 127 V; del otro lado hay 100 kΩ a 3.3 V (unos 33 µA) | |
| 13 | ¿El transistor y el diodo del relé están bien puestos? | Q1 AO3400A con 10 kΩ a 0 V; D1 SS14 con el cátodo a 5 V | |
| 14 | ¿El regulador de 3.3 V sigue la hoja del fabricante? | U2 AP63203: 1 = salida, 2 y 3 = 5 V, 4 = 0 V, 5 = bobina, 6 = capacitor de 100 nF; L1 4.7 µH; 2 × 22 µF | |
| 15 | ¿La fuente de 400 mA alcanza con el Wi-Fi transmitiendo y el relé encendido? | Relé 40 mA en 5 V; C1 22 µF en la Mini y C3 10 µF en el Cerebro | |
| 16 | ¿Los pines de arranque del ESP32-C3 quedan bien? | IO2, IO8 e IO9 con 10 kΩ a 3.3 V; EN con 10 kΩ y 1 µF | |
| 17 | ¿Es aceptable que el botón del usuario sea también el de programación? | SW1 está en IO9: si se mantiene oprimido al volver la luz, entra al modo de carga y no controla nada hasta reiniciar | |
| 18 | ¿La zona de la antena está libre de cobre como pide su hoja? | 11 mm libres en el borde del Cerebro | |
| 19 | ¿Los dos conectores tienen el mismo orden y el cable no se cruza? | J1 del Cerebro y J4 de la Mini: 5 V, 0 V, relé, apagador | |
| 20 | ¿Se puede conectar por error el USB con el cable puesto? | J3 entra por D4, pero nada impide que PS1 y el USB alimenten a la vez | |

## 3. Al terminar

1. Escribe qué cambiarías, por orden de importancia.
2. Guarda la lista contestada y firmada (PDF o foto) en `banco/registros/`.
3. Crea ahí un registro por placa. Solo cuenta como aprobado si «resultado» dice `paso`:

```json
{
 "placa": "home_potencia_mini",
 "etapa": "revision",
 "unidad": "diseño",
 "fecha": "AAAA-MM-DD",
 "responsable": "nombre de quien revisó",
 "resultado": "paso",
 "evidencia": ["revision_home_potencia_mini.pdf"],
 "notas": ""
}
```

Repítelo con `home_cerebro` y corre `python3 tools/estado.py`. Esta revisión **no autoriza** a conectar 127 V: eso sigue en la parte E de [BANCO_HOME.md](BANCO_HOME.md), con una persona competente.
