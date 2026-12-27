// AP Sense 8 (módulo tipo 11) y sus tarjetas: Agua, Peso, Temperatura, Pulso y Corriente. Portable: sin Arduino; el bus I2C entra por la clase Bus.
//
// Cada puerto tiene su rama del TCA9548A (0x71) y cada tarjeta una memoria M24C02 (0x50) con su FICHA: modelo, serie, cero, ganancia, alcance y unidad.
// La cadena AP LINK lleva por puerto un valor de 0 a 10 000 = 0 a 100 % del alcance de la ficha: para el PLC se lee como 0 a 10 (LD A13 > 4.5) y el
// Cerebro lo muestra en su unidad con PT k nombre|unidad|mínimo|máximo|bajo|alto|canal. Tarjeta con falla: valor 0 y la falla 8 + puerto (S5 = 1).
// La base recuerda qué puertos han tenido tarjeta: si falta una (aunque el equipo encienda sin ella) hay falla. Un 0 sin falla es una medida de 0.
// Una tarjeta sin ficha válida NO se usa: así un cable o una placa ajena no se toma por una medida. No es una cerradura (la memoria se puede copiar)
// ni una función de seguridad.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <strings.h>

namespace sense {

constexpr int N = 8;
constexpr uint8_t SELECTOR = 0x71, MEMORIA = 0x50, ADS = 0x48, NAU = 0x2A;
enum Modelo : uint8_t { NADA = 0, AGUA = 1, PESO = 2, TEMP = 3, PULSO = 4, CORRIENTE = 5, N_MODELOS = 6 };
inline const char* nombre(uint8_t m) { static const char* const T[] = {"-", "Agua", "Peso", "Temperatura", "Pulso", "Corriente"}; return m < N_MODELOS ? T[m] : "?"; }

struct Bus {
  virtual bool escribir(uint8_t dir, const uint8_t* p, size_t n) = 0;
  virtual bool leer(uint8_t dir, uint8_t reg, uint8_t* p, size_t n) = 0;     // escribe el registro y lee n bytes
  virtual void espera(uint32_t ms) = 0;
  virtual ~Bus() {}
};

// ---------------- la ficha: 32 bytes en la memoria de la tarjeta ----------------
struct Ficha {
  uint8_t modelo = NADA, rev = 1;
  uint16_t serie = 0;
  float cero = 0, ganancia = 1, minimo = 0, maximo = 100;     // valor = (medida - cero) x ganancia; 0 % = minimo, 100 % = maximo
  char unidad[7] = "";                                        // hasta 6 bytes (° ocupa 2)
};
inline uint16_t crc16(const uint8_t* p, size_t n) { uint16_t c = 0xFFFF; while (n--) { c ^= *p++; for (int i = 0; i < 8; i++) c = c & 1 ? (c >> 1) ^ 0xA001 : c >> 1; } return c; }
inline void aBytes(const Ficha& f, uint8_t* b) {
  memset(b, 0, 32); memcpy(b, "APS", 3); b[3] = 1; b[4] = f.modelo; b[5] = f.rev; b[6] = f.serie & 0xFF; b[7] = f.serie >> 8;
  float v[4] = {f.cero, f.ganancia, f.minimo, f.maximo}; memcpy(b + 8, v, 16); memcpy(b + 24, f.unidad, strnlen(f.unidad, 6));
  uint16_t c = crc16(b, 30); b[30] = c & 0xFF; b[31] = c >> 8;
}
inline bool deBytes(const uint8_t* b, Ficha* f) {
  if (memcmp(b, "APS", 3) || b[3] != 1 || b[4] < 1 || b[4] >= N_MODELOS || crc16(b, 30) != (b[30] | b[31] << 8)) return false;
  Ficha x; x.modelo = b[4]; x.rev = b[5]; x.serie = b[6] | b[7] << 8; float v[4]; memcpy(v, b + 8, 16);
  for (float q : v) if (!isfinite(q)) return false;
  x.cero = v[0]; x.ganancia = v[1]; x.minimo = v[2]; x.maximo = v[3]; memcpy(x.unidad, b + 24, 6); x.unidad[6] = 0;
  if (x.ganancia == 0 || x.maximo <= x.minimo) return false;
  *f = x; return true;
}
inline Ficha deFabrica(uint8_t modelo, uint16_t serie) {      // valores de partida: hay que calibrar Peso y poner el alcance real
  Ficha f; f.modelo = modelo; f.serie = serie;
  switch (modelo) {
    case AGUA: f.maximo = 100; strcpy(f.unidad, "%"); break;                                     // 4 electrodos: pasos de 25 %
    case PESO: f.ganancia = 100.0f / 1300000.0f; f.maximo = 100; strcpy(f.unidad, "kg"); break;  // orden de magnitud con una celda de 2 mV/V; SIN calibrar
    case TEMP: f.minimo = -50; f.maximo = 200; strcpy(f.unidad, "\xC2\xB0""C"); break;
    case PULSO: f.ganancia = 60.0f / 450.0f; f.maximo = 30; strcpy(f.unidad, "L/min"); break;    // 450 pulsos por litro (dato de catálogo de medidores de 1/2": confirmar el propio)
    case CORRIENTE: f.ganancia = 30.0f; f.maximo = 30; strcpy(f.unidad, "A"); break;             // pinza de 30 A = 1 V
  }
  return f;
}
inline uint16_t aCadena(float v, const Ficha& f) { float p = (v - f.minimo) / (f.maximo - f.minimo) * 10000.0f; return !(p > 0) ? 0 : p > 10000 ? 10000 : (uint16_t)lroundf(p); }

// ---------------- cuentas de cada tarjeta ----------------
// Agua: amplitud por electrodo a ±6.144 V (0.1875 mV por cuenta). Seco ~4.5 V, mojado baja. Con histéresis. true = coherente (no hay mojado encima de seco).
constexpr int16_t MOJA = 13300, SECA = 16000;                 // 2.5 V y 3.0 V: punto de partida, se confirma con el agua real
inline bool agua(const int16_t* raw, uint8_t* mojados, float* pct) {
  for (int i = 0; i < 4; i++) { if (raw[i] < MOJA) *mojados |= 1 << i; else if (raw[i] > SECA) *mojados &= ~(1 << i); }
  int n = 0; while (n < 4 && *mojados >> n & 1) n++;
  *pct = n * 25.0f; return (*mojados >> n) == 0;
}
// PT100 en el puente 3.3 k / 3.3 k + 100 ohm, medido contra su propia alimentación (24 bits con signo, fondo ±0.5 x referencia)
inline float ohmios(int32_t raw) { float u = raw / 16777216.0f + 100.0f / 3400.0f; return u >= 0.99f ? 1e6f : 3300.0f * u / (1.0f - u); }
inline float pt100(float r) {                                  // IEC 60751: Callendar-Van Dusen
  const float A = 3.9083e-3f, B = -5.775e-7f, C = -4.183e-12f; float t = (-A + sqrtf(A * A - 4 * B * (1 - r / 100.0f))) / (2 * B);
  if (t >= 0) return t;
  for (int i = 0; i < 6; i++) { float f = 100 * (1 + A * t + B * t * t + C * (t - 100) * t * t * t) - r, d = 100 * (A + 2 * B * t + C * (4 * t * t * t - 300 * t * t)); t -= f / d; }
  return t;
}

// ---------------- el módulo ----------------
struct Puerto {
  Ficha f; bool hay = false, falla = false, lista = false, alta = false;     // hay: ficha válida; lista: ya midió; alta: hubo tarjeta desde que encendió
  uint8_t errores = 0, mojados = 0; uint32_t sig = 0, tCuenta = 0, cuenta = 0, cuentaPrev = 0; float medida = 0, valor = 0; uint32_t tUltima = 0;
};

class Modulo {
 public:
  Puerto p[N];
  explicit Modulo(Bus& b) : b_(b) {}
  void contar(uint8_t puerto, uint32_t total) { if (puerto < N) p[puerto].cuenta = total; }     // total acumulado de pulsos (interrupción del ESP32: puertos 1 a 3)
  void recordar(uint8_t mascara) { for (int i = 0; i < N; i++) p[i].alta = mascara >> i & 1; }          // al encender: los puertos que ya tenían tarjeta
  uint8_t recordados() const { uint8_t m = 0; for (int i = 0; i < N; i++) if (p[i].alta) m |= 1 << i; return m; }
  uint8_t hay() const { uint8_t m = 0; for (int i = 0; i < N; i++) if (p[i].hay) m |= 1 << i; return m; }
  uint8_t fallas() const { uint8_t m = 0; for (int i = 0; i < N; i++) if (p[i].alta && (!p[i].hay || !p[i].lista || p[i].falla)) m |= 1 << i; return m; }
  void valores(uint16_t* a) const { for (int i = 0; i < N; i++) a[i] = p[i].hay && p[i].lista && !p[i].falla ? aCadena(p[i].valor, p[i].f) : 0; }

