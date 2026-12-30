#pragma once
#include <stddef.h>
#define EXIT_FAILURE 1
#define EXIT_SUCCESS 0
#define RAND_MAX 0x7fffffff
void abort(void);int abs(int);double strtod(const char*,char**);int rand(void);void srand(unsigned);
