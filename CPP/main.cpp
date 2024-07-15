#include <iostream>
#include "locale.h"

using namespace std;

int main() {
    setlocale(LC_ALL, "Portuguese");
    std::cout << "Hello World!";
    return 0;
}