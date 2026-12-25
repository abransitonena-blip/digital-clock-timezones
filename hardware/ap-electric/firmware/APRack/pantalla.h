// PLC Cerebro: pantalla de 320 x 240 (ILI9341). Portable: dibuja en una franja de memoria; el programa manda cada franja por SPI y la prueba en PC la guarda como imagen.
//
// Criterio (ISA-101 / HMI de alto desempeño): fondo gris y todo lo normal en grises; el color aparece solo cuando algo está fuera de lo normal, y nunca solo:
// cada alarma lleva forma + número de prioridad + texto + qué hacer. Los valores se muestran dentro de su intervalo normal, no como número suelto.
// La pantalla solo muestra, reconoce alarmas y elige qué ver. No enciende salidas ni cambia el modo del PLC (eso va por el botón RUN/STOP, la consola o Modbus).
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "letra.h"
#include "fuerza.h"
#include "plc_rack.h"
#include "proceso.h"

namespace pantalla {

constexpr int W = 320, H = 240, FRANJA = 24, ENCABEZADO = 26, PESTANAS = 206;
constexpr uint16_t rgb(uint32_t c) { return (uint16_t)(((c >> 19) & 31) << 11 | ((c >> 10) & 63) << 5 | ((c >> 3) & 31)); }
constexpr uint16_t FONDO = rgb(0xD5D8DA), PANEL = rgb(0xE8EAEB), LINEA = rgb(0xB2B8BC), GRIS = rgb(0x565F66), TINTA = rgb(0x1B2126), BANDA = rgb(0xBCCFD8), DATO = rgb(0x2C4756),
                   ROJO = rgb(0xBE1319), AMBAR = rgb(0xF0B000), AZUL = rgb(0x2C6CA8), BLANCO = 0xFFFF;

struct Lienzo {
  uint16_t* px; int y0, h;                              // franja [y0, y0 + h)
  void rect(int x, int y, int w, int al, uint16_t c) {
    int xa = x < 0 ? 0 : x, xb = x + w > W ? W : x + w, ya = y < y0 ? y0 : y, yb = y + al > y0 + h ? y0 + h : y + al;
    for (int j = ya; j < yb; j++) for (int i = xa; i < xb; i++) px[(j - y0) * W + i] = c;
  }
  void marco(int x, int y, int w, int al, uint16_t c) { rect(x, y, w, 1, c); rect(x, y + al - 1, w, 1, c); rect(x, y, 1, al, c); rect(x + w - 1, y, 1, al, c); }
  void mezcla(int x, int y, uint16_t c, int a) {        // a = 0..15
    if (x < 0 || x >= W || y < y0 || y >= y0 + h || a <= 0) return;
    uint16_t& d = px[(y - y0) * W + x];
    int r = d >> 11, g = d >> 5 & 63, b = d & 31;
    r += ((c >> 11) - r) * a / 15; g += ((c >> 5 & 63) - g) * a / 15; b += ((c & 31) - b) * a / 15;
    d = (uint16_t)(r << 11 | g << 5 | b);
  }
  // línea de 2 puntos con orilla suave
  void trazo(float x1, float y1, float x2, float y2, uint16_t c) {
    float ya = fminf(y1, y2) - 2, yb = fmaxf(y1, y2) + 2; if (yb < y0 || ya >= y0 + h) return;
    float dx = x2 - x1, dy = y2 - y1, l2 = dx * dx + dy * dy;
    for (int j = (int)fmaxf(ya, y0); j <= yb && j < y0 + h; j++) for (int i = (int)fminf(x1, x2) - 2; i <= fmaxf(x1, x2) + 2; i++) {
      float t = l2 > 0 ? ((i - x1) * dx + (j - y1) * dy) / l2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
      float d = hypotf(i - x1 - t * dx, j - y1 - t * dy); mezcla(i, j, c, (int)(15 * fminf(1, fmaxf(0, 1.5f - d))));
    }
  }
  static const Glifo* glifo(const Letra& f, uint32_t c) { int a = 0, b = f.n - 1; while (a <= b) { int m = (a + b) / 2; if (f.g[m].c == c) return &f.g[m]; if (f.g[m].c < c) a = m + 1; else b = m - 1; } return nullptr; }
  static uint32_t sig(const char*& s) {                 // UTF-8 de 1 a 3 bytes
    uint8_t a = (uint8_t)*s++; if (a < 0x80) return a;
    if ((a & 0xE0) == 0xC0 && *s) return (a & 31) << 6 | ((uint8_t)*s++ & 63);
    if ((a & 0xF0) == 0xE0 && s[0] && s[1]) { uint32_t c = (a & 15) << 12 | ((uint8_t)s[0] & 63) << 6 | ((uint8_t)s[1] & 63); s += 2; return c; }
    return '?';
  }
  static int ancho(const Letra& f, const char* s) { int w = 0; while (*s) if (const Glifo* g = glifo(f, sig(s))) w += g->av; return w; }
  // al: 0 izquierda, 1 centro, 2 derecha; tope = ancho máximo (lo que no cabe termina en punto)
  int texto(const Letra& f, int x, int y, const char* s, uint16_t c, int al = 0, int tope = 0) {
    char b[64]; if (tope && ancho(f, s) > tope) {
      size_t n = 0; const char* p = s; int w = f.g ? glifo(f, '.')->av : 0; while (*p) { const char* q = p; const Glifo* g = glifo(f, sig(q)); if ((g && w + g->av > tope) || n + (q - p) + 2 > sizeof b) break; if (g) w += g->av; while (p < q) b[n++] = *p++; }
      b[n++] = '.'; b[n] = 0; s = b;
    }
    int w = ancho(f, s); x -= al == 1 ? w / 2 : al == 2 ? w : 0;
    if (y + f.alto <= y0 || y >= y0 + h) return w;
    while (*s) { const Glifo* g = glifo(f, sig(s)); if (!g) continue;
      for (int j = 0; j < g->h; j++) { int yy = y + g->y + j; if (yy < y0 || yy >= y0 + h) continue; for (int i = 0; i < g->w; i++) { int k = j * g->w + i; uint8_t v = f.b[g->i + k / 2]; mezcla(x + g->x + i, yy, c, k & 1 ? v & 15 : v >> 4); } }
      x += g->av; }
    return w;
  }
  // símbolo de alarma de 15 x 15: 1 = cuadro rojo, 2 = triángulo ámbar, 3 = rombo azul; siempre con su número
  void simbolo(int x, int y, int prio) {
    if (prio == 1) rect(x, y, 15, 15, ROJO);
    else for (int j = 0; j < 15; j++) { int m = prio == 2 ? j / 2 : (j < 8 ? j : 14 - j); rect(x + 7 - m, y + j, 2 * m + 1, 1, prio == 2 ? AMBAR : AZUL); }
    char n[2] = {(char)('0' + prio), 0}; texto(CHICA, x + 8, y + (prio == 2 ? 3 : 1), n, prio == 2 ? TINTA : BLANCO, 1);
  }
};

inline void numero(char* o, size_t n, float v) { if (isnan(v)) snprintf(o, n, "---"); else snprintf(o, n, fabsf(v) >= 1000 ? "%.0f" : fabsf(v) >= 100 ? "%.0f" : "%.1f", (double)v); }

inline void escala(char* o, size_t n, float v) { snprintf(o, n, "%.4g", (double)v); }

struct Datos {
  const aplink::Enlace* e; const aprack::PlcRack* plc; const proceso::Proceso* pr;
  char hora[6]; const char* red; const char* ip; const char* id;
};
enum Pagina : uint8_t { GENERAL, TENDENCIA, FUERZA, ALARMAS, RED };

struct Vista {
  Pagina pag = GENERAL; int serie = 0; bool larga = false; int fuerzaN = 0;

