// PLC Cerebro: une los lazos PID (regula.h) y el maestro Modbus (maestro.h) con el programa del PLC. Portable.
//
//   PID k consigna|Kc|Ti s|Td s|ciclo s|permiso[|min|max]    k = 1 a 4; la medida es el punto PT k. Consigna: un número en la unidad del punto, o R1 a R16.
//                                                            permiso: Mn (el lazo solo trabaja con esa marca en 1) o 0 (siempre que el PLC esté en RUN)
//   PID k AUTO [mitad]    autoajuste; mitad = cuánto mueve la salida arriba y abajo de donde está (sin ella, de min a max)      PID k -  lo borra
//   MB ...                ver maestro.h
// El lazo no manda ninguna salida por su cuenta: el programa la usa con S31 a S34 (o por Modbus con P1 a P4), junto con paros y enclavamientos.
#pragma once
#include "maestro.h"
#include "plc_rack.h"
#include "proceso.h"
#include "regula.h"

namespace campo {

constexpr int N_LAZOS = 4;

struct Lazo { bool usado = false; uint8_t r = 0, permiso = 0; float sp = 0; regula::Pid c; };

struct Campo : aprack::Extra, maestro::Fuentes {
  aprack::PlcRack* plc; proceso::Proceso* pr; Lazo l[N_LAZOS]; maestro::Maestro mb; bool esMaestro = false;
  uint32_t t01 = 0, t10 = 0; uint8_t cambiados = 0;                       // cambiados: lazos con constantes nuevas por guardar
  Campo(aprack::PlcRack* a, proceso::Proceso* b) : plc(a), pr(b) { mb.f = this; plc->x = this; }

  float consigna(int k) const { return l[k].r ? plc->r[l[k].r - 1] : l[k].sp; }
  float aPct(int k, float v) const { const proceso::Punto& q = pr->pt[k]; return (v - q.en0) / (q.en100 - q.en0) * 100; }

  bool orden(const char* s) {
    if (!strncmp(s, "MB ", 3)) return mb.configurar(s + 3);
    if (strncmp(s, "PID ", 4)) return false;
    char* e; long k = strtol(s + 4, &e, 10); if (e == s + 4 || k < 1 || k > N_LAZOS) return false; while (*e == ' ') e++;
    Lazo& x = l[k - 1];
    if (!strcmp(e, "-")) { x = Lazo(); return true; }
    if (!strncmp(e, "AUTO", 4)) {
      float m = 0; if (e[4] && (e[4] != ' ' || !maestro::Maestro::num(e + 5, &m) || m < 1 || m > 50)) return false;
      return x.usado && plc->run && permitido(k - 1) && pr->pt[k - 1].valido && x.c.empezarAjuste(m);
    }
    char b[80]; if (strlen(e) >= sizeof b) return false; strcpy(b, e);
    char* c[8]; int n = 0; char* q = b; while (n < 8) { c[n++] = q; q = strchr(q, '|'); if (!q) break; *q++ = 0; }
    if ((n != 6 && n != 8) || q) return false;
    auto num = maestro::Maestro::num; Lazo y; long v;
    if (c[0][0] == 'R') { if (!maestro::Maestro::ent(c[0] + 1, 1, 16, &v)) return false; y.r = (uint8_t)v; } else if (!num(c[0], &y.sp)) return false;
    if (!num(c[1], &y.c.kc) || !num(c[2], &y.c.ti) || !num(c[3], &y.c.td) || !num(c[4], &y.c.ciclo)) return false;
    if (fabsf(y.c.kc) > 100 || y.c.ti < 0.5f || y.c.ti > 36000 || y.c.td < 0 || y.c.td > 3600 || y.c.ciclo < 1 || y.c.ciclo > 600) return false;
    if (c[5][0] == 'M') { if (!maestro::Maestro::ent(c[5] + 1, 1, 128, &v)) return false; y.permiso = (uint8_t)v; } else if (strcmp(c[5], "0")) return false;
    if (n == 8 && (!num(c[6], &y.c.umin) || !num(c[7], &y.c.umax) || y.c.umin < 0 || y.c.umax > 100 || y.c.umin >= y.c.umax)) return false;
    y.usado = true;
    if (x.usado && x.c.estado == regula::REGULANDO) { y.c.integ = x.c.integ; y.c.u = x.c.u; y.c.pvPrev = x.c.pvPrev; y.c.primera = false; y.c.estado = x.c.estado; }     // cambiar constantes en marcha no reinicia el lazo
    x = y; return true;
  }
  bool permitido(int k) const { return !l[k].permiso || plc->prog.m[l[k].permiso]; }
  size_t texto(int k, char* o, size_t n) const {                          // la misma orden que lo configura (para guardarla)
    const Lazo& x = l[k]; char sp[16]; if (x.r) snprintf(sp, sizeof sp, "R%d", x.r); else snprintf(sp, sizeof sp, "%g", (double)x.sp);
    char pe[8]; snprintf(pe, sizeof pe, x.permiso ? "M%d" : "0", x.permiso);
    return (size_t)snprintf(o, n, "%d %s|%.4g|%.4g|%.4g|%g|%s|%g|%g", k + 1, sp, (double)x.c.kc, (double)x.c.ti, (double)x.c.td, (double)x.c.ciclo, pe, (double)x.c.umin, (double)x.c.umax);
  }