  // Llamar en cada vuelta: hace como mucho una operación corta (~1 ms de bus) y regresa.
  void paso(uint32_t t) {
    Puerto& q = p[k_];
    if (!abierto_) {
      if ((int32_t)(t - q.sig) < 0) { k_ = (k_ + 1) % N; return; }
      if (!rama(k_)) { rama(-1); falla(q, t); siguiente(); return; }
      abierto_ = true; fase_ = 0;
      if (!q.hay) { bool ok = identificar(q); q.sig = t + (ok ? 0 : 2000); if (ok) q.tCuenta = t, q.cuentaPrev = q.cuenta; cerrar(); }     // sin tarjeta: se busca cada 2 s
      return;
    }
    int r = 1;                                                 // 0 = sigue, 1 = listo, -1 = no contesta
    switch (q.f.modelo) { case AGUA: r = pasoAgua(q, t); break; case PESO: case TEMP: r = pasoNau(q, t); break; case PULSO: r = pasoPulso(q, t); break; case CORRIENTE: r = pasoCorriente(q, t); break; default: r = -1; }
    if (r == 0) return;
    if (r < 0) falla(q, t); else { q.errores = 0; q.lista = true; q.tUltima = t; q.valor = (q.medida - q.f.cero) * q.f.ganancia; q.sig = t + (q.f.modelo == PULSO ? 50 : q.f.modelo == CORRIENTE ? 200 : 100); }
    cerrar();
  }

