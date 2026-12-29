#pragma once
#include "GardenState.h"
#include <iomanip>
#include <limits>
#include <locale>
#include <sstream>

namespace Zend
{
// Private to the prototype. Loading never mutates a live plot on a failed parse.
inline std::string Encode(const Plot& P)
{
    std::ostringstream S;
    S.imbue(std::locale::classic());
    S << std::setprecision(std::numeric_limits<float>::max_digits10);
    S << "INSEASON 2 " << P.Day << ' ' << P.Season << ' ' << P.Dusk << ' '
      << P.Rain << ' ' << P.Cut << ' ' << P.Flowers.size() << '\n';
    for (const auto& F : P.Flowers)
        S << F.X << ' ' << F.Y << ' ' << F.Kind << ' ' << F.Growth << ' ' << F.Watered << '\n';
    return S.str();
}

inline bool Decode(const std::string& Bytes, Plot& Dest)
{
    if (Bytes.size() > 65536) return false;
    std::istringstream S(Bytes);
    S.imbue(std::locale::classic());
    std::string Magic;
    int Version, Count;
    Garden Temp;
    auto& P = Temp.Current;
    if (!(S >> Magic >> Version >> P.Day >> P.Season >> P.Dusk >> P.Rain >> P.Cut >> Count)
        || Magic != "INSEASON" || (Version != 1 && Version != 2) || Count < 0 || Count > Garden::Capacity
        || P.Cut > 15 || P.Day < 1 || P.Day > 1000000 || P.Season < 0 || P.Season > 3)
        return false;
    for (int I=0; I<Count; ++I)
    {
        Flower F{};
        if (!(S >> F.X >> F.Y >> F.Kind >> F.Growth >> F.Watered) || F.Kind < 0 || F.Kind >= (Version==1 ? 5 : PlantCount)
            || !std::isfinite(F.Growth) || F.Growth <= 0 || F.Growth > 1 || !Temp.CanPlace(F.X,F.Y))
            return false;
        P.Flowers.push_back(F);
    }
    S >> std::ws;
    if (!S.eof()) return false;
    Dest = P;
    return true;
}
}
