#include <iostream>

int main() {
    std::cout << "The forge stands ready.\n";
#ifdef WITH_LORE
    std::cout << "Lore: the first flame was compiled by hand.\n";
#endif
    return 0;
}
