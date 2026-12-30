#pragma once
#define HUGE_VAL __builtin_huge_val()
#define floor __builtin_floor
#define ceil __builtin_ceil
#define sqrt __builtin_sqrt
#define fabs __builtin_fabs
#define J(n) __attribute__((import_module("m"),import_name(#n)))
J(sin)double sin(double);J(cos)double cos(double);J(tan)double tan(double);J(asin)double asin(double);J(acos)double acos(double);J(atan2)double atan2(double,double);J(atan)double atan(double);
J(sinh)double sinh(double);J(cosh)double cosh(double);J(tanh)double tanh(double);J(exp)double exp(double);J(log)double log(double);J(log10)double log10(double);J(log2)double log2(double);J(pow)double pow(double,double);J(fmod)double fmod(double,double);
double frexp(double,int*);double ldexp(double,int);double modf(double,double*);