  int cuantasFuerza(const Datos& d) const { int n = 0; for (uint8_t p = 1; p <= aplink::MAX_MODULOS; p++) if (const aplink::InfoMod* m = d.e->modulo(p)) n += m->caps.tipo == proceso::T_FUERZA; return n; }
  // toque en la pantalla. Devuelve true si hay que reconocer las alarmas.
  bool tocar(int x, int y, const Datos& d) {
    if (y >= PESTANAS) { pag = (Pagina)(x / 64 > 4 ? 4 : x / 64); return false; }
    if (y < ENCABEZADO) { if (x > 200) pag = ALARMAS; return false; }
    if (pag == GENERAL && y < 158) { serie = x / 80 > 3 ? 3 : x / 80; pag = TENDENCIA; }
    else if (pag == TENDENCIA) { if (y < 56) { if (x >= 270) larga = !larga; else serie = x / 54 > 4 ? 4 : x / 54; } }
    else if (pag == FUERZA && y < 50 && x > 240) { int n = cuantasFuerza(d); if (n) fuerzaN = (fuerzaN + 1) % n; }
    else if (pag == ALARMAS && y > 176 && x > 190) return true;
    return false;
  }

  void dibujar(Lienzo& l, const Datos& d) const {
    l.rect(0, l.y0, W, l.h, FONDO);
    encabezado(l, d);
    switch (pag) { case GENERAL: general(l, d); break; case TENDENCIA: tendencia(l, d); break; case FUERZA: fuerza(l, d); break; case ALARMAS: alarmas(l, d); break; default: red(l, d); }
    static const char* const T[5] = {"General", "Tendencia", "Fuerza", "Alarmas", "Red"};
    for (int i = 0; i < 5; i++) { bool s = pag == i; l.rect(i * 64, PESTANAS, 63, 34, s ? DATO : PANEL); l.texto(CHICA, i * 64 + 32, PESTANAS + 10, T[i], s ? BLANCO : TINTA, 1); }
  }

