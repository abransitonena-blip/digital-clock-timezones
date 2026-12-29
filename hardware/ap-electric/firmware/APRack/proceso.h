// PLC Cerebro: datos de proceso (puntos con unidades y límites), alarmas y tendencias. Portable: sin Arduino, sin memoria dinámica.
//
// Punto: una entrada analógica de la cadena (1 = la primera) convertida a su unidad. Orden: PT k nombre|unidad|en 0 %|en 100 %|bajo|alto  (k = 1..4; PT k - lo borra).
//   La entrada en tensión va de 0 a 10 V y la de corriente de 4 a 20 mA. Según NAMUR NE 43: 3.6 mA o menos y 21 mA o más son falla, no medida.
//   Octavo dato opcional: tipo de señal (T temperatura, P presión, F caudal, N nivel) o «segundos,zona %». Sin él, sale de la unidad; si la unidad no lo dice, 3 s y 1 %.
//   Puntos de partida de EEMUA 191 (se ajustan a cada proceso): T 60 s y 1 % · P 15 s y 2 % · F 15 s y 5 % · N 60 s y 5 %.
// Alarmas: cada una tiene prioridad (1 = actuar ya, 2 = pronto, 3 = aviso) y pasa por activa -> reconocida -> normal. Una alarma que se quitó sola sigue en la lista hasta reconocerla.
// Tendencias: 240 muestras por serie en dos ventanas: 8 minutos (cada 2 s) y 1 hora (cada 15 s, promedio).
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "ap_link.h"

namespace proceso {

constexpr int N_PUNTOS = 4, N_ALARMAS = 16, N_MUESTRAS = 240, N_SERIES = 5;     // serie 4 = corriente total de los PLC Fuerza (A)
constexpr uint8_t T_FUERZA = 8, T_SENSE = 11;

struct Punto {
  char nombre[17] = "", unidad[8] = "";
  float en0 = 0, en100 = 100, bajo = 0, alto = 100;
  bool usado = false, roto = false, valido = false;
  uint8_t canal = 0;                   // analógica global que se muestra (0 = la del mismo número que el punto)
  float valor = NAN;
  bool pasada = false;                 // la señal dio 21 mA o más: el transmisor avisa falla
  uint16_t seg = 3; float zona = 1;    // retardo para avisar y zona muerta para quitar el aviso (% del intervalo)
};

enum Que : uint8_t { NIVEL_BAJO = 1, NIVEL_ALTO, CABLE_ROTO, SIN_ENLACE, TENSION_BAJA, TENSION_ALTA, FALLA_CHIP, TEMPERATURA, DISPARO, SENAL_FALLA, EQUIPO_MODBUS };

struct Alarma {
  uint8_t que = 0, a = 0, b = 0;      // a = punto o módulo; b = salida
  uint8_t prio = 3;
  bool activa = false, vista = false;
  uint32_t t = 0;                      // segundo en que apareció (hora local si se sabe; si no, segundos encendido)
};

struct Proceso {
  Punto pt[N_PUNTOS];
  Alarma al[N_ALARMAS]; int nAl = 0;
  float corta[N_SERIES][N_MUESTRAS], larga[N_SERIES][N_MUESTRAS];
  int nCorta = 0, iCorta = 0, nLarga = 0, iLarga = 0, kSeg = 0;
  float acum[N_SERIES] = {}; int cuenta[N_SERIES] = {};
  uint16_t retardo[N_PUNTOS][2] = {};
  float totalFuerza = NAN;
  uint8_t maxVisto = 0;                // hasta qué posición ha habido módulos desde que encendió

