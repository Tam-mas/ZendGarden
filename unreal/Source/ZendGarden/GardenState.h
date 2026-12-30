#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include <array>
#include "PlantCatalogue.h"

// No wall clock. Growth only advances when the gardener invites another morning.
namespace Zend
{
struct Flower
{
    float X, Y;
    int Kind;
    float Growth;
    bool Watered;
};
// Keep saved growth continuous; choose authored forms only at display time.
inline int GrowthStage(float Growth) { return Growth<.5f ? 0 : Growth<.85f ? 1 : 2; }
inline float Ease(float T) { T=std::clamp(T,0.f,1.f); return T*T*(3-2*T); }
struct GrowthMotion
{
    std::vector<float> Shown,From,To;
    // Only change forms during a real transition. Resting plants always have
    // exactly one full, opaque silhouette, including on fractional save days.
    using Forms=std::array<float,3>;
    std::vector<Forms> Initial;
    static Forms Settled(float G) {
        Forms W{}; W[GrowthStage(G)]=1; return W;
    }
    Forms Weights(size_t I) const {
        const auto Target=Settled(To[I]);
        if(!Active)return Target;
        Forms W=Initial[I];
        const float T=Ease((Elapsed/Duration-.16f)/.68f);
        for(int S=0;S<3;++S)W[S]+=(Target[S]-W[S])*T;
        return W;
    }
    // Grow the incoming form up through the old one before withdrawing it.
    static float FormScale(float W) { return Ease(std::min(1.f,W*2.f)); }
    float Elapsed=0,Duration=6;
    bool Active=false;
    void Snap(const std::vector<Flower>& Flowers)
    {
        Shown.clear(); for (const auto& F:Flowers) Shown.push_back(F.Growth);
        Initial.clear(); From=To=Shown; Active=false; Elapsed=0;
    }
    void Begin(const std::vector<Flower>& Flowers,float Seconds=6)
    {
        if (Shown.size()!=Flowers.size()) { Snap(Flowers); return; }
        std::vector<Forms> Start;
        for(size_t I=0;I<Shown.size();++I)Start.push_back(Weights(I));
        Initial=std::move(Start);
        From=Shown; To.clear(); for (const auto& F:Flowers) To.push_back(F.Growth);
        Elapsed=0; Duration=std::max(.01f,Seconds); Active=From!=To;
    }
    bool Advance(float Delta)
    {
        if (!Active || !std::isfinite(Delta) || Delta<=0) return false;
        Elapsed=std::min(Duration,Elapsed+Delta);
        const float T=Ease(Elapsed/Duration);
        for (size_t I=0;I<Shown.size();++I) Shown[I]=From[I]+(To[I]-From[I])*T;
        if (Elapsed>=Duration) { Shown=To; Active=false; }
        return true;
    }
};
inline int PlantBatch(int Kind,float Growth) { return Kind*3+GrowthStage(Growth); }
inline float NextGrowth(const Flower& F,bool Rain)
{
    return std::min(1.f,F.Growth+((F.Watered || Rain) ? .36f : .18f));
}
struct Plot
{
    std::vector<Flower> Flowers;
    unsigned Cut=0;
    int Day=1;
    bool Rain=false;
    bool Dusk=false;
    int Season=0;
};
inline float Distance2(float X,float Y,float U,float V)
{
    return (X-U)*(X-U)+(Y-V)*(Y-V);
}
// The bird keeps its distance until the visitor steps back, avoiding rapid reversals.
inline bool BirdDisturbed(bool WasDisturbed,float X,float Y,bool Seated)
{
    if (Seated) return false;
    const float Radius=WasDisturbed ? 270.f : 180.f;
    return Distance2(X,Y,-95.f,-83.f)<Radius*Radius;
}
inline bool Open(float X,float Y,float Boundary=955)
{
    if (!std::isfinite(X) || !std::isfinite(Y) || std::abs(X)>Boundary || std::abs(Y)>Boundary) return false;
    if (Distance2(X,Y,-95,-83)<55*55 || Distance2(X,Y,-35,375)<37*37 ||
        Distance2(X,Y,115,-390)<38*38 || Distance2(X,Y,800,560)<46*46 ||
        Distance2(X,Y,600,-960)<40*40 || Distance2(X,Y,-700,-900)<40*40)
        return false;
    if (std::abs(X-65)<65 && std::abs(Y+280)<112) return false;
    for (int A : {79,403})
        for (int B : {130,386})
            if (Distance2(X,Y,float(A),float(B))<18*18) return false;
    return true;
}
inline bool Bed(float X,float Y)
{
    return Open(X,Y) && std::abs(Y-(127+92*std::sin(X*.0043f+.64f)))>58;
}
struct Garden
{
    Plot Current;
    std::vector<Plot> History;
    static constexpr int Capacity=256;
    void Before()
    {
        if (History.size()==32) History.erase(History.begin());
        History.push_back(Current);
    }
    bool Undo()
    {
        if (History.empty()) return false;
        Current=History.back();
        History.pop_back();
        return true;
    }
    int Nearest(float X,float Y,float Radius) const
    {
        int Found=-1;
        float Best=Radius*Radius;
        for (int I=0; I<int(Current.Flowers.size()); I++)
        {
            const auto& F=Current.Flowers[I];
            const float D=Distance2(X,Y,F.X,F.Y);
            if (D<Best) { Best=D; Found=I; }
        }
        return Found;
    }
    bool CanPlace(float X,float Y) const
    {
        return Bed(X,Y) && Current.Flowers.size()<Capacity && Nearest(X,Y,24)<0;
    }
    bool Plant(float X,float Y,int Kind,bool First=true)
    {
        if (Kind<0 || Kind>=PlantCount || !CanPlace(X,Y)) return false;
        if (First) Before();
        Current.Flowers.push_back({X,Y,Kind,.28f,Current.Rain});
        return true;
    }
    bool Water(float X,float Y,bool First=true)
    {
        bool Any=false;
        for (auto& F:Current.Flowers)
            if (!F.Watered && Distance2(X,Y,F.X,F.Y)<76*76)
            {
                if (!Any && First) Before();
                F.Watered=true; Any=true;
            }
        return Any;
    }
    // Sample the whole cursor movement so quick sweeps do not leave gaps at low frame rates.
    // Take one undo snapshot for the first successful sample of the entire gesture.
    bool Sweep(float X0,float Y0,float X1,float Y1,int Kind,bool First,bool Watering=false)
    {
        if (!std::isfinite(X0) || !std::isfinite(Y0) || !std::isfinite(X1) || !std::isfinite(Y1)) return false;
        const float Length=std::sqrt(Distance2(X0,Y0,X1,Y1));
        if (!std::isfinite(Length) || Length>2000) return false;
        const int Steps=std::max(1,int(std::ceil(Length/12.f)));
        bool Any=false;
        for (int I=1; I<=Steps; ++I)
        {
            const float T=float(I)/Steps, X=X0+(X1-X0)*T, Y=Y0+(Y1-Y0)*T;
            const bool Did=Watering ? Water(X,Y,First && !Any) : Plant(X,Y,Kind,First && !Any);
            Any=Any || Did;
        }
        return Any;
    }
    bool CanMove(int Index,float X,float Y) const
    {
        if (Index<0 || Index>=int(Current.Flowers.size()) || !Bed(X,Y)) return false;
        for (int I=0; I<int(Current.Flowers.size()); ++I)
            if (I!=Index && Distance2(X,Y,Current.Flowers[I].X,Current.Flowers[I].Y)<24*24) return false;
        return true;
    }
    bool Move(int Index,float X,float Y)
    {
        if (!CanMove(Index,X,Y)) return false;
        auto& F=Current.Flowers[Index];
        if (Distance2(X,Y,F.X,F.Y)<1) return false;
        Before();
        F.X=X; F.Y=Y;
        return true;
    }
    bool Lift(float X,float Y)
    {
        const int I=Nearest(X,Y,46);
        if (I<0) return false;
        Before();Current.Flowers.erase(Current.Flowers.begin()+I);return true;
    }
    bool Prune(int I)
    {
        if (I<0 || I>3 || (Current.Cut & (1u<<I))) return false;
        Before();Current.Cut|=1u<<I;return true;
    }
    int Perch() const
    {
        for (int I=0; I<4; I++) if (!(Current.Cut & (1u<<I))) return I;
        return -1;
    }
    // Find a fork inside a narrow cone, even when the canopy hides the point.
    int Aim(const float* Along, const float* Side, int Selected) const
    {
        float Error=.105f;
        int Best=-1;
        for (int I=0; I<4; ++I)
        {
            if (Current.Cut & (1u<<I) || Along[I]<10 || Along[I]>950) continue;
            const float Score=Side[I]/Along[I] * (I==Selected ? .78f : 1.f);
            if (Score<Error) { Error=Score; Best=I; }
        }
        return Best;
    }
    void Morning()
    {
        Before();
        if (Current.Day<1000000) ++Current.Day;
        Current.Dusk=false;
        if ((Current.Day-1)%12==0) Current.Season=(Current.Season+1)%4;
        for (auto& F:Current.Flowers)
        {
            F.Growth=NextGrowth(F,Current.Rain);
            F.Watered=Current.Rain;
        }
    }
};
}
