#include <string>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <iostream>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define constrain(a,l,h) ((a)<(l)?(l):((a)>(h)?(h):(a)))
#define max(a,b) ((a)>(b)?(a):(b))
enum{A0=14,A1,A2,A3,A4,A5};
struct String{std::string s;String(const char*c=""):s(c){}String(float v,int d){char b[60];snprintf(b,60,"%.*f",d,v);s=b;}
bool endsWith(const char*c)const{std::string t=c;return s.size()>=t.size()&&s.substr(s.size()-t.size())==t;}bool startsWith(const char*c)const{return s.rfind(c,0)==0;}
void remove(size_t i,int=1){s.erase(i,1);}unsigned length()const{return s.size();}void trim(){}void replace(const char*a,const char*b){size_t i=s.find(a);if(i!=std::string::npos)s.replace(i,1,b);}float toFloat(){return atof(s.c_str());}bool operator==(const String&o)const{return s==o.s;}};
inline String operator+(String a,const String&b){a.s+=b.s;return a;}inline String operator+(String a,const char*b){a.s+=b;return a;}
struct Ser{void begin(int){}void print(const String&x){std::cout<<x.s;}void print(const char*x){std::cout<<x;}void println(const String&x){std::cout<<x.s<<"\n";}void println(const char*x){std::cout<<x<<"\n";}void println(float v,int d){std::cout<<v<<"\n";}int available(){return 1;}String readStringUntil(char){std::string l;std::getline(std::cin,l);return String(l.c_str());}};
extern Ser Serial;int analogRead(int);int digitalRead(int);void pinMode(int,int);void digitalWrite(int,int);void analogWrite(int,int);void delay(unsigned long);unsigned long millis();long random(long);void randomSeed(int);
