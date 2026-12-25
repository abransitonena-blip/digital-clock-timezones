// AP Laboratorio: PLC Cerebro + hasta dos PLC Fuerza con el MISMO programa de las placas (firmware/APRack/*.h) y un modelo simple de lo de afuera:
// fuente, cable, cargas, calor y cinco procesos. Corre en el navegador (construir.sh) y en la PC (con -DPC hace las mismas pruebas).
// Lo que es real: AP LINK, AP LÓGICA, fusible electrónico, alarmas, tendencias y pantalla. Lo que es modelo: todo lo eléctrico y los procesos. Nada de esto es una medición.
#include <cstdio>
#include <string>
#include <cmath>
#include "../firmware/pruebas/sim_link.h"
#include "../firmware/APRack/ap_rack.h"
#include "../firmware/APRack/pantalla.h"

enum { RES, MOTOR };
struct Carga { const char* n; float a; int tipo; };
struct Escena {
  const char *nombre, *param, *falla; int chFalla; uint16_t entradas; float p0; int modoAna;
  const char* ent[12]; Carga q[16]; const char* pt; const char* fu; const char* prog;
};
static const Escena ESC[] = {
 {"Cisterna y bomba", "Consumo de agua", "Bomba atascada", 0, 0b101, 30, 1,
  {"Paro (suelto = 1)", "Libre", "Cisterna con agua"}, {{"Bomba", 6, MOTOR}, {"Válvula", 1.2f, RES}, {"Torreta", .3f, RES}},
  "1 Nivel tanque|%|0|100|20|95", "1 7000",
  "// Llena el tanque entre 30 y 85 %\n// 4 mA = 0 %, 20 mA = 100 %\nLD A1 < 8.8\nOR M1\nAND A1 < 17.6\nAND A1 > 3.6      // cable del sensor sano\nAND I1            // paro\nAND I3            // hay agua en la cisterna\nOUT M1\n// Abre la válvula y 1 s después arranca la bomba\nLD M1\nOUT Q10\nTON T1 1000\nLD T1\nOUT Q9\n// Torreta: falta agua o hay falla\nLDN I3\nOR S5\nOUT Q11"},
 {"Cuarto frío", "Calor exterior", "Compresor atascado", 0, 0b001, 50, 0,
  {"Paro (suelto = 1)", "Puerta abierta"}, {{"Contactor compresor", .4f, RES}, {"Ventilador", 3, MOTOR}, {"Aviso puerta", .3f, RES}},
  "1 Cuarto frío|°C|-10|40|0|8", "1 2000",
  "// Mantiene de 2 a 5 °C (0 V = -10 °C, 10 V = 40 °C)\nLD A1 > 3.0\nOR M1\nAND A1 > 2.4\nAND I1\nOUT M1\n// El compresor descansa 30 s antes de volver a arrancar\nLDN Q9\nTON T1 30000\nLD M1\nLD T1\nOR Q9\nANB\nOUT Q9\nLD M1\nOUT Q10\n// Puerta abierta más de 60 s\nLD I2\nTON T2 60000\nLD T2\nOUT Q11"},
 {"Banda y conteo", "Piezas por minuto", "Banda atascada", 0, 0b011, 50, 0,
  {"Paro (suelto = 1)", "Marcha", "Sensor de pieza"}, {{"Motor de banda", 5, MOTOR}, {"Pistón de caja", 1.5f, RES}, {"Torreta", .3f, RES}},
  "1 Ritmo|pz/min|0|100|0|80", "1 6000",
  "// Cuenta 10 piezas, para la banda y empuja la caja\nLDP I3\nCTU C1 10\nLD C1\nTP T1 1500\nLD T1\nOUT Q10\nLDP T1\nCTU C2 9999      // cajas hechas\nLDF T1\nRST C1\nLD I1\nAND I2\nANDN T1\nOUT Q9\nLD S5\nOUT Q11"},
 {"Riego por zonas", "Sol y viento", "Bomba atascada", 3, 0b001, 40, 1,
  {"Paro (suelto = 1)", "Libre", "Está lloviendo"}, {{"Zona 1", .5f, RES}, {"Zona 2", .5f, RES}, {"Zona 3", .5f, RES}, {"Bomba", 6, MOTOR}},
  "1 Humedad suelo|%|0|100|20|80", "4 7000",
  "// Riega si la humedad baja de 35 % y no llueve\nLD A1 < 9.6\nAND A1 > 3.6\nANDN I3\nAND I1\nSET M1\n// Tres zonas, 20 s cada una\nLD M1\nTON T1 20000\nLD T1\nTON T2 20000\nLD T2\nTON T3 20000\nLD M1\nANDN T1\nOUT Q9\nLD T1\nANDN T2\nOUT Q10\nLD T2\nANDN T3\nOUT Q11\nLD M1\nANDN T3\nOUT Q12\nLD T3\nOR I3\nORN I1\nOR S5\nRST M1"},
 {"Achique de lancha", "Entrada de agua", "Bomba 1 atascada", 0, 0b001, 30, 0,
  {"Automático"}, {{"Bomba 1", 5, MOTOR}, {"Bomba 2", 5, MOTOR}, {"Sirena", .5f, RES}},
  "1 Agua sentina|cm|0|60|0|40", "1 6000",
  "// Bomba 1: arranca a 20 cm y para a 5 cm (10 V = 60 cm)\nLD A1 > 3.33\nOR M1\nAND A1 > 0.83\nAND I1\nOUT M1\nLD M1\nOUT Q9\n// Bomba 2: ayuda desde 35 cm\nLD A1 > 5.83\nOR M2\nAND A1 > 0.83\nAND I1\nOUT M2\nLD M2\nOUT Q10\n// Sirena a 45 cm\nLD A1 > 7.5\nOUT Q11"},
 {"Banco libre", "Sin uso", "Salida 1 sobrecargada", 0, 0, 0, 0,
  {}, {{"Carga 1", 5, RES}, {"Carga 2", 5, RES}, {"Carga 3", 5, RES}, {"Carga 4", 5, RES}, {"Carga 5", 5, RES}, {"Carga 6", 5, RES}, {"Carga 7", 5, RES}, {"Carga 8", 5, RES}},
  "", "1 6000", "// Escribe aquí tu programa. Cada entrada enciende su salida:\nLD I1\nOUT Q9\nLD I2\nOUT Q10\nLD I3\nOUT Q11\nLD I4\nOUT Q12\nLD I5\nOUT Q13\nLD I6\nOUT Q14\nLD I7\nOUT Q15\nLD I8\nOUT Q16"}};
