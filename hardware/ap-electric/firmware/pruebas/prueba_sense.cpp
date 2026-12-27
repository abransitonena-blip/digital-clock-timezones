// Prueba en PC del AP Sense 8: selector, memorias, convertidores simulados, calibración, fallas y paso por la cadena AP LINK hasta el PLC y la pantalla.
#include <cstdio>
#include <string>
#include <map>
#include "sim_link.h"
#include "../APRack/ap_rack.h"
#include "../APRack/proceso.h"
#include "sim_sense.h"
static int pruebas = 0, fallas = 0;
#define OK(c) do { pruebas++; if (!(c)) { fallas++; printf("  FALLA línea %d: %s\n", __LINE__, #c); } } while (0)
#define CERCA(a, b, e) do { pruebas++; double x_ = (a), y_ = (b); if (!(fabs(x_ - y_) <= (e))) { fallas++; printf("  FALLA línea %d: %s = %g, esperaba %g\n", __LINE__, #a, x_, y_); } } while (0)


using namespace sense;
int main() {
  // ---- ficha ----
  { Ficha f = deFabrica(TEMP, 321), g; uint8_t b[32]; aBytes(f, b); OK(deBytes(b, &g) && g.serie == 321 && g.modelo == TEMP && !strcmp(g.unidad, "\xC2\xB0""C") && g.minimo == -50);
    for (int i = 0; i < 32; i++) for (int k = 0; k < 8; k++) { b[i] ^= 1 << k; OK(!deBytes(b, &g)); b[i] ^= 1 << k; }                      // un solo bit cambiado se nota
    memset(b, 0xFF, 32); OK(!deBytes(b, &g)); memset(b, 0, 32); OK(!deBytes(b, &g));
    f.ganancia = NAN; aBytes(f, b); OK(!deBytes(b, &g)); f = deFabrica(PESO, 1); f.maximo = f.minimo; aBytes(f, b); OK(!deBytes(b, &g)); }
  // ---- PT100 (tabla IEC 60751) ----
  for (auto x : {std::pair<float, float>{80.31f, -50}, {100.0f, 0}, {138.51f, 100}, {175.86f, 200}, {60.26f, -100}}) { CERCA(pt100(x.first), x.second, 0.06); CERCA(ohmios(crudoOhm(x.first)), x.first, 0.01); }
  // ---- agua ----
  { uint8_t m = 0; float v; int16_t s = 24000, a = 5000; int16_t r0[4] = {s, s, s, s}, r2[4] = {a, a, s, s}, mal[4] = {s, a, s, s}, medio[4] = {a, 14500, s, s};
    OK(agua(r0, &m, &v) && v == 0); OK(agua(medio, &m, &v) && v == 25); OK(agua(r2, &m, &v) && v == 50); OK(agua(medio, &m, &v) && v == 50); OK(!agua(mal, &m, &v)); }      // histéresis; arriba mojado y abajo seco = falla
  // ---- módulo completo ----
  Falso b; Modulo m(b); uint32_t pul = 0; double acumPul = 0; float hz = 0;
  auto correr = [&](uint32_t dt) { for (uint32_t i = 0; i < dt; i++) { b.ms++; acumPul += hz / 1000; pul = (uint32_t)acumPul; m.contar(1, pul); int o = b.ops; m.paso(b.ms); OK(b.ops - o <= 16); } };
  uint16_t a[8];
  correr(3000); m.valores(a); OK(m.hay() == 0 && m.fallas() == 0 && a[0] == 0);
  b.c[0].ficha(deFabrica(AGUA, 11)); b.c[1].ficha(deFabrica(PULSO, 12)); b.c[2].ficha(deFabrica(PESO, 13)); b.c[3].ficha(deFabrica(TEMP, 14)); b.c[4].ficha(deFabrica(CORRIENTE, 15));
  b.c[5].puesta = true;                                                                       // una placa ajena: contesta pero no tiene ficha
  b.c[0].volt[0] = b.c[0].volt[1] = 0.6f; hz = 75; b.c[2].cruda = 40000; b.c[3].cruda = crudoOhm(138.51f); b.c[4].ca = 0.4f;
  correr(5000); m.valores(a);
  OK(m.hay() == 0b011111 && m.fallas() == 0); OK(b.choques == 0);
  OK(a[0] == 5000); CERCA(m.p[1].valor, 10, 0.2); CERCA(a[1], 3333, 70); CERCA(m.p[3].valor, 100, 0.1); CERCA(a[3], 6000, 5); CERCA(m.p[4].valor, 12, 0.25); OK(a[5] == 0);
  // calibrar el peso: cero y patrón de 20 kg
  OK(!m.orden("3 PATRON 0") && m.orden("3 CERO")); correr(400); CERCA(m.p[2].valor, 0, 0.01);
  b.c[2].cruda = 40000 + 250000; correr(600); OK(m.orden("3 PATRON 20")); correr(400); CERCA(m.p[2].valor, 20, 0.01); m.valores(a); CERCA(a[2], 2000, 2);
  b.c[2].cruda = 40000 + 125000; correr(400); CERCA(m.p[2].valor, 10, 0.01);
  { Ficha f; OK(deBytes(b.c[2].mem, &f) && f.serie == 13); CERCA(f.ganancia * 250000, 20, 0.001); }                        // la calibración viaja con la tarjeta
  { Modulo otro(b); for (int i = 0; i < 4000; i++) { b.ms++; otro.paso(b.ms); } CERCA(otro.p[2].valor, 10, 0.01); }           // otro módulo la lee igual
  OK(m.orden("2 PULSOS 900") && !m.orden("3 PULSOS 900")); correr(2500); CERCA(m.p[1].valor, 5, 0.15);
  OK(m.orden("4 ALCANCE 0 150")); correr(500); m.valores(a); CERCA(a[3], 6667, 6); OK(!m.orden("4 ALCANCE 50 50") && !m.orden("9 CERO") && !m.orden("7 CERO") && !m.orden("1 PATRON 5"));
  // fallas: sonda abierta, sonda en corto, celda abierta, electrodo mal, tarjeta que se quita y vuelve
  b.c[3].cruda = 8000000; correr(500); m.valores(a); OK(m.fallas() == 8 && a[3] == 0); b.c[3].cruda = crudoOhm(1); correr(500); OK(m.fallas() == 8); b.c[3].cruda = crudoOhm(100); correr(500); OK(m.fallas() == 0);
  b.c[2].cruda = 8388607; correr(500); OK(m.fallas() == 4); b.c[2].cruda = 40000; correr(500); OK(m.fallas() == 0);
  b.c[0].volt[0] = 4.5f; correr(500); OK(m.fallas() == 1); b.c[0].volt[0] = 0.5f; correr(500); OK(m.fallas() == 0);
  b.c[4].puesta = false; correr(600); m.valores(a); OK(m.fallas() == 16 && a[4] == 0); correr(5000); OK(m.fallas() == 16 && !(m.hay() & 16)); OK(!m.orden("1 QUITAR"));
  { Modulo nuevo(b); nuevo.recordar(m.recordados()); OK(nuevo.fallas() == 0b11111); for (int i = 0; i < 4000; i++) { b.ms++; nuevo.paso(b.ms); } OK(nuevo.fallas() == 16); OK(nuevo.orden("5 QUITAR") && nuevo.fallas() == 0); }     // encender sin una tarjeta que ya estaba también es falla
  b.c[4].puesta = true; correr(4000); OK(m.fallas() == 0 && (m.hay() & 16));
  memset(b.c[2].nau, 0, 32); correr(8000); OK(m.fallas() == 0 && (m.hay() & 4)); CERCA(m.p[2].valor, 0, 0.01);                  // se le fue la energía al convertidor: se vuelve a configurar solo
  b.selector = false; correr(8000); OK(m.fallas() == 0b11111); b.selector = true; correr(8000); OK(m.fallas() == 0);
  // alta de una tarjeta en blanco
  OK(m.orden("6 NUEVA 3 777") && !m.orden("6 NUEVA 9 1") && !m.orden("6 NUEVA 3 0")); b.c[5].cruda = crudoOhm(107.79f); correr(3000); OK(m.hay() == 0b111111); CERCA(m.p[5].valor, 20, 0.1);
  char tx[900]; m.texto(tx, sizeof tx); OK(strstr(tx, "6: Temperatura n.º 777") && strstr(tx, "7: sin tarjeta")); printf("%s", tx);
  // ---- por la cadena: Cerebro + Sense 8 + 2 de relés ----
  Sim s(4); Caps cer{9, 8, 12, VERSION, 4}, sen{11, 0, 8, VERSION, 8}, rl{10, 16, 8, VERSION, 0};
  s.energia(0, true, true, cer); s.energia(1, true, true, sen); s.energia(2, true, true, rl); s.energia(3, true, true, rl);
  auto cad = [&](int ms) { for (int i = 0; i < ms; i++) { m.valores(s.n[1]->ana); s.n[1]->anaModo = m.hay(); s.n[1]->fallas = m.fallas() << 8; s.paso(); } };
  cad(6000); Enlace& e = *s.n[0]->e; OK(e.total() == 4 && e.totalSalidas() == 40 && e.totalEntradas() == 36);
  aprack::PlcRack plc(&e); OK(plc.cargar("LD A5 < 7.5\nAND I13\nOUT Q9\nLD A10 > 1\nOUT Q40")); plc.modo(true);
  s.n[1]->ent = 1; for (int i = 0; i < 1500; i++) { cad(1); plc.paso(s.ahora); }
  OK(e.modulo(3)->sal == 1); OK(e.modulo(4)->sal == 0x8000);                                  // Q9 = relé 1 del primer módulo; Q40 = relé 16 del segundo
  proceso::Proceso pr; OK(pr.configurar("1 Horno|°C|0|150|5|120|8") && pr.configurar("2 Nivel|%|0|100|10|90|5") && !pr.configurar("3 X|%|0|100|10|90|0") && !pr.configurar("3 X|%|0|100|10|90|200"));
  pr.segundo(e, 1); CERCA(pr.pt[0].valor, 0, 0.1); OK(pr.pt[1].valido); CERCA(pr.pt[1].valor, 50, 0.1);
  b.c[3].cruda = crudoOhm(138.51f); correr(500); cad(500); pr.segundo(e, 2); CERCA(pr.pt[0].valor, 100, 0.2);
  b.c[3].cruda = 8000000; correr(500); cad(500); pr.segundo(e, 3); OK(pr.pt[0].roto && !pr.pt[0].valido); bool av = false; for (int i = 0; i < pr.nAl; i++) av |= pr.al[i].activa && pr.al[i].que == proceso::CABLE_ROTO; OK(av);
  char js[4096]; aprack::json(js, sizeof js, e, "x", "y", 1, &plc); OK(strstr(js, "\"tp\":11") && strstr(js, "\"tp\":10"));
  aprack::json(js, sizeof js, *s.n[1]->e, "x", "y", 1); OK(strstr(js, "AP Sense 8")); aprack::json(js, sizeof js, *s.n[2]->e, "x", "y", 1); OK(strstr(js, "AP Relé 16"));
  printf("AP Sense 8: %d comprobaciones, %d fallas\n", pruebas, fallas); return fallas ? 1 : 0;
}
