#include "gear/gear.h"
#include "vault/power.h"   // private: only this .cpp touches the vault

std::pair<std::string, int> golem_stats() {
    return {"Grendel", vault_power() * 2};
}
