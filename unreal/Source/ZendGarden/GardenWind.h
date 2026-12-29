#pragma once
#include <cmath>
#include <algorithm>
namespace Zend {
// A passing front, then a long quiet interval. Units: seconds and centimetres.
inline float Gust(float Time,float X=0,float Y=0) {
    if(!std::isfinite(Time)||!std::isfinite(X)||!std::isfinite(Y))return 0;
    const float Cycle=std::fmod(std::max(0.f,Time-X*.0014f-Y*.0006f),29.f);
    if(Cycle<7||Cycle>15)return 0;
    const float T=(Cycle-7)/8,Envelope=std::sin(T*3.14159265f);
    return Envelope*Envelope;
}
}