constexpr int N_ESC = sizeof ESC / sizeof *ESC;

struct Fza {                                   // lo que lleva dentro cada PLC Fuerza además de AP LINK
  fuerza::Fusible fus; uint16_t mA[8] = {}; uint8_t tope = 0, aplicadas = 0, permit = 0; float tCu = 30, v = 24, amp = 0; uint32_t desde[8] = {}, nace = 0, tFus = 0; bool viva = false;
  uint16_t lim[8] = {9000, 9000, 9000, 9000, 9000, 9000, 9000, 9000}; uint8_t estado[8] = {};     // estado de la carga: 0 normal, 1 sobrecarga, 2 corto, 3 suelta
};

struct Lab {
  Sim s; std::unique_ptr<aprack::PlcRack> plc; std::unique_ptr<proceso::Proceso> pr; pantalla::Vista vista; Fza f[2];
  int esc = 0, nF = 1; uint32_t nace0 = 0; std::string prog, pts[4]; bool correr = true; uint16_t segura = 0, botones = 0, sensores = 0; bool ultimoOk = true;
  bool red = true, dosF, roto = false, falla = false, tapado = false, ceroViva = false; float imax = 20, vFuente = 24, iFuente = 0, amb = 35, param = 30, metros = 3, mOhm = 3.28f; float x[4] = {}; uint32_t tSeg = 0, horaBase = 36000;
  bool energiaMod[3] = {true, true, true};
  char js[9000];

