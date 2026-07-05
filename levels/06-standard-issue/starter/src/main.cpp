#include <print>

struct Mithril {
    int melting_point = 5000;
};

template <typename T>
concept Metal = requires(T t) { t.melting_point; };

template <Metal M>
void smelt(const M& metal) {
    std::println("Smelting mithril at {} degrees — the standard holds.",
                 metal.melting_point);
}

int main() {
    smelt(Mithril{});
    return 0;
}
