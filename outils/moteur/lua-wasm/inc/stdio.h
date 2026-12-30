#pragma once
#include <stddef.h>
#include <stdarg.h>
typedef struct FILE FILE;
#define BUFSIZ 1024
#define EOF (-1)
int sprintf(char*,const char*,...);