  // SEN p NUEVA modelo serie | CERO | PATRON valor | ALCANCE min max [unidad] | PULSOS por_litro | QUITAR    (por USB, en el propio módulo)
  bool orden(const char* s) {
    char* f; long n = strtol(s, &f, 10); if (f == s || n < 1 || n > N) return false;
    Puerto& q = p[n - 1]; while (*f == ' ') f++;
    Ficha x = q.f; float v = 0;
    if (!strncasecmp(f, "NUEVA ", 6)) { long m = strtol(f + 6, &f, 10), se = strtol(f, &f, 10); if (m < 1 || m >= N_MODELOS || se < 1 || se > 65535) return false; x = deFabrica((uint8_t)m, (uint16_t)se); }
    else if (!strcasecmp(f, "QUITAR")) { if (q.hay) return false; q.alta = false; return true; }          // se sacó a propósito: deja de ser falla
    else if (!q.hay) return false;
    else if (!strcasecmp(f, "CERO")) { if (!q.lista || q.falla || x.modelo != PESO) return false; x.cero = q.medida; }
    else if (!strncasecmp(f, "PATRON ", 7)) {                  // con un peso (o una corriente) conocidos puestos
      v = strtof(f + 7, nullptr); float d = q.medida - x.cero; if (!q.lista || q.falla || !(v > 0) || (x.modelo != PESO && x.modelo != CORRIENTE) || fabsf(d) < 1e-3f || (x.modelo == PESO && fabsf(d) < 5000)) return false;
      x.ganancia = v / d;
    } else if (!strncasecmp(f, "ALCANCE ", 8)) { f += 8; x.minimo = strtof(f, &f); x.maximo = strtof(f, &f); while (*f == ' ') f++; if (*f) { if (strlen(f) > 6) return false; memset(x.unidad, 0, 7); strcpy(x.unidad, f); } }
    else if (!strncasecmp(f, "PULSOS ", 7)) { v = strtof(f + 7, nullptr); if (x.modelo != PULSO || !(v > 0)) return false; x.ganancia = 60.0f / v; }
    else return false;
    uint8_t w[32]; aBytes(x, w); Ficha y; if (!deBytes(w, &y)) return false;
    if (abierto_) cerrar();
    bool ok = rama(n - 1) && guardar(w); rama(-1);
    if (ok) { bool otra = x.modelo != q.f.modelo || !q.hay; q.f = y; if (otra) { q.hay = false; q.lista = false; q.sig = 0; } }
    return ok;
  }
  size_t texto(char* o, size_t n) const {                      // lo que imprime SEN ?
    size_t i = 0; if (n) o[0] = 0;
    for (int k = 0; k < N && i + 90 < n; k++) { const Puerto& q = p[k];
      if (!q.hay) i += snprintf(o + i, n - i, "%d: %s\n", k + 1, q.alta ? "SE QUITÓ LA TARJETA" : "sin tarjeta");
      else i += snprintf(o + i, n - i, "%d: %s n.º %u · %s%.2f %s (%.6g a %.6g)\n", k + 1, nombre(q.f.modelo), q.f.serie, q.falla ? "FALLA " : "", (double)q.valor, q.f.unidad, (double)q.f.minimo, (double)q.f.maximo); }
    return i;
  }