  void encabezado(Lienzo& l, const Datos& d) const {
    if (l.y0 >= ENCABEZADO) return;
    static const char* const T[5] = {"Proceso", "Tendencia", "PLC Fuerza", "Alarmas", "Red y módulos"};
    l.rect(0, 0, W, ENCABEZADO - 1, PANEL); l.rect(0, ENCABEZADO - 1, W, 1, LINEA);
    l.texto(MEDIA, 6, 5, T[pag], TINTA);
    l.texto(CHICA, 156, 7, d.plc && d.plc->run ? "RUN" : "STOP", TINTA, 1);
    int n = d.pr->nAl, pr = 9; for (int i = 0; i < n; i++) if (d.pr->al[i].activa || !d.pr->al[i].vista) { if (d.pr->al[i].prio < pr) pr = d.pr->al[i].prio; }
    if (pr < 9) { char b[24]; snprintf(b, sizeof b, "%d", n); l.simbolo(222, 5, pr); l.texto(MEDIA, 242, 5, b, TINTA); } else l.texto(CHICA, 196, 7, "Sin alarmas", GRIS);
    l.texto(MEDIA, 314, 5, d.hora, TINTA, 2);
  }

  // indicador vertical: banda clara = intervalo normal; aguja = valor actual
  static void indicador(Lienzo& l, int x, int y, int w, int al, const proceso::Punto& p) {
    float a = fminf(p.en0, p.en100), b = fmaxf(p.en0, p.en100); auto yy = [&](float v) { v = v < a ? a : v > b ? b : v; return y + al - 1 - (int)((v - a) / (b - a) * (al - 1)); };
    l.rect(x, y, w, al, PANEL); l.rect(x, yy(p.alto), w, yy(p.bajo) - yy(p.alto) + 1, BANDA); l.marco(x, y, w, al, LINEA);
    if (p.valido) { int v = yy(p.valor); bool mal = p.valor > p.alto || p.valor < p.bajo; for (int j = -5; j <= 5; j++) l.rect(x + w + 1 + (j < 0 ? -j : j), v + j, 9 - (j < 0 ? -j : j), 1, mal ? ROJO : DATO); l.rect(x + 1, v - 1, w - 2, 2, mal ? ROJO : DATO); }
  }

