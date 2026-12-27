// Tarjetas AP Sense simuladas en el bus I2C (selector, memoria, NAU7802 y ADS1115). Las usan prueba_sense.cpp y el laboratorio.
#pragma once
#include "../APRack/sense.h"
namespace simsense {
using namespace sense;
struct Tarjeta {
  uint8_t mem[256]; bool puesta = false, conv = false; uint8_t nau[32] = {}; uint16_t cfg = 0; int32_t cruda = 0; bool nuevo = true;
  float volt[4] = {4.5f, 4.5f, 4.5f, 4.5f}, ca = 0; uint32_t tNau = 0; int ndir = 0;
  Tarjeta() { memset(mem, 0xFF, sizeof mem); }
  void ficha(const Ficha& f) { aBytes(f, mem); puesta = true; }
};
struct Falso : Bus {
  Tarjeta c[N]; uint8_t sel = 0; uint32_t ms = 0; int choques = 0, ops = 0; bool selector = true;
  int cual() { int n = -1; for (int i = 0; i < N; i++) if (sel >> i & 1) { if (n >= 0) choques++; n = i; } return n >= 0 && c[n].puesta ? n : -1; }
  void espera(uint32_t m) override { ms += m; }
  bool escribir(uint8_t d, const uint8_t* p, size_t n) override {
    ops++; if (d == SELECTOR) { if (!selector) return false; sel = p[0]; return true; }
    int k = cual(); if (k < 0) return false; Tarjeta& x = c[k]; uint8_t mo = x.mem[4];
    if (d == MEMORIA) { if ((p[0] & 15) + n - 1 > 16) return false; memcpy(x.mem + p[0], p + 1, n - 1); return true; }        // no cruza la página de 16
    if (d == NAU && (mo == PESO || mo == TEMP)) { if (p[0] == 0 && (p[1] & 1)) memset(x.nau, 0, sizeof x.nau); else x.nau[p[0]] = p[1]; if (p[0] == 0 && (p[1] & 2)) x.nau[0] |= 8; return true; }
    if (d == ADS && (mo == AGUA || mo == CORRIENTE)) { if (p[0] == 1) x.cfg = p[1] << 8 | p[2]; return true; }
    return false;
  }
  bool leer(uint8_t d, uint8_t r, uint8_t* p, size_t n) override {
    ops++; int k = cual(); if (k < 0) return false; Tarjeta& x = c[k]; uint8_t mo = x.mem[4];
    if (d == MEMORIA) { memcpy(p, x.mem + r, n); return true; }
    if (d == NAU && (mo == PESO || mo == TEMP)) {
      if (r == 0) { bool listo = (x.nau[0] & 0x10) && ms - x.tNau >= 100; p[0] = x.nau[0] | (listo ? 0x20 : 0); return true; }
      if (r == 0x12) { p[0] = x.cruda >> 16; p[1] = x.cruda >> 8; p[2] = x.cruda; x.tNau = ms; return true; }
      return false; }
    if (d == ADS && r == 0 && (mo == AGUA || mo == CORRIENTE)) {
      int mux = x.cfg >> 12 & 7, g = x.cfg >> 9 & 7; float fs = g == 0 ? 6.144f : g == 1 ? 4.096f : 2.048f;
      float v = mux >= 4 ? x.volt[mux - 4] : x.ca * sqrtf(2) * sinf(2 * M_PI * 60 * ms / 1000.0f);
      float q = v / fs * 32768; int16_t w = q > 32767 ? 32767 : q < -32768 ? -32768 : (int16_t)q; p[0] = w >> 8; p[1] = w; return true; }
    return false;
  }
};
static int32_t crudoOhm(float r) { return (int32_t)lroundf((r / (3300 + r) - 100.0f / 3400.0f) * 16777216.0f); }
}  // namespace simsense
using namespace simsense;
