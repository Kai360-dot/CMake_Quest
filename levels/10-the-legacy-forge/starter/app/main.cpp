#include <print>
#include "gear/gear.h"

int main() {
    auto [name, power] = golem_stats();   // structured bindings + std::println: C++23
    std::println("The golem {} awakens with power {}!", name, power);
    return 0;
}