  void general(Lienzo& l, const Datos& d) const {
    char b[32];
    for (int k = 0; k < proceso::N_PUNTOS; k++) {
      const proceso::Punto& p = d.pr->pt[k]; int x = k * 80; if (k) l.rect(x, 32, 1, 122, LINEA);
      if (!p.usado) { snprintf(b, sizeof b, "Punto %d", k + 1); l.texto(CHICA, x + 40, 34, b, GRIS, 1); l.texto(CHICA, x + 40, 90, "sin usar", GRIS, 1); continue; }
      bool mal = p.roto || (p.valido && (p.valor > p.alto || p.valor < p.bajo));
      l.texto(CHICA, x + 6, 31, p.nombre, TINTA, 0, 70);
      numero(b, sizeof b, p.valor); l.texto(GRANDE, x + 6, 44, b, TINTA); l.texto(CHICA, x + 6, 70, p.roto ? "abierto" : p.unidad, GRIS, 0, 50);
      if (mal) l.simbolo(x + 60, 68, 2);
      indicador(l, x + 26, 90, 14, 62, p);
      escala(b, sizeof b, fmaxf(p.en0, p.en100)); l.texto(CHICA, x + 23, 87, b, GRIS, 2); escala(b, sizeof b, fminf(p.en0, p.en100)); l.texto(CHICA, x + 23, 141, b, GRIS, 2);
    }
    l.rect(0, 158, W, 1, LINEA);
    const aplink::Enlace& e = *d.e; uint16_t sal = e.salAplicadas(), ent = e.entLocal();
    auto fila = [&](int y, const char* t, uint16_t m, int n) { l.texto(CHICA, 6, y, t, TINTA); for (int i = 0; i < n; i++) { int x = 58 + i * 14; bool on = m >> i & 1; l.rect(x, y + 1, 11, 11, on ? DATO : PANEL); l.marco(x, y + 1, 11, 11, GRIS); } };
    fila(163, "Salidas", sal, 8); fila(183, "Entradas", ent, 12);
    snprintf(b, sizeof b, "%.1f V", e.vinLocal() / 1000.0); l.texto(CHICA, 314, 163, b, TINTA, 2); l.texto(CHICA, 268, 163, "Fuente", GRIS, 2);
    if (!isnan(d.pr->totalFuerza)) { snprintf(b, sizeof b, "%.1f A", (double)d.pr->totalFuerza); l.texto(CHICA, 314, 183, b, TINTA, 2); } else l.texto(CHICA, 314, 183, "---", GRIS, 2);
    l.texto(CHICA, 268, 183, "Fuerza", GRIS, 2);
  }

  void tendencia(Lienzo& l, const Datos& d) const {
    const proceso::Proceso& p = *d.pr; char b[40];
    for (int s = 0; s < proceso::N_SERIES; s++) { snprintf(b, sizeof b, "%s", s == 4 ? "Fuerza" : p.pt[s].usado ? p.pt[s].nombre : "---"); l.rect(s * 54 + 1, 30, 52, 22, s == serie ? DATO : PANEL); l.texto(CHICA, s * 54 + 27, 34, b, s == serie ? BLANCO : TINTA, 1, 48); }
    l.rect(272, 30, 47, 22, PANEL); l.marco(272, 30, 47, 22, GRIS); l.texto(CHICA, 295, 34, larga ? "1 h" : "8 min", TINTA, 1);
    const int X = 42, Y = 78, AN = 240, AL = 104; int n = p.muestras(larga);
    bool amp = serie == 4; const char* un = amp ? "A" : p.pt[serie].unidad;
    float a = amp ? 0 : fminf(p.pt[serie].en0, p.pt[serie].en100), z = amp ? 40.0f : fmaxf(p.pt[serie].en0, p.pt[serie].en100), mi = NAN, ma = NAN, u = NAN;
    for (int k = 0; k < n; k++) { float v = p.muestra(serie, larga, k); if (isnan(v)) continue; if (isnan(mi) || v < mi) mi = v; if (isnan(ma) || v > ma) ma = v; u = v; }
    if (amp && ma > z) z = ceilf(ma / 10) * 10;
    auto yy = [&](float v) { v = v < a ? a : v > z ? z : v; return Y + AL - 1 - (v - a) / (z - a) * (AL - 1); };
    char c[3][12]; numero(c[0], 12, amp ? p.totalFuerza : p.pt[serie].valor); numero(c[1], 12, mi); numero(c[2], 12, ma);
    snprintf(b, sizeof b, "%s %s", c[0], un); l.texto(MEDIA, X, 56, b, TINTA); snprintf(b, sizeof b, "mín %s   máx %s", c[1], c[2]); l.texto(CHICA, X + AN, 58, b, GRIS, 2);
    l.rect(X, Y, AN, AL, PANEL);
    if (!amp && p.pt[serie].usado) { int ya = (int)yy(p.pt[serie].alto), yb = (int)yy(p.pt[serie].bajo); l.rect(X, ya, AN, yb - ya + 1, BANDA); l.texto(CHICA, X + AN + 4, ya - 6, "alto", GRIS); l.texto(CHICA, X + AN + 4, yb - 6, "bajo", GRIS); }
    for (int i = 0; i <= 4; i++) { float v = a + (z - a) * i / 4; int y = (int)yy(v); l.rect(X, y, AN, 1, LINEA); escala(b, sizeof b, v); l.texto(CHICA, X - 4, y - 7, b, GRIS, 2); }
    if (!n || isnan(mi)) l.texto(CHICA, X + AN / 2, Y + 44, "sin datos todavía", GRIS, 1);
    for (int k = 1; k < n; k++) { float v0 = p.muestra(serie, larga, k - 1), v1 = p.muestra(serie, larga, k); if (isnan(v0) || isnan(v1)) continue; int x = X + AN - n + k; l.trazo(x - 1, yy(v0), x, yy(v1), DATO); }
    if (!isnan(u)) l.rect(X + AN - 3, (int)yy(u) - 2, 5, 5, DATO);
    l.texto(CHICA, X, Y + AL + 4, larga ? "-60 min" : "-8 min", GRIS); l.texto(CHICA, X + AN / 2, Y + AL + 4, larga ? "-30 min" : "-4 min", GRIS, 1); l.texto(CHICA, X + AN, Y + AL + 4, "ahora", GRIS, 2);
  }