  explicit Lab(int e = 0, bool dos = false) : s(3), dosF(dos) { s.semilla = 12345; escena(e); }
  void escena(int e) {
    esc = e; const Escena& E = ESC[e]; for (int i = 0; i < 3; i++) apagar(i);
    prog = E.prog; correr = true; botones = E.entradas; sensores = 0; param = E.p0; roto = falla = tapado = false; red = true; vFuente = 24;
    for (auto& p : pts) p.clear(); if (*E.pt) pts[E.pt[0] - '1'] = E.pt;
    for (auto& a : f) a = Fza(); int k = atoi(E.fu); f[0].lim[k - 1] = (uint16_t)atoi(E.fu + 2);
    static const float X0[N_ESC] = {25, 12, 0, 38, 10, 0}; x[0] = X0[e]; x[1] = x[2] = x[3] = 0; for (int i = 0; i < 2; i++) { s.cable[i] = true; f[i].tCu = amb; }
    for (bool& b : energiaMod) b = true; vista = pantalla::Vista(); s.pPerder = s.pDanar = 0;
  }
  bool puesto(int i) const { return i < 2 || dosF; }
  void apagar(int i) { s.energia(i, false); if (i == 0) { plc.reset(); pr.reset(); ceroViva = false; } else { f[i - 1].viva = false; f[i - 1].aplicadas = 0; } }
  void encender(int i) {
    if (i == 0) {
      s.energia(0, true, true, Caps{9, 8, 12, VERSION, 4}); plc.reset(new aprack::PlcRack(s.n[0]->e.get())); pr.reset(new proceso::Proceso()); nace0 = s.ahora; tSeg = s.ahora;
      for (auto& p : pts) if (!p.empty()) pr->configurar(p.c_str());
      if (plc->cargar(prog.c_str()) && correr) plc->modo(true); s.n[0]->e->maskSegura(segura); ceroViva = true;
    } else {
      s.energia(i, true, true, Caps{8, 8, 8, VERSION, 8}); Fza& a = f[i - 1]; a.fus = fuerza::Fusible(); for (int k = 0; k < 8; k++) a.fus.ponerLimite(k + 1, a.lim[k]);
      a.nace = a.tFus = s.ahora; a.permit = a.aplicadas = 0; a.viva = true;
    }
  }
  bool con(int ch) const { const Fza& a = f[ch / 8]; return a.viva && (a.aplicadas >> (ch % 8) & 1) && a.v > 18 && a.estado[ch % 8] != 3 && a.estado[ch % 8] != 2; }
  bool gira(int ch) const { return con(ch) && !(falla && ESC[esc].chFalla == ch); }

