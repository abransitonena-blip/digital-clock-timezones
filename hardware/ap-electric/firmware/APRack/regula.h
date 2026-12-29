// AP Electric: lazo de control PID con autoajuste. Portable: sin Arduino, sin memoria dinámica. Fuentes y límites: ../../BASE_CIENTIFICA.md
//
//   u = Kc * (b * sp - pv) + I - D        en % de salida y % del intervalo del punto (PT); Kc es adimensional
//   I crece con Kc / Ti * error, y se corrige con (salida real - salida calculada) / Ti: no se carga de más cuando la salida está al tope
//   D actúa sobre la medida, no sobre el error, y va filtrada (Td / 8): cambiar la consigna no da un golpe
//   Kc positivo: más salida sube la medida (calentar, presurizar). Kc negativo: más salida la baja (enfriar, vaciar).
//
// Autoajuste por relé: la salida oscila alrededor de la consigna. De cada ciclo se miden las pendientes y el tiempo muerto, y con ellos la regla SIMC:
//   k' = (pendiente al subir + pendiente al bajar) / salto de salida      Kc = 1 / (k' * 2 * t)      Ti = 8 * t      t = tiempo muerto + medio ciclo de la salida
//   Vale para procesos lentos con retraso corto (hornos, tanques, cuartos). Si el retraso domina, se ponen las constantes a mano.
#pragma once
#include <math.h>
#include <stdint.h>

namespace regula {

enum Estado : uint8_t { PARADO, REGULANDO, SIN_MEDIDA, AJUSTANDO };
enum Ajuste : uint8_t { NUNCA, EN_CURSO, LISTO, FALLO_TIEMPO, FALLO_CORTADO, FALLO_DATOS };

struct Pid {
  float kc = 0, ti = 60, td = 0, ciclo = 10, umin = 0, umax = 100, b = 0.6f;    // b: peso de la consigna en la parte proporcional (menos de 1 = se pasa menos al cambiarla)
  float u = 0, integ = 0, pvPrev = 0, dFil = 0; Estado estado = PARADO; bool primera = true, salida = false;
  uint32_t fase = 0; float duty = 0;                                       // salida repartida en el tiempo
  // autoajuste
  Ajuste aj = NUNCA; float aHi = 100, aLo = 0, histe = 0.5f, ext = 0; bool arriba = false; int cambios = 0; float tTot = 0, tCamb = 0, tExt = 0, extPrev = 0, tExtPrev = 0;
  float sSube = 0, sBaja = 0, tMuerto = 0; int nSube = 0, nBaja = 0, nMuerto = 0; float kInt = 0, theta = 0;

  static float acota(float x, float a, float z) { return x < a ? a : x > z ? z : x; }
  void parar(Estado e = PARADO) { if (aj == EN_CURSO) aj = FALLO_CORTADO; estado = e; u = integ = dFil = duty = 0; primera = true; salida = false; fase = 0; }

  // sp y pv en % del intervalo; dt en segundos. Llamar a paso fijo (0.1 s).
  void paso(float sp, float pv, bool permiso, float dt) {
    if (!permiso) { parar(); return; }
    if (!(pv == pv) || !(sp == sp)) { parar(SIN_MEDIDA); return; }          // sin medida la salida se va a 0
    if (aj == EN_CURSO) { estado = AJUSTANDO; ajustar(sp, pv, dt); return; }
    if (kc == 0) { parar(); return; }
    estado = REGULANDO;
    if (primera) { pvPrev = pv; dFil = 0; integ = 0; primera = false; }
    float tf = td / 8, d = kc * td * (pv - pvPrev) / dt; dFil += (d - dFil) * dt / (tf + dt); pvPrev = pv;
    float p = kc * (b * sp - pv), libre = p + integ - (td > 0 ? dFil : 0);
    u = acota(libre, umin, umax);
    integ += kc * (sp - pv) * dt / ti + (u - libre) * dt / ti;
  }
  // salida todo o nada para relé sólido o contactor: encendida una parte de cada ciclo
  bool repartir(uint32_t dtMs) {
    if (estado != REGULANDO && estado != AJUSTANDO) return salida = false;
    if (estado == AJUSTANDO) { fase = 0; return salida = arriba; }
    uint32_t c = (uint32_t)(ciclo * 1000); if (fase == 0 || fase >= c) { fase = 0; duty = u; }
    salida = fase < duty / 100 * c; fase += dtMs; return salida;
  }

  // mitad = 0: toda la salida (umin a umax); si no, la salida actual ± mitad
  bool empezarAjuste(float mitad = 0) {
    if (estado != REGULANDO && estado != PARADO) return false;
    aHi = mitad > 0 ? acota(u + mitad, umin, umax) : umax; aLo = mitad > 0 ? acota(u - mitad, umin, umax) : umin;
    if (aHi - aLo < 1) return false;
    aj = EN_CURSO; arriba = false; cambios = -1; tTot = tCamb = 0; sSube = sBaja = tMuerto = 0; nSube = nBaja = nMuerto = 0; return true;
  }
  void ajustar(float sp, float pv, float dt) {
    bool inv = kc < 0; float y = inv ? -pv : pv, r = inv ? -sp : sp;          // enfriar: se mira al revés
    if (cambios < 0) { arriba = y < r; cambios = 0; ext = y; tExt = 0; }
    tTot += dt; tCamb += dt;
    if (arriba ? y < ext : y > ext) { ext = y; tExt = tCamb; }                 // recién encendida todavía baja (y al revés): ese extremo marca el tiempo muerto
    if (arriba ? y > r + histe : y < r - histe) {
      // la medida avanzó del extremo anterior a este; se descartan los dos primeros cambios
      if (cambios >= 3) {
        tMuerto += tExt; nMuerto++;
        float pend = fabsf(ext - (arriba ? r + histe : r - histe)) / (tCamb - tExt > dt ? tCamb - tExt : dt);
        if (arriba) { sSube += pend; nSube++; } else { sBaja += pend; nBaja++; }
      }
      cambios++; arriba = !arriba; ext = y; tExt = 0; tCamb = 0;
      if (nSube >= 3 && nBaja >= 3) { terminar(inv); return; }
    }
    if (tTot > 4 * 3600.0f) { aj = FALLO_TIEMPO; primera = true; return; }
    u = arriba ? aHi : aLo;
  }
  void terminar(bool inv) {
    kInt = (sSube / nSube + sBaja / nBaja) / (aHi - aLo); theta = tMuerto / nMuerto + ciclo / 2;
    if (!(kInt > 0) || !(theta > 0)) { aj = FALLO_DATOS; primera = true; return; }
    float k = 1 / (kInt * 2 * theta); kc = acota(k, 0.05f, 100) * (inv ? -1 : 1); ti = acota(8 * theta, 0.5f, 36000); td = 0;
    aj = LISTO; primera = true;
  }
};

}  // namespace regula
