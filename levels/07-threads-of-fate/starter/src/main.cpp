#include <atomic>
#include <iostream>
#include <thread>
#include <vector>

int main() {
    std::atomic<int> strikes{0};
    std::vector<std::thread> ghost_smiths;

    for (int i = 0; i < 4; ++i) {
        ghost_smiths.emplace_back([&strikes] { ++strikes; });
    }
    for (auto& smith : ghost_smiths) {
        smith.join();
    }

    std::cout << strikes << " ghost smiths struck in harmony\n";
    return 0;
}