  // ---- lo eléctrico: resistencias, límite de corriente de la fuente, caída en el cable y calor (cada 5 ms) ----
  float nominal(int m, int c) const {
    const Fza& a = f[m]; float in = ESC[esc].q[m * 8 + c].a; uint32_t t = s.ahora - a.desde[c];
    if (a.estado[c] == 3) return 0; if (a.estado[c] == 2) return 15; if (a.estado[c] == 1) return a.fus.limite[c] / 1000.0f * 1.5f;
    if (falla && ESC[esc].chFalla == m * 8 + c) return a.fus.limite[c] / 1000.0f * 1.7f;
    return in * (ESC[esc].q[m * 8 + c].tipo == MOTOR ? 1 + 4 * expf(-(float)t / 60.0f) : 1);
  }
  void electrico(float dt) {
    float vs = red ? 24 : 0, G[2] = {}, R = 2 * metros * mOhm / 1000, gt = 0.3f / 24;
    for (int m = 0; m < 2; m++) { if (!puesto(m + 1) || !energiaMod[m + 1]) continue; G[m] = 0.1f / 24; if (f[m].viva) for (int c = 0; c < 8; c++) if (f[m].aplicadas >> c & 1) G[m] += nominal(m, c) / 24; gt += G[m] / (1 + G[m] * R); }
    float tope = imax * 1.15f; iFuente = vs * gt; if (iFuente > tope) { vs = tope / gt; iFuente = tope; }
    vFuente += (vs - vFuente) * fminf(1, dt / 0.02f);                        // la fuente sostiene ~20 ms
    for (int m = 0; m < 2; m++) {
      Fza& a = f[m]; a.v = energiaMod[m + 1] && puesto(m + 1) ? vFuente / (1 + G[m] * R) : 0; a.amp = 0; a.tope = 0; float w = 0;
      for (int c = 0; c < 8; c++) { float i = a.viva && (a.aplicadas >> c & 1) ? nominal(m, c) * a.v / 24 : 0; a.amp += i; w += i * i * 0.026f; if (i > 12.6f) { a.tope |= 1 << c; i = 12.8f; } a.mA[c] = (uint16_t)(i * 1000); }
      a.tCu += (amb + w * (tapado ? 16.0f : 2.1f) - a.tCu) * dt / 240;       // 2.1 K/W: cálculo de tools/revisar_calor_fuerza.py; 240 s y «tapado» son supuestos
    }
    for (int i = 0; i < 3; i++) {
      float v = i ? f[i - 1].v : energiaMod[0] ? vFuente : 0; bool viva = i ? f[i - 1].viva : ceroViva;
      if (viva && v < (i ? 7.0f : 6.3f)) apagar(i); else if (!viva && puesto(i) && energiaMod[i] && v > 8.5f) encender(i); else if (viva && !puesto(i)) apagar(i);
    }
  }
  // ---- los procesos (cada 5 ms); x[0] es la medida ----
  void proceso_(float dt) {
    float k = param / 100; sensores = 0;
    switch (esc) {
      case 0: { bool agua = gira(0) && con(1) && (botones & 4); x[0] += dt * ((agua ? 1.0f : 0) - 0.8f * k * (x[0] > 0)); } break;
      case 1: { bool frio = gira(0) && gira(1); x[0] += dt * ((22 + 20 * k - x[0]) / ((botones & 2) ? 150 : 900) - (frio ? 0.07f : 0)); } break;
      case 2: { float vel = gira(0) ? (10 + 80 * k) / 60 : 0; x[1] += vel * dt; float fr = x[1] - floorf(x[1]); if (fr < 0.35f && x[1] > 0.4f) sensores = 4; x[0] += (vel * 60 - x[0]) * dt / 2; } break;
      case 3: { int z = gira(3) ? con(0) + con(1) + con(2) : 0; x[0] += dt * ((z ? 0.35f : 0) + ((botones & 4) ? 0.1f : 0) - 0.06f * k); } break;
      case 4: x[0] += dt * (1.2f * k - 0.5f * gira(0) - 0.5f * gira(1)); if (x[0] > 60) x[0] = 60; break;
    }
    if (x[0] < (esc == 1 ? -10 : 0)) x[0] = esc == 1 ? -10 : 0; if (esc != 1 && x[0] > 100) x[0] = 100;
  }
  uint16_t analogica() const {
    if (roto || esc == 5) return 0; float p = esc == 1 ? (x[0] + 10) / 50 : esc == 4 ? x[0] / 60 : x[0] / 100; p = fminf(1, fmaxf(0, p));
    return (uint16_t)(ESC[esc].modoAna ? 4000 + 16000 * p : 10000 * p);
  }
  uint16_t entradas() const { return (uint16_t)((botones | sensores) & 0xFFF); }

  void paso() {                                                              // 1 ms, en el mismo orden que loop() de APRack.ino
    s.ahora++; uint32_t t = s.ahora;
    if (t % 5 == 0) { electrico(0.005f); proceso_(0.005f); }
    size_t m = s.cola.size();
    for (size_t k = 0; k < m; k++) { Trafico q = s.cola.front(); s.cola.pop_front(); for (int j = 0; j < 3; j++) if (j != q.de && s.n[j]->e && s.mismoTramo(q.de, j)) for (uint8_t b : q.b) s.n[j]->e->recibir(b); }
    if (ceroViva) {
      Enlace& e = *s.n[0]->e; uint16_t v = (uint16_t)(vFuente * 1000), an[8] = {analogica()}; e.ponerLocales(entradas(), v < 9500 ? 2 : v > 31000 ? 4 : 0, v); e.ponerAnalogicas(an, 4, (uint8_t)ESC[esc].modoAna); e.tick();
      plc->paso(t); if (s.n[0]->e->salidas() != e.salAplicadas()) e.aplicadas(e.salidas());
      if (t - tSeg >= 1000) { tSeg += 1000; if (e.rol() == Rol::CABEZA) pr->segundo(e, horaBase + t / 1000); }
    }
    for (int i = 1; i < 3; i++) {
      Fza& a = f[i - 1]; if (!a.viva) continue; Enlace& e = *s.n[i]->e; uint16_t v = (uint16_t)(a.v * 1000);
      uint16_t fl = (uint16_t)((v < 20000 ? 2 : v > 30000 ? 4 : 0) | ((a.fus.avisoTemp || a.fus.corteTemp) ? 8 : 0) | (a.fus.disparos ? 16 : 0) | a.fus.disparos << 8);
      e.ponerLocales(0, fl, v); e.ponerAnalogicas(a.mA, 8, (uint8_t)a.tCu); e.tick();
      uint8_t ped = (uint8_t)e.salidas(), sal = 0;
      if (t - a.nace > 30) { if (t - a.tFus >= 25) { a.permit = a.fus.paso(t, t - a.tFus, ped, a.mA, a.tope, a.tCu, true); a.tFus = t; } sal = ped & a.permit; }
      for (int c = 0; c < 8; c++) if ((sal & ~a.aplicadas) >> c & 1) a.desde[c] = t;
      a.aplicadas = sal; e.aplicadas(sal);
    }
  }
  void ms(uint32_t n) { while (n--) paso(); }

