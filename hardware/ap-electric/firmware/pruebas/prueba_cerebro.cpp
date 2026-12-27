// Prueba en PC del PLC de dos piezas: fusible electrónico del PLC Fuerza, puntos, alarmas, tendencias y pantalla del PLC Cerebro.
// Con un argumento (carpeta) guarda cada página de la pantalla como PPM. Los datos de las imágenes son de una simulación.
#include <cstdio>
#include <string>
#include <vector>
#include "sim_link.h"
#include "../APRack/pantalla.h"
static int pruebas = 0, fallas = 0;
#define OK(c) do { pruebas++; if (!(c)) { fallas++; printf("  FALLA línea %d: %s\n", __LINE__, #c); } } while (0)
using fuerza::Fusible;

static uint32_t hastaDisparo(uint16_t mA, uint16_t limite, uint32_t max) {           // ms hasta cortar la salida 1
  Fusible f; f.ponerLimite(1, limite); uint16_t a[8] = {mA};
  for (uint32_t t = 0; t < max; t += 80) if (!(f.paso(t, 80, 1, a, 0, 40, true) & 1)) return t;
  return max;
}
static void pagina(const pantalla::Vista& v, const pantalla::Datos& d, const std::string& ruta) {
  std::vector<uint16_t> todo;
  for (int y = 0; y < 240; y += pantalla::FRANJA) { std::vector<uint16_t> f(320 * pantalla::FRANJA, 0xF81F); pantalla::Lienzo l{f.data(), y, pantalla::FRANJA}; v.dibujar(l, d); todo.insert(todo.end(), f.begin(), f.end()); }
  // dibujar por franjas debe dar exactamente lo mismo que de una vez
  std::vector<uint16_t> g(320 * 240, 0xF81F); pantalla::Lienzo l{g.data(), 0, 240}; v.dibujar(l, d); OK(g == todo);
  int magenta = 0; for (auto p : g) magenta += p == 0xF81F; OK(magenta == 0);
  if (ruta.empty()) return;
  FILE* o = fopen(ruta.c_str(), "wb"); if (!o) return; fprintf(o, "P6 320 240 255\n");
  for (auto p : todo) { int r = p >> 11, q = p >> 5 & 63, b = p & 31; uint8_t c[3] = {(uint8_t)(r * 255 / 31), (uint8_t)(q * 255 / 63), (uint8_t)(b * 255 / 31)}; fwrite(c, 1, 3, o); }
  fclose(o);
}