 private:
  Bus& b_; int k_ = 0; bool abierto_ = false; uint8_t fase_ = 0; uint32_t t0_ = 0; int16_t raw_[4]; double s1_ = 0, s2_ = 0; int ns_ = 0;
  bool rama(int k) { uint8_t v = k < 0 ? 0 : 1 << k; return b_.escribir(SELECTOR, &v, 1); }
  void siguiente() { abierto_ = false; k_ = (k_ + 1) % N; }
  void cerrar() { rama(-1); siguiente(); }
  bool reg(uint8_t dir, uint8_t r, uint8_t v) { uint8_t w[2] = {r, v}; return b_.escribir(dir, w, 2); }
  void falla(Puerto& q, uint32_t t) { q.falla = true; q.sig = t + 500; if (++q.errores >= 3) { q.hay = false; q.lista = false; q.errores = 0; } }
  bool guardar(const uint8_t* w) {
    for (int a = 0; a < 32; a += 16) { uint8_t m[17]; m[0] = a; memcpy(m + 1, w + a, 16); if (!b_.escribir(MEMORIA, m, 17)) return false; b_.espera(6); }
    uint8_t r[32]; return b_.leer(MEMORIA, 0, r, 32) && !memcmp(r, w, 32);
  }
  bool identificar(Puerto& q) {
    uint8_t r[32]; Ficha f; if (!b_.leer(MEMORIA, 0, r, 32) || !deBytes(r, &f)) return false;
    if (f.modelo == PESO || f.modelo == TEMP) {                // hoja de datos del NAU7802, 9.1: reinicio, encendido, regulador interno a 3.3 V
      if (!reg(NAU, 0, 0x01) || !reg(NAU, 0, 0x02)) return false;
      b_.espera(1); uint8_t e = 0; if (!b_.leer(NAU, 0, &e, 1) || !(e & 8)) return false;
      bool peso = f.modelo == PESO;
      if (!reg(NAU, 1, 4 << 3 | (peso ? 7 : 0)) || !reg(NAU, 0x15, 0x30) || !reg(NAU, 0x1B, peso ? 0x00 : 0x10) || !reg(NAU, 0x1C, peso ? 0x80 : 0x00) || !reg(NAU, 0, 0x8E) || !reg(NAU, 0, 0x9E)) return false;
    }
    q.f = f; q.hay = true; q.alta = true; q.falla = false; q.lista = false; q.errores = 0; q.mojados = 0; return true;
  }
  bool pedir(uint16_t cfg) { uint8_t w[3] = {1, (uint8_t)(cfg >> 8), (uint8_t)cfg}; return b_.escribir(ADS, w, 3); }
  bool ads(int16_t* v) { uint8_t r[2]; if (!b_.leer(ADS, 0, r, 2)) return false; *v = (int16_t)(r[0] << 8 | r[1]); return true; }
  int pasoAgua(Puerto& q, uint32_t t) {                        // un disparo por canal a 128 muestras por segundo
    if (fase_ & 1) { if (t - t0_ < 10) return 0; if (!ads(&raw_[fase_ >> 1])) return -1; fase_++; if (fase_ < 8) return 0; float v; q.falla = !agua(raw_, &q.mojados, &v); q.medida = v; return 1; }
    if (!pedir(0x8000 | (4 + (fase_ >> 1)) << 12 | 0x0100 | 0x0083)) return -1;
    fase_++; t0_ = t; return 0;
  }
  int pasoNau(Puerto& q, uint32_t t) {
    uint8_t e, r[3]; if (!b_.leer(NAU, 0, &e, 1)) return -1;
    if (!(e & 0x80)) return -1;                                // perdió su configuración: la tarjeta se quedó sin energía
    if (!(e & 0x20)) { if (q.lista ? t - q.tUltima > 1500 : t - q.sig > 1500) return -1; siguiente(); rama(-1); return 0; }
    if (!b_.leer(NAU, 0x12, r, 3)) return -1;
    int32_t v = (int32_t)((uint32_t)r[0] << 24 | (uint32_t)r[1] << 16 | (uint32_t)r[2] << 8) >> 8;
    if (q.f.modelo == PESO) { q.falla = v > 8300000 || v < -8300000; q.medida = v; }                                  // en el tope: celda abierta o sobrecargada
    else { float o = ohmios(v); q.falla = o < 18.0f || o > 380.0f; q.medida = q.falla ? 0 : pt100(o); }               // sonda en corto o abierta
    return 1;
  }
  int pasoPulso(Puerto& q, uint32_t t) {                       // frecuencia en ventanas de 1 s; la memoria confirma que la tarjeta sigue ahí
    uint8_t e; if (!b_.leer(MEMORIA, 0, &e, 1) || e != 'A') return -1;
    q.falla = false; uint32_t d = t - q.tCuenta; if (d < 1000) return 1;
    q.medida = (q.cuenta - q.cuentaPrev) * 1000.0f / d; q.cuentaPrev = q.cuenta; q.tCuenta = t; return 1;
  }
  int pasoCorriente(Puerto& q, uint32_t t) {                   // valor eficaz en 100 ms (5 ciclos de 50 Hz o 6 de 60 Hz), ±2.048 V, 860 muestras por segundo
    if (!fase_) { if (!pedir(0x0000 | 2 << 9 | 7 << 5 | 3)) return -1; fase_ = 1; t0_ = t; s1_ = s2_ = 0; ns_ = 0; return 0; }
    if (t - t0_ < 3) return 0;
    int16_t v; if (!ads(&v)) return -1;
    double x = v * 0.0000625; s1_ += x; s2_ += x * x; ns_++;
    if (t - t0_ < 103) return 0;
    double m = s1_ / ns_, w = s2_ / ns_ - m * m; q.falla = ns_ < 20; q.medida = (float)sqrt(w > 0 ? w : 0); if (q.medida < 0.004f) q.medida = 0;     // menos de 4 mV: ruido
    return 1;
  }
};

}  // namespace sense
