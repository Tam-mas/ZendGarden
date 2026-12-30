#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Pawn.h"
#include "GardenState.h"
#include "GardenGround.h"
#include "GardenMode.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
namespace Zend::Starter { struct Garden; }
class UCameraComponent;
class USkyLightComponent;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class UPointLightComponent;
class UAudioComponent;

UCLASS()
class AGardenMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AGardenMode();
};

UCLASS()
class AGardenHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

// This actor is the fixed origin of the garden. Only the camera travels.
UCLASS()
class ASeasonPawn : public APawn
{
    GENERATED_BODY()
public:
    ASeasonPawn();
    virtual void BeginPlay() override;
    virtual void Tick(float Seconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    friend class AGardenHUD;
    friend class AStarterCharacter;
    UMaterialInterface* StarterMaterial(UMaterialInterface* Original) const;
    int StarterBranch(FVector From,FVector Direction) const;
    std::map<int,Zend::Starter::GroundPlan::Tile> LastGround;
    bool EnvironmentOnly=false,WindEnabled=true,PersonalGarden=false;
    float WindOverride=-1;
    bool StillSky=false;
    UPROPERTY() TObjectPtr<class UMaterialParameterCollection> WindCollection;
    void DressLawn(const Zend::Starter::Garden& Plot);
    void SetEnvironment(int Day,bool Rain,bool Dusk,unsigned Cut,const FVector& Observer,bool Sitting);
private:
    using Batch = UInstancedStaticMeshComponent;
    template<class T> T* Part();
    Batch* MakeBatch(const FString& Key);
    bool Build();
    void Sky();
    void Refresh(bool KeepGrowth=false);
    void RenderPlants();
    void CaptureMotion();
    bool MotionStarted=false;
    int32 MotionPlant=0;
    TArray<Batch*> StudyObjects;
    TArray<UPointLightComponent*> StudyLights;
    Zend::GrowthMotion GrowthMotion;
    int32 MotionFrame=0,MotionHold=0;
    bool MotionWaiting=false;
    void Visit(float Delta);
    void CaptureStudy();
    FString StudyFolder;
    int32 StudyIndex=0;
    double PreviousFrame=0;
    TArray<double> FrameTimes;
    bool WaitingForShot=false, StudyChecksPassed=true;
    void Look(float Delta, APlayerController* PC);
    void Tend(APlayerController* PC);
    void MovePreview();
    void Save();
    void Changed(bool AnimateGrowth=false);
    void Hint(const FString& Text);

    Zend::Garden Garden;
    TMap<FString,Batch*> Beds;
    // Study objects can be destroyed while later sky changes still visit their materials.
    UPROPERTY(Transient)
    TMap<FString,TObjectPtr<UMaterialInstanceDynamic>> Surfaces;
    TArray<Batch*> Plantings;
    TMap<FString,TArray<FTransform>> GroundCover;
    TArray<FVector4> LawnMask;
    TArray<FVector> Perches;
    TArray<FString> Forks;
    TArray<UPointLightComponent*> Lamps;
    UCameraComponent* Eye = nullptr;
    USkyLightComponent* Bounce = nullptr;
    class USkyAtmosphereComponent* Atmosphere = nullptr;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CloudMaterial;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> ValleyCloud;
    TArray<class ULocalFogVolumeComponent*> Vapour;
    UDirectionalLightComponent* Sun = nullptr;
    UExponentialHeightFogComponent* Mist = nullptr;
    UAudioComponent* DaySound = nullptr;
    UAudioComponent* NightSound = nullptr;
    UAudioComponent* RainSound = nullptr;
    UAudioComponent* Birds = nullptr;
    FVector Feet = FVector(-510,-26,0);
    FRotator View = FRotator(-5.75,3.78,0);
    FRotator WalkView;
    FVector Target = FVector::ZeroVector;
    FVector StrokeTarget = FVector::ZeroVector;
    FVector Landing = FVector::ZeroVector;
    FVector Departure = FVector::ZeroVector;
    FVector BirdPosition = FVector::ZeroVector;
    float EyeHeight=154;
    float Clock=0, Flight=0, MessageTime=0, SaveIn=0, Rest=0, Guide=15;
    int32 SelectedSeed=0;
    int32 Tool=0, Focus=-1, Preview=-1, Stop=-1, Moving=-1;
    bool Smoke=false, Ready=false, Seated=false, Quiet=false, Reach=false, Stroke=false, StrokeTargetValid=false;
    bool Dirty=false, ProtectSave=false, Grown=false, BirdShy=false, BirdPositionValid=false;
    FString Message;
};