  void fuerza(Lienzo& l, const Datos& d) const {
    const aplink::InfoMod* m = nullptr; uint8_t pos = 0; int k = 0, n = cuantasFuerza(d);
    for (uint8_t p = 1; p <= aplink::MAX_MODULOS && !m; p++) if (const aplink::InfoMod* q = d.e->modulo(p)) if (q->caps.tipo == proceso::T_FUERZA && k++ == (n ? fuerzaN % n : 0)) { m = q; pos = p; }
    if (!m) { l.texto(MEDIA, 160, 96, "No hay un PLC Fuerza conectado", TINTA, 1); l.texto(CHICA, 160, 118, "Conéctalo con el cable AP LINK: aparece solo", GRIS, 1); return; }
    char b[48]; float tot = 0; for (int i = 0; i < 8; i++) tot += m->ana[i] / 1000.0f;
    snprintf(b, sizeof b, "Módulo %d%s", pos, m->perdido ? ": sin respuesta" : ""); l.texto(CHICA, 6, 31, b, m->perdido ? ROJO : TINTA);
    if (n > 1) { l.rect(256, 28, 60, 18, PANEL); l.marco(256, 28, 60, 18, GRIS); l.texto(CHICA, 286, 30, "otro ›", TINTA, 1); }
    const int X = 74, AN = 176; const float ESC = 12.0f;
    for (int i = 0; i < 8; i++) {
      int y = 50 + i * 15; bool on = m->sal >> i & 1, corte = m->fallas >> (8 + i) & 1; float a = m->ana[i] / 1000.0f; int w = (int)(fminf(a, ESC) / ESC * AN);
      snprintf(b, sizeof b, "Salida %d", i + 1); l.texto(CHICA, 6, y - 1, b, TINTA); l.rect(58, y + 1, 10, 10, on ? DATO : PANEL); l.marco(58, y + 1, 10, 10, GRIS);
      l.rect(X, y + 1, AN, 10, PANEL); l.rect(X, y + 1, w, 10, corte || a > 9.0f ? ROJO : DATO); l.rect(X + (int)(9.0f / ESC * AN), y - 1, 2, 14, GRIS);
      if (corte) { l.simbolo(253, y - 2, 1); l.texto(CHICA, 316, y - 1, "cortada", TINTA, 2); } else { snprintf(b, sizeof b, "%.1f A", (double)a); l.texto(CHICA, 314, y - 1, b, on ? TINTA : GRIS, 2); }
    }
    l.rect(0, 172, W, 1, LINEA); const int AT = 140; l.texto(CHICA, 6, 179, "Total", TINTA); l.rect(X, 181, AT, 12, PANEL); l.rect(X, 181, (int)(fminf(tot, 48) / 48 * AT), 12, tot > 40 ? ROJO : DATO); l.rect(X + (int)(40.0f / 48 * AT), 178, 2, 18, GRIS);
    snprintf(b, sizeof b, "%.1f de 40 A", (double)tot); l.texto(CHICA, 314, 174, b, TINTA, 2);
    if (m->anaModo) snprintf(b, sizeof b, "%d °C · %.1f V", m->anaModo, m->vin_mV / 1000.0); else snprintf(b, sizeof b, "sin temp · %.1f V", m->vin_mV / 1000.0);
    l.texto(CHICA, 314, 189, b, m->fallas & 8 ? ROJO : GRIS, 2);
  }

