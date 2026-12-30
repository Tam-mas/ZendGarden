// Optional local benchmark. Compare both algorithms with the same bed layout.
#include "../Source/ZendGarden/StarterState.h"
#include <chrono>
#include <iostream>
#include <cassert>
using namespace Zend::Starter;

int Scan(float X,float Y){
    for(int I=0;I<ExhibitCount+3;++I){
        const auto B=Bed(I);
        if(std::abs(X-B.X)<=B.Width/2&&std::abs(Y-B.Y)<=B.Depth/2)return I;
    }
    return -1;
}

int main(){
    using Clock=std::chrono::steady_clock;
    auto Measure=[](auto Work,const char* Label){
        std::array<double,11> Times{};
        double Result=0;
        for(double& Elapsed:Times){
            const auto Begin=Clock::now();
            Result+=Work();
            Elapsed=std::chrono::duration<double,std::milli>(Clock::now()-Begin).count();
        }
        std::sort(Times.begin(),Times.end());
        std::cout<<Label<<" median "<<Times[5]<<" ms\n";
        return Result;
    };
    auto Lawn=[](auto Lookup){
        int Sum=0;
        for(int Y=-6200;Y<6200;Y+=40)
            for(int X=-5200;X<5200;X+=40)Sum+=Lookup(X,Y);
        return Sum;
    };
    const auto Linear=Measure([&](){return Lawn(Scan);},"Scan 310 beds");
    const auto Wide=Measure([&](){return Lawn([](float X,float Y){
        for(int I:NearbyBeds(X,Y)){
            const auto B=Bed(I);
            if(std::abs(X-B.X)<=B.Width/2&&std::abs(Y-B.Y)<=B.Depth/2)return I;
        }
        return -1;
    });},"Clearance grid");
    assert(Wide==Linear);
    const auto Grid=Measure([&](){return Lawn(BedIndex);},"Query nearby beds");
    assert(Linear==Grid);
    Garden G;G.New();
    auto Fit=[&](bool Index){
        std::vector<Plant> Crops;
        if(Index)for(const auto& P:G.Current.Plants)if(SolidCrop(P.Kind))Crops.push_back(P);
        double Sum=0;
        for(const auto& P:G.Current.Plants)
            Sum+=G.Fit(P.Kind,P.X,P.Y,P.Container,P.UID,Index?&Crops:nullptr);
        return Sum;
    };
    const auto All=Measure([&](){return Fit(false);},"Check all neighbours");
    const auto Indexed=Measure([&](){return Fit(true);},"Check solid crops");
    assert(All==Indexed);
}
