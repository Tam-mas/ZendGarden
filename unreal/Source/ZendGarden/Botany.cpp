#include "Botany.h"
#include "InterfaceCatalogue.h"
#include "StarterCatalogue.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace Zend::Botany {
FSurfaces::FSurfaces() {
    Leaf=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_LivingLeaf.M_LivingLeaf"));
    Wood=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_LivingWood.M_LivingWood"));
    if(!Leaf||!Wood)UE_LOG(LogTemp,Error,TEXT("Missing botany master materials"));
}

UMaterialInstanceDynamic* FSurfaces::Create(UObject* Owner,int K,int Stage,bool Bark) const {
    const FString Name=UTF8_TO_TCHAR(Zend::PlantKeys[K]);
    const FString Category=UTF8_TO_TCHAR(Zend::PlantCategories[K]);
    const bool Rigid=Name==TEXT("Pumpkin")||Category==TEXT("Mushrooms")||Category==TEXT("Cacti & succulents")
        ||Name==TEXT("Carrot")||Name==TEXT("Lettuce");
    if(!Leaf||!Wood)return nullptr;
    auto* Surface=UMaterialInstanceDynamic::Create(Bark?Wood:Leaf,Owner);
    const FString Texture=Bark?Name+TEXT("Stem"):Form(K,Stage)+TEXT("Leaf");
    for(const TCHAR* Param:{TEXT("Color"),TEXT("Normal")}){
        const FString Id=Texture+Param;
        auto* Map=LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/InSeason/")+Id+TEXT(".")+Id));
        if(Map)Surface->SetTextureParameterValue(Param,Map);
        else UE_LOG(LogTemp,Error,TEXT("Missing botanical texture %s"),*Id);
    }
    if(Rigid){
        Surface->SetScalarParameterValue(TEXT("Motion"),0);
        Surface->SetScalarParameterValue(TEXT("Flutter"),0);
    }
    if(!Bark){
        Surface->SetScalarParameterValue(TEXT("Tiles"),float(Starter::AtlasTiles[K]));
        if(Category==TEXT("Cacti & succulents"))
            Surface->SetScalarParameterValue(TEXT("Wax"),Name==TEXT("SnowballEcheveria")?.41f:1.f);
        Surface->SetScalarParameterValue(TEXT("Tomato"),Name==TEXT("Tomato")?1.f:0.f);
        Surface->SetScalarParameterValue(TEXT("Broad"),Zend::PlantHasStem[K]?1.f:0.f);
        Surface->SetScalarParameterValue(TEXT("Heads"),Zend::Botany::Flowers(Name)?1.f:0.f);
    }
    return Surface;
}
}
