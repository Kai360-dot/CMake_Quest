#include "secret/runes.h"

char decode_rune(char r) {
    return static_cast<char>(r - 1);   // the ancient shift-by-one cipher
}
