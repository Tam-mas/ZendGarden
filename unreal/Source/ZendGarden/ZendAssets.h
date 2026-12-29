#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "ZendAssets.generated.h"

UCLASS()
class UZendAssets : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    UFUNCTION(BlueprintCallable, Category="Garden")
    static UStaticMesh* ImportGardenMesh(const FString& Key, UMaterialInterface* Surface);
};
