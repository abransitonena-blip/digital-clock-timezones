// Maestro Modbus RTU (maestro.h) y unión con el PLC (campo.h): equipos simulados, errores de línea, alarmas y permiso del programa.
#include <cstdio>
#include <map>
#include <memory>
#include <string>
#include <vector>
#include "sim_link.h"
#include "../APRack/ap_rack.h"
#include "../APRack/campo.h"
static int fallas = 0, pruebas = 0;
#define OK(c) do { pruebas++; if (!(c)) { fallas++; printf("  FALLA línea %d: %s\n", __LINE__, #c); } } while (0)

struct Linea : maestro::Hilo {                              // varios esclavos en el mismo par de hilos
  std::map<int, std::map<int, uint16_t>> eq; std::map<int, int> pedidas; int danar = 0, callar = 0; bool ajena = false; std::vector<uint8_t> cola; uint32_t tarde = 20, sale = 0, ahora = 0; std::vector<std::vector<uint8_t>> tramas;
  void enviar(const uint8_t* d, uint8_t n) override {
    tramas.emplace_back(d, d + n); cola.clear(); OK(n == 8 && mbCrc(d, 6) == (d[6] | d[7] << 8)); pedidas[d[0]]++;
    if (!eq.count(d[0])) return;
    if (callar) { callar--; return; }
    int reg = d[2] << 8 | d[3], v = d[4] << 8 | d[5]; auto& r = eq[d[0]]; std::vector<uint8_t> o{d[0], d[1]};
    bool hay = d[1] == 6 ? r.count(reg) : r.count(reg) && r.count(reg + v - 1);
    if (!hay) { o[1] |= 0x80; o.push_back(2); } else if (d[1] == 6) { r[reg] = (uint16_t)v; o.assign(d, d + 6); } else { o.push_back((uint8_t)(v * 2)); for (int i = 0; i < v; i++) { o.push_back(r[reg + i] >> 8); o.push_back(r[reg + i] & 255); } }
    uint16_t c = mbCrc(o.data(), (uint16_t)o.size()); o.push_back(c & 255); o.push_back(c >> 8); if (danar) { danar--; o[2] ^= 0x10; } if (ajena) { ajena = false; o[0]++; c = mbCrc(o.data(), (uint16_t)(o.size() - 2)); o[o.size() - 2] = c & 255; o[o.size() - 1] = c >> 8; }
    cola = o; sale = ahora + tarde;
  }
};
int main() {
  Sim s(1); s.energia(0, true, true, Caps{9, 8, 12, VERSION, 4}); s.n[0]->anaModo = 1; s.n[0]->ana[0] = 12000; s.correr(6000);
  aplink::Enlace& e = *s.n[0]->e; aprack::PlcRack plc(&e); proceso::Proceso pr; campo::Campo c(&plc, &pr); Linea l; c.mb.h = &l; c.esMaestro = true; uint32_t t = s.ahora;
  auto corre = [&](uint32_t ms) { while (ms--) { t++; l.ahora = t; if (!l.cola.empty() && t >= l.sale) { for (uint8_t b : l.cola) c.mb.recibir(b); l.cola.clear(); } c.paso(t); plc.paso(t); if (t % 1000 == 0) { pr.segundo(e, t / 1000); c.segundo(t / 1000); } } };
  // ---- órdenes ----
  for (const char* m : {"MB 0 1|3|0|U16|1|0|1", "MB 17 1|3|0|U16|1|0|1", "MB 1 0|3|0|U16|1|0|1", "MB 1 248|3|0|U16|1|0|1", "MB 1 1|5|0|U16|1|0|1", "MB 1 1|3|65536|U16|1|0|1", "MB 1 1|3|0|X|1|0|1", "MB 1 1|3|0|U16|1|0", "MB 1 1|3|0|U16|1|0|0", "MB 1 1|3|0|U16|1|0|1|2", "MB 1 1|6|0|Q1|0|1|1", "MB 1 1|6|0|M129|0|1|1", "MB 1 1|6|0|P5|0|1|1", "MB 1 1|6|0|M1|-1|1|1", "MB 1 1|6|0|M1|0|70000|1",
    "PID 5 1|1|1|0|1|0", "PID 1 R17|1|1|0|1|0", "PID 1 5|x|1|0|1|0", "PID 1 5|1|0|0|1|0", "PID 1 5|1|1|0|1|M129", "PID 1 5|1|1|0|1|0|50|50", "PID 1 5|1|1|0|1|0|1", "PID 1 5|1|1|0|1|0|0|100|1", "PID 1 AUTO", "PID 1", "MB", "XX"}) OK(!c.orden(m));
  // ---- lecturas: un variador (dirección 1) y un medidor con flotantes (dirección 7) ----
  l.eq[1] = {{99, 0}, {100, 0}, {109, 0}, {110, 8192}}; float f = 231.5f; uint32_t u; memcpy(&u, &f, 4); l.eq[7] = {{0, (uint16_t)(u >> 16)}, {1, (uint16_t)u}, {6, 0xFFFF}, {7, 0xFF38}};
  OK(c.orden("MB 1 1|6|99|M5|1150|1151|1") && c.orden("MB 2 1|6|100|P1|0|16384|1") && c.orden("MB 3 1|3|110|U16|0.00366211|0|0.5") && c.orden("MB 4 7|4|0|F32|1|0|1") && c.orden("MB 5 7|3|6|S32|0.1|0|1"));
  OK(plc.cargar("LD S3\nOUT M5\nLD A204 > 200\nAND S54\nOUT Q1\nLD S8\nOUT Q2") && c.orden("PID 1 50|1|20|0|10|M5") && pr.configurar("1 Presión|bar|0|10|1|9"));
  corre(3000); OK(l.eq[1][99] == 1150 && l.eq[1][100] == 0);                                        // en STOP: apagado y velocidad 0
  OK(fabsf(plc.valor('A', 203) - 30) < 0.01f && fabsf(plc.valor('A', 204) - 231.5f) < 0.01f && fabsf(plc.valor('A', 205) + 20) < 0.01f && !plc.leerBit('S', 8));
  plc.modo(true); corre(3000); OK(l.eq[1][99] == 1151 && l.eq[1][100] > 0 && plc.leerBit('Q', 1) && !plc.leerBit('Q', 2)); OK(plc.leerBit('S', 41) && fabsf(plc.valor('A', 221) / 100 * 16384 - l.eq[1][100]) < 200);
  // ---- línea con problemas ----
  int ma = (int)c.mb.malas; l.danar = 2; corre(3000); OK((int)c.mb.malas - ma == 2 && !c.mb.algunMalo());         // dos tramas dañadas: se recupera solo
  l.ajena = true; corre(2500); OK(!c.mb.algunMalo());                                                          // contesta otro equipo: no se toma como buena
  auto med = l.eq[7]; l.eq.erase(7); corre(9000); OK(plc.leerBit('S', 8) && plc.leerBit('Q', 2) && !plc.leerBit('Q', 1) && isnan(plc.valor('A', 204)) && !plc.leerBit('S', 54) && plc.leerBit('S', 53));
  char tx[64]; pr.texto(pr.al[pr.orden(0)], tx, sizeof tx); OK(pr.activas() == 1 && !strcmp(tx, "Equipo Modbus 7 sin respuesta"));
  int a1 = l.pedidas[1]; corre(10000); OK(l.pedidas[1] - a1 > 25);                                              // el que falta no frena al variador
  l.eq[7] = med; corre(8000); OK(!plc.leerBit('S', 8) && plc.leerBit('Q', 1) && pr.activas() == 0);
  OK(c.orden("MB 6 1|3|500|U16|1|0|1")); corre(2000); OK(c.mb.p[5].exc == 2 && plc.leerBit('S', 8)); OK(c.orden("MB 6 -")); corre(100); OK(!plc.leerBit('S', 8));     // registro que no existe
  // ---- el programa y la medida mandan ----
  s.n[0]->ana[0] = 3600; e.ponerAnalogicas(s.n[0]->ana, 4, 1); e.tick(); s.correr(200); corre(1500); OK(!plc.leerBit('S', 41) && l.eq[1][100] == 0);                                        // 3.6 mA: falla (NE 43)
  s.n[0]->ana[0] = 21500; s.correr(200); corre(1500); OK(pr.pt[0].pasada && l.eq[1][100] == 0); pr.texto(pr.al[pr.orden(0)], tx, sizeof tx); OK(!strcmp(tx, "Presión: falla del transmisor"));
  s.n[0]->ana[0] = 20500; s.correr(200); corre(1500); OK(pr.pt[0].valido && !pr.pt[0].pasada);                    // 20.5 mA todavía es medida
  s.n[0]->ana[0] = 12000; s.correr(200); corre(1500); OK(plc.leerBit('S', 41)); plc.modo(false); corre(1500); OK(l.eq[1][99] == 1150 && l.eq[1][100] == 0);
  // ---- textos y JSON ----
  char b[96]; c.texto(0, b, sizeof b); OK(!strcmp(b, "1 50|1|20|0|10|M5|0|100")); OK(c.orden((std::string("PID ") + b).c_str()));
  static char j[6144]; size_t n = aprack::json(j, sizeof j, e, "x", "y", 1, &plc); OK(n < sizeof j - 1 && strstr(j, "\"pid\":[{\"k\":1") && strstr(j, "\"mb\":[{\"k\":1") && j[n - 1] == '}'); if (getenv("JSON")) puts(j);
  char chico[60]; OK(c.json(chico, sizeof chico) < sizeof chico);
  // ---- retardo y zona por tipo de señal ----
  OK(pr.pt[0].seg == 15 && pr.pt[0].zona == 2 && pr.configurar("2 T|°C|0|1|0|1") && pr.pt[1].seg == 60 && pr.pt[1].zona == 1 && pr.configurar("2 T|%|0|1|0|1") && pr.pt[1].seg == 3 && pr.configurar("2 T|%|0|1|0|1||N") && pr.pt[1].seg == 60 && pr.pt[1].zona == 5 && pr.configurar("2 T|°C|0|1|0|1|2|5,0.5") && pr.pt[1].seg == 5 && pr.pt[1].zona == 0.5f && pr.pt[1].canal == 2);
  for (const char* m : {"2 T|%|0|1|0|1|2|Z", "2 T|%|0|1|0|1|2|0,1", "2 T|%|0|1|0|1|2|5", "2 T|%|0|1|0|1|2|5,30"}) OK(!pr.configurar(m));
  if (fallas) { printf("Maestro Modbus y lazos: %d de %d fallaron\n", fallas, pruebas); return 1; }
  printf("Maestro Modbus y lazos: todo bien (%d comprobaciones)\n", pruebas); return 0;
}
