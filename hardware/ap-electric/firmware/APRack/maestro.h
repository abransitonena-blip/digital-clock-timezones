// PLC Cerebro como MAESTRO Modbus RTU por su RS-485: lee y manda variadores, medidores y controladores de otras marcas. Portable; las tramas salen de modbus.h.
//
//   MB k esclavo|3 o 4|registro|tipo|escala|suma|cada s       lee: valor = registro x escala + suma      tipo: U16 S16 U32 S32 F32 F32I (I = palabras invertidas)
//   MB k esclavo|6|registro|fuente|en 0|en 100|cada s         escribe: fuente Mn (0 o 1), Pn (lazo PID, 0 a 100 %) o Rn (consigna, 0 a 100 %)
//   MB k -                                                    lo borra        (k = 1 a 16; el registro se cuenta desde 0: 40001 es el 0)
// Con el PLC en STOP toda fuente vale 0: se sigue escribiendo «en 0». Si el Cerebro se apaga ya no escribe nada: el equipo debe tener SU vigilancia de comunicación activada.
// Cada petición espera 0.5 s y se repite 2 veces. Un equipo que no contesta se reintenta cada 5 s para no frenar a los demás.
#pragma once
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "modbus.h"

namespace maestro {

constexpr int N = 16; constexpr uint32_t ESPERA = 500, REINTENTO = 5000; constexpr uint8_t REPETIR = 2;
static const char* const TIPOS[MB_TIPOS] = {"U16", "S16", "U32", "S32", "F32", "F32I"};

struct Hilo { virtual void enviar(const uint8_t* d, uint8_t n) = 0; virtual ~Hilo() {} };
struct Fuentes { virtual float fuente(char area, int i) = 0; virtual ~Fuentes() {} };      // 0 a 1; NAN = no hay

struct Punto {
  bool usado = false, ok = false, probado = false; uint8_t esclavo = 1, fn = 3, tipo = MB_U16, exc = 0; uint16_t reg = 0, crudo = 0; char area = 0; uint8_t idx = 0;
  float a = 1, b = 0; uint32_t cada = 1000, toca = 0, ultima = 0; float valor = NAN;
};

struct Maestro {
  Punto p[N]; Hilo* h = nullptr; Fuentes* f = nullptr;
  uint8_t tx[8] = {}, rx[64] = {}, nTx = 0, nRx = 0, veces = 0; int8_t curso = -1; uint32_t tEnv = 0, tLibre = 0, buenas = 0, malas = 0; int sig = 0;

  static bool num(const char* s, float* v) { char* e; double x = strtod(s, &e); if (e == s || *e || !isfinite(x) || fabs(x) > 1e7) return false; *v = (float)x; return true; }
  static bool ent(const char* s, long a, long z, long* v) { char* e; *v = strtol(s, &e, 10); return e != s && !*e && *v >= a && *v <= z; }
  bool configurar(const char* s) {
    char* e; long k = strtol(s, &e, 10); if (e == s || k < 1 || k > N) return false; while (*e == ' ') e++;
    if (!strcmp(e, "-")) { soltar(k - 1); p[k - 1] = Punto(); return true; }
    char b[80]; if (strlen(e) >= sizeof b) return false; strcpy(b, e);
    char* c[7]; int n = 0; char* q = b; while (n < 7) { c[n++] = q; q = strchr(q, '|'); if (!q) break; *q++ = 0; }
    if (n != 7 || q) return false;
    Punto x; long v; float seg;
    if (!ent(c[0], 1, 247, &v)) return false;
    x.esclavo = (uint8_t)v;
    if (!ent(c[1], 3, 6, &v) || v == 5) return false;
    x.fn = (uint8_t)v;
    if (!ent(c[2], 0, 65535, &v)) return false;
    x.reg = (uint16_t)v;
    if (x.fn == 6) {
      x.area = c[3][0]; if (!strchr("MPR", x.area) || !x.area || !ent(c[3] + 1, 1, x.area == 'M' ? 128 : x.area == 'P' ? 4 : 16, &v)) return false; x.idx = (uint8_t)v;
    } else { int t = 0; while (t < MB_TIPOS && strcmp(c[3], TIPOS[t])) t++; if (t == MB_TIPOS) return false; x.tipo = (uint8_t)t; }
    if (!num(c[4], &x.a) || !num(c[5], &x.b) || !num(c[6], &seg) || seg < 0.1f || seg > 3600) return false;
    if (x.fn == 6 && (x.a < 0 || x.a > 65535 || x.b < 0 || x.b > 65535)) return false;
    x.cada = (uint32_t)(seg * 1000); x.usado = true; soltar(k - 1); p[k - 1] = x; return true;
  }
  void soltar(int k) { if (curso == k) curso = -1; }
  void recibir(uint8_t d) { if (curso >= 0 && nRx < sizeof rx) rx[nRx++] = d; }
  bool malo(int k) const { return p[k].usado && p[k].probado && !p[k].ok; }
  bool algunMalo() const { for (int k = 0; k < N; k++) if (malo(k)) return true; return false; }

  void paso(uint32_t t) {
    if (!h) return;
    if (curso >= 0) {
      Punto& x = p[curso]; uint8_t exc = 0; int8_t r = mbRevisar(rx, nRx, tx, &exc);
      if (r == MB_CORTA && t - tEnv < ESPERA) return;
      tLibre = t;
      if (r == MB_OK || r == MB_EXCEPCION) {                                // una excepción es una respuesta: el equipo está, pero no acepta eso
        x.exc = exc; x.probado = true; x.ok = r == MB_OK; x.toca = t + (x.ok ? x.cada : REINTENTO); x.ok ? buenas++ : malas++;
        if (x.fn != 6) x.valor = x.ok ? mbValor(rx, x.tipo) * x.a + x.b : NAN;
        curso = -1; return;
      }
      if (r != MB_CORTA && t - tEnv < ESPERA) { nRx = 0; return; }            // basura o de otro equipo: se sigue esperando la buena
      malas++;
      if (veces++ < REPETIR) { mandar(t); return; }
      x.probado = true; x.ok = false; x.exc = 0; x.valor = NAN; x.toca = t + REINTENTO; curso = -1; return;
    }
    if (t - tLibre < 5) return;                                              // silencio entre tramas (3.5 caracteres = 4 ms a 9600)
    for (int i = 0; i < N; i++) {
      int k = (sig + i) % N; Punto& x = p[k]; if (!x.usado) continue;
      if (x.fn == 6) {
        float v = f ? f->fuente(x.area, x.idx) : 0; if (!(v == v)) v = 0; v = v < 0 ? 0 : v > 1 ? 1 : v;
        uint16_t w = (uint16_t)lroundf(x.a + v * (x.b - x.a)); bool cambio = w != x.crudo && (x.ok || !x.probado) && t - x.ultima >= 100;
        if ((int32_t)(t - x.toca) < 0 && !cambio) continue;
        x.crudo = w; nTx = mbArmar(tx, x.esclavo, 6, x.reg, w);
      } else { if ((int32_t)(t - x.toca) < 0) continue; nTx = mbLeer(tx, x.esclavo, x.fn, x.reg, x.tipo); }
      curso = (int8_t)k; sig = (k + 1) % N; veces = 0; x.ultima = t; mandar(t); return;
    }
  }
  void mandar(uint32_t t) { nRx = 0; tEnv = t; h->enviar(tx, nTx); }
};

}  // namespace maestro