  bool orden(const char* o) {
    if (!strncmp(o, "FU ", 3)) { int c, mA; if (sscanf(o + 3, "%d %d", &c, &mA) != 2 || c < 1 || c > 16 || !f[(c - 1) / 8].fus.ponerLimite((c - 1) % 8 + 1, mA)) return false; f[(c - 1) / 8].lim[(c - 1) % 8] = (uint16_t)mA; return true; }
    if (!strncmp(o, "S ", 2)) { long m = strtol(o + 2, nullptr, 0); if (m < 0 || m > 255) return false; segura = (uint16_t)m; if (ceroViva) s.n[0]->e->maskSegura(segura); return true; }
    if (!ceroViva) return false;
    if (!strncmp(o, "PT ", 3)) { int k = atoi(o + 3); if (!pr->configurar(o + 3)) return false; pts[k - 1] = o + 3; return true; }
    if (!strcmp(o, "AL")) { pr->reconocer(); return true; }
    bool ok = aprack::orden(*s.n[0]->e, o, &segura, plc.get());
    if (ok && !strncmp(o, "PLC ", 4)) { correr = plc->run; prog = plc->texto; }
    return ok;
  }
  const char* json() {
    static char api[7000]; std::string o = "{\"api\":"; if (ceroViva) { aprack::json(api, sizeof api, *s.n[0]->e, "lab", "SIMULADO", s.ahora / 1000, plc.get()); o += api; } else o += "null";
    char b[400]; auto p = [&](const char* fm, auto... a) { snprintf(b, sizeof b, fm, a...); o += b; };
    p(",\"t\":%u,\"vf\":%.2f,\"if\":%.2f,\"viva\":[%d,%d,%d],\"ent\":%u,\"ana\":%u,\"x\":[%.3f,%.3f],\"tramas\":%u,\"fz\":[", s.ahora, vFuente, iFuente, ceroViva, f[0].viva, f[1].viva, entradas(), analogica(), x[0], x[1], s.tramas);
    for (int m = 0; m < 2; m++) { Fza& a = f[m]; p("%s{\"v\":%.2f,\"a\":%.2f,\"tc\":%.1f,\"s\":%u,\"d\":%u,\"ct\":%d,\"m\":[", m ? "," : "", a.v, a.amp, a.tCu, a.aplicadas, a.fus.disparos, a.fus.corteTemp);
      for (int c = 0; c < 8; c++) p("%s%u", c ? "," : "", a.mA[c]); o += "],\"l\":["; for (int c = 0; c < 8; c++) p("%s%u", c ? "," : "", a.fus.limite[c]); o += "],\"q\":["; for (int c = 0; c < 8; c++) p("%s%.2f", c ? "," : "", a.fus.calor[c]); o += "]}"; }
    o += "],\"al\":["; if (pr) for (int k = 0; k < pr->nAl; k++) { const proceso::Alarma& a = pr->al[pr->orden(k)]; char t[64]; pr->texto(a, t, sizeof t); p("%s{\"x\":\"%s\",\"h\":\"%s\",\"p\":%d,\"on\":%d,\"v\":%d}", k ? "," : "", t, proceso::Proceso::accion(a), a.prio, a.activa, a.vista); }
    o += "]}"; static std::string r; r = o; return r.c_str();
  }
  bool tocar(int a, int b) { if (!ceroViva) return false; auto d = datos(); if (vista.tocar(a, b, d)) pr->reconocer(); return true; }
  pantalla::Datos datos() { pantalla::Datos d{s.n[0]->e.get(), plc.get(), pr.get(), "", "SIMULADO", "sin red", "LAB"}; uint32_t t = horaBase + s.ahora / 1000; snprintf(d.hora, sizeof d.hora, "%02u:%02u", (unsigned)(t / 3600 % 24), (unsigned)(t / 60 % 60)); return d; }
  void pintar(uint8_t* rgba) {
    static uint16_t px[320 * 240]; if (!ceroViva) memset(px, 0, sizeof px); else { pantalla::Lienzo l{px, 0, 240}; auto d = datos(); vista.dibujar(l, d); }
    for (int i = 0; i < 320 * 240; i++) { uint16_t c = px[i]; rgba[i * 4] = (c >> 11) * 255 / 31; rgba[i * 4 + 1] = (c >> 5 & 63) * 255 / 63; rgba[i * 4 + 2] = (c & 31) * 255 / 31; rgba[i * 4 + 3] = 255; }
  }
};