  void alarmas(Lienzo& l, const Datos& d) const {
    const proceso::Proceso& p = *d.pr; char b[64];
    if (!p.nAl) l.texto(MEDIA, 160, 100, "Todo en orden", GRIS, 1);
    for (int k = 0; k < p.nAl && k < 5; k++) {
      const proceso::Alarma& a = p.al[p.orden(k)]; int y = 30 + k * 29; l.rect(4, y, 312, 27, a.vista ? FONDO : PANEL); l.marco(4, y, 312, 27, a.vista ? LINEA : GRIS);
      if (a.activa) l.simbolo(10, y + 6, a.prio); else l.marco(10, y + 6, 15, 15, GRIS);
      p.texto(a, b, sizeof b); l.texto(MEDIA, 32, y, b, TINTA, 0, 214); l.texto(CHICA, 32, y + 13, a.activa ? proceso::Proceso::accion(a) : "Ya se normalizó", GRIS, 0, 220);
      snprintf(b, sizeof b, "%02lu:%02lu", (unsigned long)(a.t / 3600 % 24), (unsigned long)(a.t / 60 % 60)); l.texto(CHICA, 310, y + 1, b, TINTA, 2); l.texto(CHICA, 310, y + 13, a.vista ? "vista" : "nueva", GRIS, 2);
    }
    if (p.nAl > 5) { snprintf(b, sizeof b, "y %d más", p.nAl - 5); l.texto(CHICA, 8, 184, b, GRIS); }
    if (p.sinVer()) { l.rect(196, 178, 120, 24, DATO); l.texto(MEDIA, 256, 182, "Reconocer", BLANCO, 1); }
  }

  void red(Lienzo& l, const Datos& d) const {
    char b[64]; static const char* const T[10] = {"Módulo", "Rack 16", "Rack IN16", "Rack AI8", "Rack LED8", "Rack RL4", "Rack AO4", "PLC C24", "PLC Fuerza", "PLC Cerebro"};
    snprintf(b, sizeof b, "Wi-Fi %s   Ethernet %s", d.red, d.ip); l.texto(CHICA, 6, 31, b, TINTA, 0, 308);
    snprintf(b, sizeof b, "Equipo %s   Modbus TCP 502   %d módulo(s)", d.id, d.e->total()); l.texto(CHICA, 6, 46, b, GRIS, 0, 308);
    int f = 0; for (uint8_t p = 1; p <= aplink::MAX_MODULOS && f < 8; p++) if (const aplink::InfoMod* m = d.e->modulo(p)) {
      int y = 64 + f++ * 17; l.rect(4, y, 312, 16, PANEL); snprintf(b, sizeof b, "%d  %s", p, T[m->caps.tipo < 10 ? m->caps.tipo : 0]); l.texto(CHICA, 10, y + 1, b, TINTA);
      snprintf(b, sizeof b, "%d S  %d E  %d A", m->caps.nSal, m->caps.nEnt, m->caps.nAna); l.texto(CHICA, 176, y + 1, b, GRIS, 1);
      if (m->perdido) { l.simbolo(222, y, 1); l.texto(CHICA, 310, y + 1, "sin respuesta", TINTA, 2); } else { snprintf(b, sizeof b, "%.1f V", m->vin_mV / 1000.0); l.texto(CHICA, 310, y + 1, b, TINTA, 2); }
    }
  }
};

}  // namespace pantalla