int main(int argc, char** argv) {
  std::string dir = argc > 1 ? std::string(argv[1]) + "/" : "";
  // ---- medición ----
  uint16_t mA; OK(!fuerza::aCorriente(18462, &mA) && mA >= 8990 && mA <= 9010);       // 9 A / 3900 x 1 kΩ = 2.308 V
  OK(!fuerza::aCorriente(-5, &mA) && mA == 0); OK(fuerza::aCorriente(26400, &mA));
  OK(fuerza::aGrados(0x19, 0x00) == 25.0f && fuerza::aGrados(0x4B, 0x80) == 75.5f && fuerza::aGrados(0xF6, 0x00) == -10.0f);
  // ---- curva del fusible ----
  OK(hastaDisparo(9000, 9000, 600000) == 600000);                                      // al límite no dispara nunca
  uint32_t t12 = hastaDisparo(10800, 9000, 60000), t15 = hastaDisparo(6000, 4000, 60000), t3 = hastaDisparo(12000, 4000, 60000);
  OK(t12 > 11000 && t12 < 18000); OK(t15 > 5000 && t15 < 8500); OK(t3 > 800 && t3 < 1800); OK(t3 < t15 && t15 < t12);
  printf("  Fusible: 1.2 x el límite corta en %.1f s, 1.5 x en %.1f s, 3 x en %.1f s\n", t12 / 1000.0, t15 / 1000.0, t3 / 1000.0);
  { Fusible f; uint16_t a[8] = {12800}; uint32_t t = 0;                                // tope de la medición: 200 ms aguanta (arranque), 400 ms no
    for (; t < 200; t += 50) OK(f.paso(t, 50, 1, a, 1, 40, true) == 1);
    a[0] = 2000; OK(f.paso(t, 50, 1, a, 0, 40, true) == 1); t += 50;
    a[0] = 12800; for (int i = 0; i < 8; i++, t += 50) f.paso(t, 50, 1, a, 1, 40, true);
    OK(f.disparos == 1); a[0] = 0;
    for (int i = 0; i < 400; i++, t += 50) f.paso(t, 50, 1, a, 0, 40, true);
    OK(f.disparos == 1);                                                               // retenido mientras la sigan pidiendo
    for (int i = 0; i < 4; i++, t += 50) f.paso(t, 50, 0, a, 0, 40, true);
    OK(f.disparos == 0 && f.paso(t, 50, 1, a, 0, 40, true) == 1); }
  { Fusible f; uint16_t a[8] = {12800}; for (uint32_t t = 0; t < 500; t += 50) f.paso(t, 50, 1, a, 1, 40, true); a[0] = 0;
    for (uint32_t t = 500; t < 3000; t += 50) f.paso(t, 50, 0, a, 0, 40, true);
    OK(f.disparos == 1); }                                                             // antes de 5 s no se rearma
  { Fusible f; uint16_t a[8] = {6000, 6000, 6000, 6000, 6000, 7000, 6000, 6000}; bool uno = false;   // 49 A: corta solo la que más consume
    for (uint32_t t = 0; t < 30000 && !f.disparos; t += 80) { f.paso(t, 80, 0xFF, a, 0, 40, true); uno = true; }
    OK(uno && f.disparos == (1 << 5) && f.totalAlto); }
  { Fusible f; uint16_t a[8] = {5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000}; for (uint32_t t = 0; t < 600000; t += 200) f.paso(t, 200, 0xFF, a, 0, 60, true); OK(f.disparos == 0); }   // 40 A: aguanta
  { Fusible f; uint16_t a[8] = {3000}; OK(f.paso(0, 80, 3, a, 0, 76, true) == 3 && f.avisoTemp && !f.corteTemp); OK(f.paso(80, 80, 3, a, 0, 91, true) == 0 && f.disparos == 3 && f.corteTemp);
    f.paso(9000, 80, 0, a, 0, 85, true); OK(f.disparos == 3); f.paso(9080, 80, 0, a, 0, 70, true); OK(f.disparos == 0); }
  { Fusible f; uint16_t a[8] = {6000}; uint32_t t = 0; for (; t < 60000 && !f.disparos; t += 80) f.paso(t, 80, 1, a, 0, 0, false); OK(f.disparos == 1); }     // sin sensores de temperatura: la mitad del límite
  { Fusible f; OK(!f.ponerLimite(1, 9500) && !f.ponerLimite(0, 3000) && !f.ponerLimite(9, 3000) && f.ponerLimite(8, 500)); }

  // ---- puntos ----
  static proceso::Proceso pr;
  OK(pr.configurar("1 Presión|bar|0|10|2|8") && pr.pt[0].usado && !strcmp(pr.pt[0].unidad, "bar"));
  OK(pr.configurar("2 Nivel|%|0|100|20|90")); OK(pr.configurar("3 Horno|°C|0|250|150|200")); OK(pr.configurar("4 X|m|0|1|0.2|0.8") && pr.configurar("4 -") && !pr.pt[3].usado);
  for (const char* m : {"", "0 A|b|0|1|0|1", "5 A|b|0|1|0|1", "1 A|b|0|1|0", "1 A|b|0|1|0|1|0", "1 A|b|0|1|0|1|129", "1 A|b|0|1|0|1|x", "1 A|b|0|1|0|1|2|3", "1 |b|0|1|0|1", "1 A|b|1|1|0|1", "1 A|b|0|1|1|0", "1 A|b|0|x|0|1", "1 Un nombre demasiado largo|b|0|1|0|1", "1 A\"|b|0|1|0|1", "1 A|b|nan|1|0|1"}) OK(!pr.configurar(m));
  OK(!strcmp(pr.pt[0].nombre, "Presión"));
  OK(pr.pt[0].canal == 0 && pr.configurar("4 Tolva|kg|0|50|0|45|13") && pr.pt[3].canal == 13 && pr.configurar("4 -") && !pr.pt[3].usado);     // séptimo dato: canal

  // ---- cadena: Cerebro + dos PLC Fuerza ----
  Sim s(3);
  s.energia(0, true, true, Caps{9, 8, 12, VERSION, 4}); s.energia(1, true, true, Caps{8, 8, 8, VERSION, 8}); s.energia(2, true, true, Caps{8, 8, 8, VERSION, 8});
  s.n[0]->anaModo = 1; s.n[0]->ana[0] = 12000; s.n[0]->ana[1] = 5500; s.n[0]->ana[2] = 7000; s.n[0]->vin = 24100;    // 12 mA = 5 bar; 5.5 V = 55 %; 7 V = 175 °C
  s.n[1]->vin = 23900; s.n[2]->vin = 23800; s.n[1]->anaModo = 48; s.n[2]->anaModo = 41;
  const uint16_t i1[8] = {5200, 0, 7600, 3100, 0, 1800, 0, 4400}; memcpy(s.n[1]->ana, i1, sizeof i1); s.n[2]->ana[0] = 2500;
  s.correr(6000);
  Enlace& e = *s.n[0]->e; OK(e.rol() == Rol::CABEZA && e.total() == 3 && e.totalAnalogicas() == 20);
  e.mandar(1, 0x25); e.mandar(2, 0xAD); e.mandar(3, 1); s.n[0]->ent = 0x0A3; s.correr(500); s.n[0]->e->aplicadas(0x25); s.n[1]->e->aplicadas(0xAD); s.n[2]->e->aplicadas(1); s.correr(300);
  uint32_t T = 36000;
  pr.segundo(e, T); OK(fabsf(pr.pt[0].valor - 5.0f) < 0.01f && fabsf(pr.pt[1].valor - 55.0f) < 0.01f && fabsf(pr.pt[2].valor - 175.0f) < 0.05f && !pr.pt[3].valido && pr.nAl == 0);
  OK(fabsf(pr.totalFuerza - 24.6f) < 0.01f);
  aprack::PlcRack plc; plc.e = &e; OK(plc.cargar("LD I1\nOUT Q1")); plc.modo(true);
  // 70 minutos con un proceso que se mueve
  for (int i = 0; i < 4200; i++) {
    s.n[0]->ana[0] = (uint16_t)(12000 + 1900 * sin(i / 90.0) + 500 * sin(i / 11.0)); s.n[0]->ana[1] = (uint16_t)(5500 + 1500 * sin(i / 400.0)); s.n[0]->ana[2] = (uint16_t)(7000 + 350 * sin(i / 140.0));
    s.n[1]->ana[2] = (uint16_t)(7000 + 700 * sin(i / 60.0));
    s.correr(60); pr.segundo(e, ++T);
  }
  OK(pr.nCorta == 240 && pr.nLarga == 240 && pr.nAl == 0);
  OK(fabsf(pr.muestra(0, false, 239) - pr.pt[0].valor) < 0.3f);
  pantalla::Datos d{&e, &plc, &pr, "10:42", "APElectric-3F2A10", "192.168.1.40", "3F2A10"}; pantalla::Vista v;
  pagina(v, d, dir.empty() ? "" : dir + "general.ppm");
  v.pag = pantalla::TENDENCIA; pagina(v, d, dir.empty() ? "" : dir + "tendencia.ppm"); v.larga = true; v.serie = 4; pagina(v, d, dir.empty() ? "" : dir + "tendencia_fuerza.ppm");
  v.pag = pantalla::FUERZA; pagina(v, d, dir.empty() ? "" : dir + "fuerza.ppm"); v.pag = pantalla::RED; pagina(v, d, dir.empty() ? "" : dir + "red.ppm");
  v.pag = pantalla::ALARMAS; pagina(v, d, "");
  // ---- alarmas ----
  s.n[0]->ana[1] = 9400; for (int i = 0; i < 2; i++) { s.correr(60); pr.segundo(e, ++T); } OK(pr.nAl == 0);      // menos de 3 s no avisa
  for (int i = 0; i < 2; i++) { s.correr(60); pr.segundo(e, ++T); } OK(pr.activas() == 1 && pr.al[0].que == proceso::NIVEL_ALTO && pr.sinVer() == 1);
  s.n[0]->ana[1] = 8950; s.correr(60); pr.segundo(e, ++T); OK(pr.activas() == 1);                              // dentro del límite pero sin salir del 1 % de margen
  s.n[0]->ana[1] = 5000; s.correr(60); pr.segundo(e, ++T); OK(pr.activas() == 0 && pr.nAl == 1);               // se quitó sola: sigue hasta reconocerla
  s.n[0]->ana[1] = 9400; for (int i = 0; i < 4; i++) { s.correr(60); pr.segundo(e, ++T); } OK(pr.nAl == 1 && pr.activas() == 1);
  pr.reconocer(); OK(pr.nAl == 1 && pr.sinVer() == 0);
  s.n[0]->ana[0] = 500; s.n[1]->fallas = (1 << 10) | 16; s.n[1]->ana[2] = 0; s.correr(300); pr.segundo(e, ++T); pr.segundo(e, ++T);
  OK(pr.pt[0].roto && !pr.pt[0].valido && pr.activas() == 3 && pr.activas(1) == 1);
  char tx[64]; pr.texto(pr.al[pr.orden(0)], tx, sizeof tx); OK(!strcmp(tx, "Módulo 2: salida 3 cortada"));
  v = pantalla::Vista(); pagina(v, d, dir.empty() ? "" : dir + "general_alarma.ppm"); v.pag = pantalla::ALARMAS; pagina(v, d, dir.empty() ? "" : dir + "alarmas.ppm"); v.pag = pantalla::FUERZA; pagina(v, d, dir.empty() ? "" : dir + "fuerza_corte.ppm");
  s.energia(2, false); for (int i = 0; i < 40 && pr.activas(1) < 2; i++) { s.correr(60); pr.segundo(e, ++T); } OK(pr.activas(1) == 2);       // el módulo 3 se quedó sin energía
  s.correr(4000); pr.segundo(e, ++T); OK(e.total() == 2 && pr.activas(1) == 2);                               // ya salió de la cadena: el aviso sigue activo
  s.energia(2, true, true, Caps{8, 8, 8, VERSION, 8}); for (int i = 0; i < 100 && e.total() < 3; i++) s.correr(100); s.correr(500); pr.segundo(e, ++T); OK(e.total() == 3 && pr.activas(1) == 1);   // regresó: se quita
  { proceso::Proceso q; for (int i = 0; i < 20; i++) q.poner(proceso::DISPARO, (uint8_t)(i + 1), 1, i < 16 ? 2 : 1, true, i); OK(q.nAl == 16 && q.activas(1) == 4); q.poner(proceso::DISPARO, 99, 1, 3, true, 50); OK(q.nAl == 16 && q.activas(3) == 0); }
  // ---- toques ----
  v = pantalla::Vista(); OK(!v.tocar(100, 100, d) && v.pag == pantalla::TENDENCIA && v.serie == 1); v.tocar(290, 40, d); OK(v.larga); v.tocar(230, 40, d); OK(v.serie == 4);
  v.tocar(150, 220, d); OK(v.pag == pantalla::FUERZA); v.tocar(230, 220, d); OK(v.pag == pantalla::ALARMAS && v.tocar(250, 190, d) && !v.tocar(20, 190, d)); v.tocar(319, 239, d); OK(v.pag == pantalla::RED); v.tocar(230, 10, d); OK(v.pag == pantalla::ALARMAS);
  { proceso::Proceso z; pantalla::Datos w = d; w.pr = &z; w.plc = nullptr; for (int p = 0; p < 5; p++) { v.pag = (pantalla::Pagina)p; pagina(v, w, ""); } }           // recién encendido, sin nada configurado
  if (fallas) { printf("PLC Cerebro y Fuerza: %d de %d comprobaciones fallaron\n", fallas, pruebas); return 1; }
  printf("PLC Cerebro y Fuerza: todo bien (%d comprobaciones)\n", pruebas); return 0;
}
