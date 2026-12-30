#pragma once
#include <cmath>
#include <algorithm>
namespace Zend {
// A passing front, then a long quiet interval. Units: seconds and centimetres.
inline float Gust(float Time,float X=0,float Y=0) {
    if(!std::isfinite(Time)||!std::isfinite(X)||!std::isfinite(Y))return 0;
    const float Cycle=std::fmod(std::max(0.f,Time-X*.0014f-Y*.0006f),29.f);
    auto Smooth=[Cycle](float A,float B) {
        const float T=std::clamp((Cycle-A)/(B-A),0.f,1.f);
        return T*T*(3-2*T);
    };
    const float Surge=.62f+.32f*std::cos((Cycle-9)*3.06f)+.06f*std::sin(Cycle*8+X*.02f-Y*.01f);
    return Smooth(7,8.65f)*(1-Smooth(11.1f,14.4f))*Surge-.19f*Smooth(12,13)*(1-Smooth(13,15));
}
}
