#include "sketch.ino.cpp"
Ser Serial;static int nr=0;static unsigned long T=0;int analogRead(int){return (++nr*150)%1024;}int digitalRead(int){return 1;}void pinMode(int,int){}void digitalWrite(int p,int v){std::cout<<"["<<p<<"="<<v<<"]\n";}void analogWrite(int p,int v){std::cout<<"["<<p<<"~"<<v<<"]\n";}void delay(unsigned long m){T+=m;}unsigned long millis(){return T+=20;}long random(long n){return n/2;}void randomSeed(int){}
int main(){setup();for(int i=0;i<3;i++)loop();}
