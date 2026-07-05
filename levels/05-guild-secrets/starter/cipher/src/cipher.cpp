#include "cipher/cipher.h"
#include "secret/runes.h"   // implementation detail — consumers never see this

std::string decode(const std::string& encoded) {
    std::string out;
    for (char c : encoded) {
        out += decode_rune(c);
    }
    return out;
}