  void paso(uint32_t t) {                                                 // en cada vuelta del cabeza, antes que el programa
    if (t - t01 >= 100) {
      uint32_t d = t - t01 > 500 ? 500 : t - t01; t01 = t;
      for (int k = 0; k < N_LAZOS; k++) if (l[k].usado) {
        bool v = pr->leer(*plc->e, k); auto antes = l[k].c.aj;
        l[k].c.paso(aPct(k, consigna(k)), v ? aPct(k, pr->pt[k].valor) : NAN, plc->run && permitido(k), d / 1000.0f);
        if (antes == regula::EN_CURSO && l[k].c.aj == regula::LISTO) cambiados |= 1 << k;
      }
    }
    if (t - t10 >= 10) { uint32_t d = t - t10 > 100 ? 100 : t - t10; t10 = t; for (auto& x : l) if (x.usado) x.c.repartir(d); }
    if (esMaestro) mb.paso(t);
  }
  void segundo(uint32_t t) {                                              // un aviso por equipo Modbus que no contesta
    for (int k = 0; k < maestro::N; k++) if (mb.p[k].usado) {
      bool primero = true, malo = false; for (int j = 0; j < maestro::N; j++) if (mb.p[j].usado && mb.p[j].esclavo == mb.p[k].esclavo) { if (j < k) primero = false; malo |= mb.malo(j); }
      if (primero) pr->poner(proceso::EQUIPO_MODBUS, mb.p[k].esclavo, 0, 2, esMaestro && malo, t);
    }
  }
  // ---- lo que ve el programa ----
  float valor(int i) override { if (i >= 201 && i <= 216) return mb.p[i - 201].valor; if (i >= 221 && i <= 224 && l[i - 221].usado) return l[i - 221].c.u; return NAN; }
  bool marca(int i) override {
    if (i == 8) return esMaestro && mb.algunMalo();
    if (i >= 31 && i <= 34) return l[i - 31].c.salida;
    if (i >= 41 && i <= 44) return l[i - 41].c.estado == regula::REGULANDO || l[i - 41].c.estado == regula::AJUSTANDO;
    if (i >= 51 && i <= 66) return mb.p[i - 51].ok;
    return false;
  }
  float fuente(char a, int i) override { if (!plc->run) return 0; return a == 'M' ? (plc->prog.m[i] ? 1.0f : 0.0f) : a == 'P' ? l[i - 1].c.u / 100 : plc->r[i - 1] / 100; }

  // ,"pid":[{k, sp, pv, u, e estado, aj autoajuste, kc, ti, td}],"mb":[{k, ok, ex, v}]
  size_t json(char* o, size_t n) const override {
    size_t i = 0; auto p = [&](const char* fm, auto... a) { if (i < n) { int w = snprintf(o + i, n - i, fm, a...); i += w > 0 ? (size_t)w : 0; } };
    p(",\"pid\":[%s", ""); bool c = false;
    for (int k = 0; k < N_LAZOS; k++) if (l[k].usado) {
      const Lazo& x = l[k]; float v = pr->pt[k].valor; p("%s{\"k\":%d,\"sp\":%.4g,\"pv\":", c ? "," : "", k + 1, (double)consigna(k)); if (v == v) p("%.4g", (double)v); else p("%s", "null"); c = true;
      p(",\"u\":%.1f,\"e\":%d,\"aj\":%d,\"kc\":%.4g,\"ti\":%.4g,\"td\":%.4g}", (double)x.c.u, x.c.estado, x.c.aj, (double)x.c.kc, (double)x.c.ti, (double)x.c.td);
    }
    p("],\"mb\":[%s", ""); c = false;
    for (int k = 0; k < maestro::N; k++) if (mb.p[k].usado) {
      const maestro::Punto& x = mb.p[k]; p("%s{\"k\":%d,\"ok\":%d,\"ex\":%d,\"v\":", c ? "," : "", k + 1, x.ok, x.exc); c = true;
      if (x.fn == 6) p("%u}", x.crudo); else if (x.valor == x.valor) p("%.6g}", (double)x.valor); else p("%s", "null}");
    }
    p("%s", "]"); return i < n ? i : n - 1;
  }
};

}  // namespace campo