// ---- batería de pruebas: cada una arma su propio equipo desde cero ----
struct Prueba { const char* n; bool (*f)(char*, size_t); };
#define P(nombre) [](char* o, size_t n) -> bool
static bool alarma(Lab& l, uint8_t que) { for (int i = 0; i < l.pr->nAl; i++) if (l.pr->al[i].que == que && l.pr->al[i].activa) return true; return false; }
static const Prueba PR[] = {
 {"La cadena se arma sola", P() { Lab l(5, true); uint32_t t = 0; while (t < 10000 && !(l.ceroViva && l.s.n[0]->e->total() == 3)) { l.ms(10); t += 10; } snprintf(o, n, "3 módulos en %.1f s", t / 1000.0); return t < 6000; }},
 {"Cable de datos cortado: el Fuerza se apaga", P() { Lab l(5); l.botones = 1; l.ms(6000); bool a = l.f[0].aplicadas == 1; l.s.cable[0] = false; uint32_t t = 0; while (t < 5000 && l.f[0].aplicadas) { l.paso(); t++; } l.ms(3000); bool al = alarma(l, proceso::SIN_ENLACE); snprintf(o, n, "Apagado a los %.2f s; aviso en pantalla: %s", t / 1000.0, al ? "sí" : "no"); return a && t <= 1100 && al; }},
 {"Corto en una salida: corta solo esa", P() { Lab l(5); l.imax = 40; l.botones = 3; l.ms(6000); l.f[0].estado[0] = 2; uint32_t t = 0; while (t < 5000 && (l.f[0].aplicadas & 1)) { l.paso(); t++; } l.ms(3000); snprintf(o, n, "Cortó en %.2f s; la salida 2 siguió %s", t / 1000.0, l.f[0].aplicadas & 2 ? "encendida" : "apagada"); return t < 450 && l.f[0].aplicadas == 2; }},
 {"Sobrecarga de 1.5 veces: corta", P() { Lab l(5); l.botones = 1; l.ms(6000); l.f[0].estado[0] = 1; uint32_t t = 0; while (t < 30000 && l.f[0].aplicadas) { l.paso(); t++; } snprintf(o, n, "Cortó en %.1f s (límite 6 A, carga 9 A)", t / 1000.0); return t > 2000 && t < 9000; }},
 {"Arranque de motor: no corta", P() { Lab l(4); l.x[0] = 30; int pico = 0; for (int i = 0; i < 20000; i++) { l.paso(); if (l.f[0].tope) pico++; } snprintf(o, n, "Pico de arranque medido %d ms, sin corte", pico); return pico > 5 && !l.f[0].fus.disparos && l.con(0); }},
 {"La salida cortada no vuelve sola", P() { Lab l(5); l.botones = 1; l.ms(6000); l.f[0].estado[0] = 2; l.ms(1000); l.f[0].estado[0] = 0; l.ms(20000); bool a = !l.f[0].aplicadas; l.botones = 0; l.ms(6000); l.botones = 1; l.ms(500); snprintf(o, n, "Sigue apagada 20 s: %s; vuelve al apagar y encender: %s", a ? "sí" : "no", l.f[0].aplicadas ? "sí" : "no"); return a && l.f[0].aplicadas == 1; }},
 {"Sensor con cable roto: la bomba para", P() { Lab l(0); l.ms(8000); bool a = l.con(0); l.roto = true; l.ms(3000); snprintf(o, n, "Bomba %s; aviso de cable abierto: %s", l.con(0) ? "encendida" : "parada", alarma(l, proceso::CABLE_ROTO) ? "sí" : "no"); return a && !l.con(0) && alarma(l, proceso::CABLE_ROTO); }},
 {"Se va la luz y regresa: sigue solo", P() { Lab l(0); l.ms(8000); bool a = l.con(0); l.red = false; l.ms(2000); bool b = !l.ceroViva; l.red = true; uint32_t t = 0; while (t < 20000 && !l.con(0)) { l.ms(10); t += 10; } snprintf(o, n, "La bomba volvió %.1f s después de la luz", t / 1000.0); return a && b && t < 10000; }},
 {"Ruido en el cable: 4 % perdido y 4 % dañado", P() { Lab l(0, true); l.s.pPerder = l.s.pDanar = 0.04; l.ms(15000); int malos = 0; for (int i = 0; i < 45; i++) { l.ms(1000); malos += l.s.n[0]->e->total() != 3; } snprintf(o, n, "60 s con ruido; %d s con la cadena incompleta", malos); return malos == 0; }},
 {"Cable largo y delgado: avisa tensión baja", P() { Lab l(5); l.imax = 40; l.metros = 25; l.mOhm = 8.29f; l.botones = 7; l.ms(9000); snprintf(o, n, "Llegan %.1f V de 24 V con 15 A en 25 m de 14 AWG", l.f[0].v); return l.f[0].v < 20 && alarma(l, proceso::TENSION_BAJA); }},
 {"40 A durante 10 minutos: aguanta", P() { Lab l(5); l.imax = 40; l.amb = 50; l.botones = 255; l.f[0].tCu = 50; l.ms(600000); snprintf(o, n, "%.1f A, cobre a %.0f °C con aire a 50 °C (modelo)", l.f[0].amp, l.f[0].tCu); return l.f[0].aplicadas == 255 && l.f[0].amp > 38; }},
 {"Disipador tapado: corta por temperatura", P() { Lab l(5); l.imax = 40; l.amb = 50; l.tapado = true; l.botones = 255; l.ms(6000); uint32_t t = 0; while (t < 900000 && l.f[0].aplicadas) { l.ms(100); t += 100; } snprintf(o, n, "Cortó a %.0f °C, a los %.1f min (modelo)", l.f[0].tCu, t / 60000.0); return !l.f[0].aplicadas && l.f[0].fus.corteTemp && alarma(l, proceso::TEMPERATURA); }},
 {"STOP apaga todo", P() { Lab l(0); l.ms(8000); bool a = l.con(0); l.orden("PLC STOP"); l.ms(300); snprintf(o, n, "Salidas del Fuerza en %d", l.f[0].aplicadas); return a && !l.f[0].aplicadas; }},
 {"Los cinco procesos, 20 minutos cada uno", P() { static const float A[5] = {20, 0, 0, 20, 0}, B[5] = {95, 8, 80, 80, 40}; int malos = 0; for (int e = 0; e < 5; e++) { Lab l(e); if (e == 1) l.x[0] = 5; if (e == 3) l.param = 90; for (int i = 0; i < 1200; i++) { l.ms(1000); if (l.x[0] < A[e] || l.x[0] > B[e] || l.f[0].fus.disparos) { malos++; break; } } if (e == 2 && l.plc->prog.cv(2) < 60) malos++; } snprintf(o, n, "%d de 5 dentro de sus límites", 5 - malos); return !malos; }},
 {"0 V grueso suelto: el Fuerza se apaga y avisa", P() { Lab l(0); l.ms(8000); bool a = l.con(0); l.energiaMod[1] = false; l.ms(4000); bool b = !l.f[0].viva && !l.f[0].aplicadas && alarma(l, proceso::SIN_ENLACE); l.energiaMod[1] = true; uint32_t t = 0; while (t < 20000 && !l.con(0)) { l.ms(10); t += 10; } snprintf(o, n, "Aviso: %s; al apretarlo volvió en %.1f s (supone que F2 abrió)", b ? "sí" : "no", t / 1000.0); return a && b && t < 10000; }},
 {"Un programa mal escrito no entra", P() { Lab l(0); l.ms(6000); bool a = l.orden("PLC TXT LD I1|OUT I2"), b = l.orden("PLC TXT OUT Q9"); snprintf(o, n, "Rechazados los dos; el anterior sigue en %s", l.plc->run ? "RUN" : "STOP"); return !a && !b && l.plc->run && l.plc->prog.n > 5; }},
};
constexpr int N_PR = sizeof PR / sizeof *PR;

