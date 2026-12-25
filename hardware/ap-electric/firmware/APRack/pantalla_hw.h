// PLC Cerebro: ILI9341 (320 x 240) y táctil XPT2046 por SPI3. Lo incluye APRack.ino; el dibujo está en pantalla.h.
// Cada vuelta del programa manda como mucho una franja de 24 renglones (~3 ms a 40 MHz), así el enlace AP LINK y el PLC no esperan a la pantalla.
#pragma once
#include "pantalla.h"
const uint8_t P_LCD_CS = 10, P_LCD_DC = 14, P_LCD_MOSI = 21, P_LCD_SCK = 47, P_LCD_MISO = 48, P_T_CS = 13, P_T_IRQ = 1, P_BLK = 15;
SPIClass spiLcd(HSPI);
pantalla::Vista vista; uint16_t* franja = nullptr; int yFranja = 0; uint32_t tCuadro = 0, tToque = 0, tUso = 0; bool tocando = false, luz = true; char ipTxt[20] = "sin red", ssidTxt[24] = "", idTxt[8] = "";

void lcdCmd(uint8_t c, const uint8_t* d = nullptr, size_t n = 0) { digitalWrite(P_LCD_DC, LOW); spiLcd.write(c); digitalWrite(P_LCD_DC, HIGH); if (n) spiLcd.writeBytes(d, n); }
void pantallaIniciar() {
  pinMode(P_BLK, OUTPUT); digitalWrite(P_BLK, HIGH);                    // canal P: alto = luz apagada
  pinMode(P_LCD_CS, OUTPUT); digitalWrite(P_LCD_CS, HIGH); pinMode(P_T_CS, OUTPUT); digitalWrite(P_T_CS, HIGH); pinMode(P_LCD_DC, OUTPUT); pinMode(P_T_IRQ, INPUT_PULLUP);
  franja = (uint16_t*)heap_caps_malloc(pantalla::W * pantalla::FRANJA * 2, MALLOC_CAP_DMA | MALLOC_CAP_INTERNAL);
  if (!franja) return;
  spiLcd.begin(P_LCD_SCK, P_LCD_MISO, P_LCD_MOSI, -1);
  spiLcd.beginTransaction(SPISettings(40000000, MSBFIRST, SPI_MODE0)); digitalWrite(P_LCD_CS, LOW);
  lcdCmd(0x01); delay(130);
  const uint8_t v1[] = {0x23}, v2[] = {0x10}, vc[] = {0x3E, 0x28}, vm[] = {0x86}, mad[] = {0x28}, pf[] = {0x55}, fr[] = {0x00, 0x18}, df[] = {0x08, 0x82, 0x27};
  lcdCmd(0xC0, v1, 1); lcdCmd(0xC1, v2, 1); lcdCmd(0xC5, vc, 2); lcdCmd(0xC7, vm, 1); lcdCmd(0x36, mad, 1); lcdCmd(0x3A, pf, 1); lcdCmd(0xB1, fr, 2); lcdCmd(0xB6, df, 3);
  lcdCmd(0x11); delay(120); lcdCmd(0x29);
  digitalWrite(P_LCD_CS, HIGH); spiLcd.endTransaction();
  strlcpy(idTxt, mac6().c_str(), sizeof idTxt); snprintf(ssidTxt, sizeof ssidTxt, "APElectric-%s", idTxt);
  digitalWrite(P_BLK, LOW);
}
uint16_t xpt(uint8_t c) { spiLcd.transfer(c); uint16_t v = spiLcd.transfer16(0); return v >> 3; }
bool leerToque(int* x, int* y) {                                        // mediana de 3; los topes (200-3900) son los usuales del módulo: se afinan con la placa en la mano
  uint16_t a[3], b[3];
  spiLcd.beginTransaction(SPISettings(2000000, MSBFIRST, SPI_MODE0)); digitalWrite(P_T_CS, LOW);
  for (int i = 0; i < 3; i++) { a[i] = xpt(0xD0); b[i] = xpt(0x90); }
  digitalWrite(P_T_CS, HIGH); spiLcd.endTransaction();
  auto med = [](uint16_t* v) { uint16_t p = v[0] > v[1] ? v[0] : v[1], q = v[0] > v[1] ? v[1] : v[0]; return v[2] > p ? p : v[2] < q ? q : v[2]; };
  int u = med(a), w = med(b); if (u < 100 || u > 4000 || w < 100 || w > 4000) return false;
  *y = constrain(map(u, 200, 3900, 0, 239), 0, 239); *x = constrain(map(w, 200, 3900, 0, 319), 0, 319); return true;
}
void pantallaPaso(uint32_t t) {
  if (!franja) return;
  static pantalla::Datos d;
  if (t - tToque >= 40) {
    tToque = t; bool ahora = digitalRead(P_T_IRQ) == LOW; int x, y;
    if (ahora && !tocando && leerToque(&x, &y)) {
      if (!luz) { luz = true; digitalWrite(P_BLK, LOW); }               // el primer toque solo prende la luz
      else if (vista.tocar(x, y, d)) proc->reconocer();
      tUso = t; tCuadro = t - 1000;
    }
    tocando = ahora;
  }
  if (proc->sinVer() && !luz) { luz = true; digitalWrite(P_BLK, LOW); tUso = t; }        // una alarma nueva prende la pantalla
  if (luz && t - tUso > 600000UL && !proc->sinVer()) { luz = false; digitalWrite(P_BLK, HIGH); }
  if (!luz || (yFranja == 0 && t - tCuadro < 500)) return;
  if (yFranja == 0) {
    tCuadro = t; uint32_t h = horaLocal();
    snprintf(d.hora, sizeof d.hora, "%02u:%02u", (unsigned)(h / 3600 % 24), (unsigned)(h / 60 % 60));
    IPAddress ip = ETH.localIP(); if (ip == IPAddress(0, 0, 0, 0)) strcpy(ipTxt, "sin red"); else strlcpy(ipTxt, ip.toString().c_str(), sizeof ipTxt);
    d.e = enlace; d.plc = &plc; d.pr = proc; d.red = ssidTxt; d.ip = ipTxt; d.id = idTxt;
  }
  pantalla::Lienzo l{franja, yFranja, pantalla::FRANJA}; vista.dibujar(l, d);
  for (int i = 0; i < pantalla::W * pantalla::FRANJA; i++) franja[i] = __builtin_bswap16(franja[i]);
  const uint8_t ca[] = {0, 0, 319 >> 8, 319 & 255}; int y1 = yFranja + pantalla::FRANJA - 1; const uint8_t pa[] = {0, (uint8_t)yFranja, 0, (uint8_t)y1};
  spiLcd.beginTransaction(SPISettings(40000000, MSBFIRST, SPI_MODE0)); digitalWrite(P_LCD_CS, LOW);
  lcdCmd(0x2A, ca, 4); lcdCmd(0x2B, pa, 4); lcdCmd(0x2C); spiLcd.writeBytes((const uint8_t*)franja, pantalla::W * pantalla::FRANJA * 2);
  digitalWrite(P_LCD_CS, HIGH); spiLcd.endTransaction();
  yFranja = (yFranja + pantalla::FRANJA) % pantalla::H;
}
