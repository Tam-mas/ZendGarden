#pragma once
#include "CoreMinimal.h"
#include "PlantCatalogue.h"

class UMaterialInstanceDynamic;
class UMaterialInterface;

namespace Zend::Botany {
// A short-lived builder shared by the home garden and seasonal studies.
// Each component keeps its own material instance alive.
struct FSurfaces {
    UMaterialInterface* Leaf;
    UMaterialInterface* Wood;
    FSurfaces();
    UMaterialInstanceDynamic* Create(UObject* Owner,int Kind,int Stage,bool Bark) const;
};

inline bool Flowers(const FString& Name) {
    return Name==TEXT("Hydrangea")||Name==TEXT("Snowball")||Name==TEXT("Spirea")||Name==TEXT("Lilac");
}
inline bool Fruit(const FString& Name) {
    return Name==TEXT("Apple")||Name==TEXT("Pear")||Name==TEXT("Lemon");
}
inline TArray<FString> Parts(int Kind) {
    const FString Name=UTF8_TO_TCHAR(PlantKeys[Kind]);
    TArray<FString> Layers{TEXT("Leaf")};
    if(PlantHasStem[Kind])Layers.Add(TEXT("Stem"));
    if(Flowers(Name))Layers.Add(TEXT("Floret"));
    if(Fruit(Name)){Layers.Add(TEXT("Peel"));Layers.Add(TEXT("PeelFar"));}
    return Layers;
}
inline FString Form(int Kind,int Stage) {
    return FString(UTF8_TO_TCHAR(PlantKeys[Kind]))+(Stage==0?TEXT("Young"):Stage==1?TEXT("Developing"):TEXT(""));
}
}