#ifdef PC
int main() { int mal = 0; for (auto& p : PR) { char o[160] = ""; bool ok = p.f(o, sizeof o); mal += !ok; printf("  %s  %s: %s\n", ok ? "bien " : "FALLA", p.n, o); } 
  for (int e = 0; e < N_ESC; e++) { Lab l(e, true); l.ms(7000); std::string j = l.json(); static uint8_t px[320 * 240 * 4]; l.pintar(px); if (j.find("\"total\":3") == std::string::npos) { mal++; printf("  FALLA proceso %d\n", e); } }
  printf(mal ? "Laboratorio: %d fallas\n" : "Laboratorio: todo bien (16 pruebas del equipo simulado)\n", mal); return mal != 0; }
#else
#include <emscripten.h>
static Lab L; static uint8_t PX[320 * 240 * 4]; static char T[4096];
#define X extern "C" EMSCRIPTEN_KEEPALIVE
X void lab_escena(int e) { L.escena(e < 0 || e >= N_ESC ? 0 : e); }
X void lab_ms(int n) { L.ms(n); }
X const char* lab_json() { return L.json(); }
X uint8_t* lab_pantalla() { L.pintar(PX); return PX; }
X int lab_tocar(int a, int b) { return L.tocar(a, b); }
X int lab_orden(const char* o) { return L.orden(o); }
X const char* lab_error() { return L.plc ? L.plc->prog.error : "sin energía"; }
X const char* lab_programa() { return L.prog.c_str(); }
X void lab_poner(int q, float v) {
  switch (q) { case 0: L.red = v; break; case 1: L.dosF = v; break; case 2: L.roto = v; break; case 3: L.falla = v; break; case 4: L.tapado = v; break; case 5: L.imax = v; break; case 6: L.amb = v; break; case 7: L.param = v; break;
    case 8: L.metros = v; break; case 9: L.mOhm = v; break; case 10: L.s.cable[0] = v; break; case 11: L.s.cable[1] = v; break; case 12: L.s.pPerder = L.s.pDanar = v; break; case 13: L.botones = (uint16_t)v; break; case 14: L.energiaMod[1] = !v; break; } }