  // ---- configuración ----
  static bool numero(const char* s, float* v) { char* f; double x = strtod(s, &f); while (*f == ' ') f++; if (f == s || *f || !isfinite(x) || fabs(x) > 1e6) return false; *v = (float)x; return true; }
  static char tipoDeUnidad(const char* u) {
    static const char *T[] = {"°C", "°F", "K"}, *P[] = {"bar", "mbar", "psi", "kPa", "MPa", "Pa"}, *F[] = {"L/min", "L/h", "L/s", "m3/h", "m³/h", "gpm", "GPM", "kg/h"};
    for (auto x : T) if (!strcmp(u, x)) return 'T';
    for (auto x : P) if (!strcmp(u, x)) return 'P';
    for (auto x : F) if (!strcmp(u, x)) return 'F';
    return 0;
  }
  bool configurar(const char* s) {                                     // "k nombre|unidad|en0|en100|bajo|alto[|canal[|tipo]]" o "k -"
    char* f; long k = strtol(s, &f, 10);
    if (f == s || k < 1 || k > N_PUNTOS) return false;
    while (*f == ' ') f++;
    if (!strcmp(f, "-")) { pt[k - 1] = Punto(); return true; }
    char b[96]; if (strlen(f) >= sizeof b) return false;
    strcpy(b, f);
    char* c[8]; int n = 0; char* p = b;
    while (n < 8) { c[n++] = p; p = strchr(p, '|'); if (!p) break; *p++ = 0; }
    if (n < 6 || p) return false;
    Punto q;
    if (!*c[0] || strlen(c[0]) >= sizeof q.nombre || strlen(c[1]) >= sizeof q.unidad) return false;
    for (const char* z = b; z < c[2]; z++) if ((uint8_t)*z < 32 && *z) return false;
    if (strpbrk(c[0], "\"\\") || strpbrk(c[1], "\"\\")) return false;
    strcpy(q.nombre, c[0]); strcpy(q.unidad, c[1]);
    if (!numero(c[2], &q.en0) || !numero(c[3], &q.en100) || !numero(c[4], &q.bajo) || !numero(c[5], &q.alto)) return false;
    if (q.en0 == q.en100 || q.bajo >= q.alto) return false;
    char tipo = tipoDeUnidad(q.unidad);
    if (n == 8) {
      if (strchr("TPFN", c[7][0]) && c[7][0] && !c[7][1]) tipo = c[7][0];
      else { char* g; long s = strtol(c[7], &g, 10); float z; if (g == c[7] || *g != ',' || s < 1 || s > 3600 || !numero(g + 1, &z) || z < 0 || z > 20) return false; tipo = 0; q.seg = (uint16_t)s; q.zona = z; }
    }
    if (tipo) { q.seg = tipo == 'T' || tipo == 'N' ? 60 : 15; q.zona = tipo == 'T' ? 1 : tipo == 'P' ? 2 : 5; }
    if (n >= 7 && *c[6]) { char* g; long x = strtol(c[6], &g, 10); if (g == c[6] || *g || x < 1 || x > 128) return false; q.canal = (uint8_t)x; }     // 16 módulos x 8
    q.usado = true; pt[k - 1] = q; return true;
  }
  // ---- alarmas ----
  void poner(uint8_t que, uint8_t a, uint8_t b, uint8_t prio, bool on, uint32_t t) {
    int i = 0; while (i < nAl && !(al[i].que == que && al[i].a == a && al[i].b == b)) i++;
    if (i < nAl) {
      if (on && !al[i].activa) { al[i].activa = true; al[i].vista = false; al[i].t = t; }
      else if (!on) { al[i].activa = false; if (al[i].vista) quitar(i); }
      return;
    }
    if (!on) return;
    if (nAl == N_ALARMAS) {                                            // llena: sale la menos importante (primero las que ya no están activas)
      int m = 0; for (int k = 1; k < nAl; k++) if (peso(al[k]) > peso(al[m]) || (peso(al[k]) == peso(al[m]) && al[k].t < al[m].t)) m = k;
      if (!(peso(al[m]) > prio)) return;
      quitar(m);
    }
    Alarma x; x.que = que; x.a = a; x.b = b; x.prio = prio; x.activa = true; x.t = t; al[nAl++] = x;
  }
  static int peso(const Alarma& x) { return x.prio + (x.activa ? 0 : 10); }
  void quitar(int i) { for (int k = i; k + 1 < nAl; k++) al[k] = al[k + 1]; nAl--; }
  void reconocer() { for (int i = nAl - 1; i >= 0; i--) { al[i].vista = true; if (!al[i].activa) quitar(i); } }
  int sinVer() const { int n = 0; for (int i = 0; i < nAl; i++) n += !al[i].vista; return n; }
  int activas(uint8_t prio = 0) const { int n = 0; for (int i = 0; i < nAl; i++) n += al[i].activa && (!prio || al[i].prio == prio); return n; }
  // orden de la lista: primero sin reconocer, luego por prioridad y por la más reciente. Devuelve el índice de la k-ésima.
  int orden(int k) const {
    bool usado[N_ALARMAS] = {}; int mejor = -1;
    for (int v = 0; v <= k; v++) {
      mejor = -1;
      for (int i = 0; i < nAl; i++) {
        if (usado[i]) continue;
        if (mejor < 0) { mejor = i; continue; }
        int a = al[i].vista * 100 + peso(al[i]), b = al[mejor].vista * 100 + peso(al[mejor]);
        if (a < b || (a == b && al[i].t > al[mejor].t)) mejor = i;
      }
      if (mejor < 0) return -1;
      usado[mejor] = true;
    }
    return mejor;
  }
  void texto(const Alarma& x, char* o, size_t n) const {
    const char* np = x.a >= 1 && x.a <= N_PUNTOS ? pt[x.a - 1].nombre : "";
    switch (x.que) {
      case NIVEL_BAJO: snprintf(o, n, "%s bajo", np); break;
      case NIVEL_ALTO: snprintf(o, n, "%s alto", np); break;
      case CABLE_ROTO: snprintf(o, n, "%s: cable abierto", np); break;
      case SENAL_FALLA: snprintf(o, n, "%s: falla del transmisor", np); break;
      case EQUIPO_MODBUS: snprintf(o, n, "Equipo Modbus %d sin respuesta", x.a); break;
      case SIN_ENLACE: snprintf(o, n, "Módulo %d sin respuesta", x.a); break;
      case TENSION_BAJA: snprintf(o, n, "Módulo %d: tensión baja", x.a); break;
      case TENSION_ALTA: snprintf(o, n, "Módulo %d: tensión alta", x.a); break;
      case FALLA_CHIP: snprintf(o, n, "Módulo %d: falla interna", x.a); break;
      case TEMPERATURA: snprintf(o, n, "Módulo %d: temperatura alta", x.a); break;
      case DISPARO: snprintf(o, n, "Módulo %d: salida %d cortada", x.a, x.b); break;
      default: snprintf(o, n, "Alarma %d", x.que);
    }
  }
  static const char* accion(const Alarma& x) {                          // qué hacer: una alarma sin acción no sirve
    switch (x.que) {
      case NIVEL_BAJO: case NIVEL_ALTO: return "Revisar el proceso y su límite";
      case SENAL_FALLA: return "Revisar el transmisor (21 mA o más)";
      case EQUIPO_MODBUS: return "Revisar cable A/B, dirección y baudios";
      case CABLE_ROTO: return "Revisar cable y transmisor";
      case SIN_ENLACE: return "Revisar cable AP LINK y alimentación";
      case TENSION_BAJA: case TENSION_ALTA: return "Medir la fuente de 24 V";
      case TEMPERATURA: return "Bajar la carga y ventilar";
      case DISPARO: return "Revisar la carga; apagar y encender";
      default: return "Reiniciar; si sigue, revisar la placa";
    }
  }
  // convierte la entrada del punto a su unidad; la usan la pantalla (cada segundo) y los lazos (cada 0.1 s)
  bool leer(const aplink::Enlace& e, int k) {
    Punto& q = pt[k]; q.valido = q.roto = q.pasada = false; q.valor = NAN; uint8_t mo, lo;
    if (!q.usado || !e.analogicaGlobal(q.canal ? q.canal : k + 1, &mo, &lo)) return false;
    const aplink::InfoMod* m = e.modulo(mo); if (m->perdido) return false;
    float pc;
    if (m->caps.tipo == T_SENSE) {                                       // 0 a 10 000 = 0 a 100 %; sin tarjeta o con falla = cable abierto
      if (!(m->anaModo >> (lo - 1) & 1) || m->fallas >> (7 + lo) & 1) { q.roto = true; return false; }
      pc = m->ana[lo - 1] / 10000.0f;
    } else {
      bool ma = m->anaModo >> (lo - 1) & 1; float x = m->ana[lo - 1] / 1000.0f;
      if (ma && (x <= 3.6f || x >= 21.0f)) { q.roto = true; q.pasada = x >= 21.0f; return false; }
      pc = ma ? (x - 4.0f) / 16.0f : x / 10.0f;
    }
    q.valor = q.en0 + pc * (q.en100 - q.en0); return q.valido = true;
  }
  // ---- cada segundo (solo en el cabeza) ----
  void segundo(const aplink::Enlace& e, uint32_t t) {
    totalFuerza = NAN; float tot = 0; bool hay = false;
    for (uint8_t p = 1; p <= aplink::MAX_MODULOS; p++) {
      const aplink::InfoMod* m = e.modulo(p);
      if (!m) {                                                        // salió de la cadena: el aviso sigue activo hasta que regrese o se reinicie el Cerebro
        for (int i = nAl - 1; i >= 0; i--) if (al[i].que > SIN_ENLACE && al[i].a == p && al[i].activa) poner(al[i].que, p, al[i].b, al[i].prio, false, t);
        if (p <= maxVisto) poner(SIN_ENLACE, p, 0, 1, true, t);
        continue;
      }
      if (p > maxVisto) maxVisto = p;
      poner(SIN_ENLACE, p, 0, 1, m->perdido, t);
      if (m->perdido) continue;
      poner(FALLA_CHIP, p, 0, 2, m->fallas & 1, t); poner(TENSION_BAJA, p, 0, 2, m->fallas & 2, t); poner(TENSION_ALTA, p, 0, 2, m->fallas & 4, t);
      if (m->caps.tipo == T_FUERZA) {
        poner(TEMPERATURA, p, 0, 1, m->fallas & 8, t);
        for (int i = 0; i < 8; i++) poner(DISPARO, p, i + 1, 1, m->fallas >> (8 + i) & 1, t);
        hay = true; for (int i = 0; i < 8; i++) tot += m->ana[i] / 1000.0f;
      }
    }
    if (hay) totalFuerza = tot;
    for (int k = 0; k < N_PUNTOS; k++) {
      Punto& q = pt[k]; leer(e, k);
      // tiempo fuera del límite para avisar y zona de regreso para quitarla: sin esto una señal en el borde llena la lista
      float h = fabsf(q.en100 - q.en0) * q.zona / 100;
      bool fuera[2] = {q.valido && q.valor < q.bajo, q.valido && q.valor > q.alto}, dentro[2] = {!q.valido || q.valor > q.bajo + h, !q.valido || q.valor < q.alto - h};
      for (int j = 0; j < 2; j++) {
        if (fuera[j]) { if (retardo[k][j] < q.seg) retardo[k][j]++; } else retardo[k][j] = 0;
        if (retardo[k][j] >= q.seg) poner(j ? NIVEL_ALTO : NIVEL_BAJO, k + 1, 0, 2, true, t); else if (dentro[j]) poner(j ? NIVEL_ALTO : NIVEL_BAJO, k + 1, 0, 2, false, t);
      }
      poner(CABLE_ROTO, k + 1, 0, 2, q.usado && q.roto && !q.pasada, t); poner(SENAL_FALLA, k + 1, 0, 2, q.usado && q.pasada, t);
    }
    kSeg++;
    for (int s = 0; s < N_SERIES; s++) { float v = s < N_PUNTOS ? pt[s].valor : totalFuerza; if (!isnan(v)) { acum[s] += v; cuenta[s]++; } if (kSeg % 2 == 0) corta[s][iCorta] = v; }
    if (kSeg % 2 == 0) { iCorta = (iCorta + 1) % N_MUESTRAS; if (nCorta < N_MUESTRAS) nCorta++; }
    if (kSeg % 15 == 0) {
      for (int s = 0; s < N_SERIES; s++) { larga[s][iLarga] = cuenta[s] ? acum[s] / cuenta[s] : NAN; acum[s] = 0; cuenta[s] = 0; }
      iLarga = (iLarga + 1) % N_MUESTRAS; if (nLarga < N_MUESTRAS) nLarga++;
    }
  }
  int muestras(bool hora) const { return hora ? nLarga : nCorta; }
  float muestra(int s, bool hora, int k) const {                        // k = 0 la más vieja
    int n = muestras(hora), i = hora ? iLarga : iCorta; return (hora ? larga : corta)[s][(i - n + k + 2 * N_MUESTRAS) % N_MUESTRAS];
  }
};

}  // namespace proceso
