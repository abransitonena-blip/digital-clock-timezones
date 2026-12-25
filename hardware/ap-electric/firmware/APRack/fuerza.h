// PLC Fuerza: fusible electrónico por canal. Portable: sin Arduino, sin memoria dinámica. No es una función de seguridad ni sustituye al interruptor de CC externo.
//
// Tres vigilancias, todas con disparo retenido (la salida queda apagada hasta que el cabeza la manda a 0 y la vuelve a encender, con 5 s de espera como mínimo):
//   · corriente por canal con curva de calentamiento: aguanta el arranque de motores y lámparas, corta la sobrecarga sostenida (1.2 x el límite: ~15 s; 1.5 x: ~7 s; ver paso())
//   · corriente total de la placa: si se sostiene arriba del límite, corta la salida que más consume
//   · temperatura del cobre junto a los interruptores: aviso y corte total
// La medición sale de la pata IS del BTT6010 (I / 3900) sobre 1 kΩ y un ADS1115. Exactitud del fabricante: ±9-10 % desde 4 A, ±18 % a 2 A, ±40 % a 0.5 A.
#pragma once
#include <stdint.h>

namespace fuerza {

constexpr int N = 8;
constexpr uint16_t LIMITE_MAX_MA = 9000, LIMITE_MIN_MA = 500, TOTAL_MA = 40000;
constexpr uint8_t T_AVISO = 75, T_CORTE = 90, T_NORMAL = 80;          // °C en el cobre; tras un corte por temperatura no se rearma hasta bajar de T_NORMAL
constexpr uint32_t REARME_MS = 5000, FONDO_MS = 300;
constexpr float TAU_S = 10.0f, TAU_TOTAL_S = 5.0f, MARGEN2 = 1.1025f;  // MARGEN2 = 1.05²: hasta 5 % arriba del límite no dispara

// ADS1115 a ±4.096 V (0.125 mV por cuenta) sobre 1 kΩ con kILIS = 3900: 0.4875 mA por cuenta. A partir de 3.25 V la entrada está en su tope (3.3 V):
// son más de 12.6 A o la corriente de falla que da el propio interruptor.
inline bool aCorriente(int16_t raw, uint16_t* mA) {
  float v = raw > 0 ? raw * 0.4875f : 0.0f;
  *mA = v > 65535.0f ? 65535 : (uint16_t)v;
  return raw >= 26000;                                                 // true = tope de la medición
}
// TMP1075: 12 bits con signo, 0.0625 °C por cuenta, alineados a la izquierda
inline float aGrados(uint8_t alto, uint8_t bajo) { return (int16_t)((alto << 8) | bajo) / 256.0f; }

struct Fusible {
  uint16_t limite[N];
  uint8_t disparos = 0;            // bit i = la salida i+1 está cortada y retenida
  bool avisoTemp = false, corteTemp = false, totalAlto = false;
  uint32_t suma = 0;               // mA
  float calor[N], calorTotal = 0;
  uint32_t desde[N], fondo[N];
  uint8_t previas = 0;             // lo que pedía el cabeza en el paso anterior

  Fusible() { for (int i = 0; i < N; i++) { limite[i] = LIMITE_MAX_MA; calor[i] = 0; desde[i] = 0; fondo[i] = 0; } }
  bool ponerLimite(int k, long mA) { if (k < 1 || k > N || mA < LIMITE_MIN_MA || mA > LIMITE_MAX_MA) return false; limite[k - 1] = (uint16_t)mA; return true; }
  void disparar(int i, uint32_t t) { if (!(disparos >> i & 1)) { disparos |= (uint8_t)(1u << i); desde[i] = t; } }

  // t y dt en ms; pedidas = máscara que manda el cabeza; tope = bit i si la medición está en su tope; tempC = la mayor de los sensores; hayTemp = al menos un sensor contesta.
  // Devuelve la máscara que se puede aplicar.
  uint8_t paso(uint32_t t, uint32_t dt, uint8_t pedidas, const uint16_t* mA, uint8_t tope, float tempC, bool hayTemp) {
    float s = dt / 1000.0f;
    // sin temperatura no se sabe cómo va el calor: se trabaja a la mitad
    float factor = hayTemp ? 1.0f : 0.5f;
    if (hayTemp) {
      avisoTemp = tempC >= T_AVISO;
      if (tempC >= T_CORTE) { corteTemp = true; for (int i = 0; i < N; i++) if (pedidas >> i & 1) disparar(i, t); }
      else if (tempC < T_NORMAL) corteTemp = false;
    } else avisoTemp = false;
    suma = 0; int mayor = -1;
    for (int i = 0; i < N; i++) {
      bool viva = (pedidas >> i & 1) && !(disparos >> i & 1);
      float lim = limite[i] * factor, r = lim > 0 ? mA[i] / lim : 0, r2 = r * r;
      calor[i] += (r2 - calor[i]) * (s >= TAU_S ? 1.0f : s / TAU_S);
      if (viva && calor[i] > MARGEN2) disparar(i, t);
      fondo[i] = (viva && (tope >> i & 1)) ? fondo[i] + dt : 0;
      if (fondo[i] >= FONDO_MS) disparar(i, t);
      suma += mA[i];
      if (viva && (mayor < 0 || mA[i] > mA[mayor])) mayor = i;
    }
    float rt = suma / (TOTAL_MA * factor);
    calorTotal += (rt * rt - calorTotal) * (s >= TAU_TOTAL_S ? 1.0f : s / TAU_TOTAL_S);
    totalAlto = rt > 1.0f;
    if (calorTotal > MARGEN2 && mayor >= 0) { disparar(mayor, t); calorTotal = 1.0f; }
    // rearme: el cabeza la mandó a 0 y pasó la espera
    for (int i = 0; i < N; i++)
      if ((disparos >> i & 1) && !(pedidas >> i & 1) && t - desde[i] >= REARME_MS && !corteTemp && calor[i] < 0.8f) disparos &= (uint8_t)~(1u << i);
    previas = pedidas;
    return corteTemp ? 0 : (uint8_t)(pedidas & ~disparos);
  }
};

}  // namespace fuerza