X void lab_carga(int ch, int e) { if (ch >= 0 && ch < 16) L.f[ch / 8].estado[ch % 8] = (uint8_t)e; }
X const char* lab_escenas() { std::string o = "["; for (int e = 0; e < N_ESC; e++) { const Escena& E = ESC[e]; char b[300]; snprintf(b, sizeof b, "%s{\"n\":\"%s\",\"p\":\"%s\",\"f\":\"%s\",\"cf\":%d,\"b\":%d,\"p0\":%g,\"e\":[", e ? "," : "", E.nombre, E.param, E.falla, E.chFalla, E.entradas, E.p0); o += b;
    for (int i = 0; i < 12; i++) { o += i ? ",\"" : "\""; o += E.ent[i] ? E.ent[i] : ""; o += "\""; } o += "],\"q\":["; for (int i = 0; i < 16; i++) { snprintf(b, sizeof b, "%s{\"n\":\"%s\",\"a\":%g}", i ? "," : "", E.q[i].n ? E.q[i].n : "", E.q[i].a); o += b; } o += "]}"; } o += "]"; static std::string r; r = o; return r.c_str(); }
X int lab_pruebas() { return N_PR; }
X const char* lab_nombre(int i) { return PR[i].n; }
X const char* lab_probar(int i) { char o[200] = ""; bool ok = PR[i].f(o, sizeof o); snprintf(T, sizeof T, "%d%s", ok, o); return T; }
#endif
