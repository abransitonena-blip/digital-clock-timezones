// Lazo PID (regula.h) contra plantas conocidas: respuesta, tope de salida, ruido, autoajuste y salida repartida.
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <algorithm>
#include "../APRack/regula.h"
using namespace regula;
static int fallas = 0, pruebas = 0;
#define OK(c) do { pruebas++; if (!(c)) { fallas++; printf("  FALLA línea %d: %s\n", __LINE__, #c); } } while (0)

struct Planta {                                    // primer orden con retraso: tau dy/dt = K u(t - theta) - y   (todo en %)
  float K, tau, theta, y = 0, d = 0; std::deque<float> cola{};
  float paso(float u, float dt) { cola.push_back(u); float ur = 0; if (cola.size() > (size_t)(theta / dt)) { ur = cola.front(); cola.pop_front(); } y += (K * ur + d - y) * dt / tau; return y; }
};
struct Medida { float pico = -1e9f, fin = 0, error = 0; };
static float ruido() { return (rand() % 2001 - 1000) / 1000.0f; }
static Medida correr(Pid& c, Planta& p, float sp, float seg, float amp = 0, bool repartida = false) {
  Medida m; float acum = 0; int n = 0;
  for (int i = 0; i < (int)(seg * 10); i++) {
    c.paso(sp, p.y + amp * ruido(), true, 0.1f); float u = c.u;
    if (repartida) { int on = 0; for (int k = 0; k < 10; k++) on += c.repartir(10); u = on * 10.0f; }
    p.paso(u, 0.1f); m.pico = std::max(m.pico, p.y); if (i > seg * 8) { acum += std::fabs(p.y - sp); n++; }
  }
  m.fin = p.y; m.error = acum / n; return m;
}

int main() {
  // 1. SIMC con la planta conocida (K = 2, tau = 300 s, theta = 10 s, tc = theta): Kc = tau / (K 2 theta) = 7.5, Ti = min(tau, 8 theta) = 80 s
  { Pid c; c.kc = 7.5f; c.ti = 80; Planta p{2, 300, 10}; Medida m = correr(c, p, 60, 1500); printf("  SIMC, planta conocida: pico %.1f %%, error final %.2f %%\n", m.pico, m.error); OK(m.pico < 66 && m.error < 0.1f);
    p.d = -20; m = correr(c, p, 60, 1200); OK(m.error < 0.1f); }                                                          // se recupera de una perturbación
  // 2. la parte integral no se carga con la salida al tope: 20 minutos sin poder llegar, y al bajar la consigna responde enseguida
  { Pid c; c.kc = 5; c.ti = 60; Planta p{0.5f, 200, 5}; correr(c, p, 80, 1200); OK(c.u == 100); int i = 0; for (; i < 6000 && c.u >= 100; i++) { c.paso(30, p.y, true, 0.1f); p.paso(c.u, 0.1f); } OK(i < 20); }
  // 3. cambiar la consigna no da golpe derivativo, y la derivada sigue a la medida
  { Pid a, b; a.kc = b.kc = 2; a.ti = b.ti = 100; b.td = 20; for (int i = 0; i < 50; i++) { a.paso(50, 48, true, .1f); b.paso(50, 48, true, .1f); } float da = a.u, db = b.u; a.paso(55, 48, true, .1f); b.paso(55, 48, true, .1f); OK(std::fabs((b.u - db) - (a.u - da)) < 0.01f); }
  // 4. sin permiso o sin medida la salida se va a 0, y no guarda memoria
  { Pid c; c.kc = 3; c.ti = 20; for (int i = 0; i < 300; i++) c.paso(50, 40, true, .1f); OK(c.u > 0 && c.estado == REGULANDO); c.paso(50, NAN, true, .1f); OK(c.u == 0 && c.estado == SIN_MEDIDA && !c.repartir(10)); c.paso(50, 40, false, .1f); OK(c.u == 0 && c.integ == 0 && c.estado == PARADO); }
  // 5. salida repartida: el promedio es el pedido
  { Pid c; c.kc = 1; c.ti = 1000; c.b = 1; c.paso(63, 26, true, .1f); int on = 0; for (int i = 0; i < 10000; i++) on += c.repartir(10); OK(std::abs(on / 100 - 37) <= 1); }
  // 6. autoajuste en cuatro plantas lentas con ruido; las constantes se comparan con la regla SIMC exacta y luego se usan
  { struct { float K, tau, theta, sp; } P[4] = {{2, 300, 10, 60}, {3, 600, 20, 50}, {1.5f, 900, 15, 70}, {2.5f, 240, 12, 40}};
    for (auto& q : P) {
      Pid c; c.kc = 1; c.ti = 100; c.ciclo = 10; c.histe = 0.5f; Planta p{q.K, q.tau, q.theta}; OK(c.empezarAjuste()); float t = 0;
      while (c.aj == EN_CURSO && t < 20000) { c.paso(q.sp, p.y + 0.05f * ruido(), true, .1f); bool on = false; for (int k = 0; k < 10; k++) on = c.repartir(10); p.paso(on ? 100 : 0, .1f); t += .1f; }
      float th = q.theta + 5, kE = q.tau / (q.K * 2 * th); OK(c.aj == LISTO);
      Planta z{q.K, q.tau, q.theta}; Pid d; d.kc = c.kc; d.ti = c.ti; Medida m = correr(d, z, q.sp, 4000, 0.05f, true);
      printf("  Autoajuste K %.1f tau %.0f retraso %.0f: Kc %.2f (exacta %.2f), Ti %.0f (exacta %.0f), en %.0f min; pico +%.1f %%, error %.2f %%\n", q.K, q.tau, q.theta, c.kc, kE, c.ti, 8 * th, t / 60, m.pico - q.sp, m.error);
      OK(c.kc > 0.7f * kE && c.kc < 1.3f * kE && c.ti > 0.7f * 8 * th && c.ti < 1.3f * 8 * th); OK(m.pico < q.sp + 8 && m.error < 0.6f);
    } }
  // 7. enfriar (Kc negativo) también se autoajusta
  { Pid c; c.kc = -1; c.ti = 100; Planta p{-2, 400, 12}; p.d = 80; p.y = 80; OK(c.empezarAjuste()); float t = 0; while (c.aj == EN_CURSO && t < 20000) { c.paso(40, p.y, true, .1f); p.paso(c.u, .1f); t += .1f; } OK(c.aj == LISTO && c.kc < 0); Pid d; d.kc = c.kc; d.ti = c.ti; Medida m = correr(d, p, 40, 3000); OK(m.error < 0.3f); }
  // 8. lo que no sirve se dice: sin respuesta, y corte a media prueba
  { Pid c; c.kc = 1; c.empezarAjuste(); for (int i = 0; i < 160000 && c.aj == EN_CURSO; i++) c.paso(50, 20, true, .1f); OK(c.aj == FALLO_TIEMPO && c.kc == 1); Pid d; d.kc = 1; d.empezarAjuste(); d.paso(50, 20, true, .1f); d.paso(50, NAN, true, .1f); OK(d.aj == FALLO_CORTADO && d.u == 0); }
  if (fallas) { printf("Lazo PID: %d de %d fallaron\n", fallas, pruebas); return 1; }
  printf("Lazo PID: todo bien (%d comprobaciones)\n", pruebas); return 0;
}
