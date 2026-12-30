#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/HUD.h"
#include "StarterState.h"
#include "StarterCharacter.generated.h"
class UCameraComponent;class UInstancedStaticMeshComponent;class UBoxComponent;class UPointLightComponent;class USpotLightComponent;class ASeasonPawn;
UCLASS()
class AStarterHUD:public AHUD {
    GENERATED_BODY()
public: virtual void DrawHUD() override; virtual void NotifyHitBoxClick(FName BoxName) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    TSharedPtr<class SStarterInterface> Interface;
};
UCLASS()
class AStarterCharacter:public ACharacter {
    GENERATED_BODY()
public:
    AStarterCharacter();
    virtual void CalcCamera(float Delta,FMinimalViewInfo& Out) override;
    virtual void BeginPlay() override;
    virtual void Tick(float Seconds) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    void MenuAction(FName Action);
    friend class AStarterHUD;
    friend class SStarterInterface;
private:
    using Batch=UInstancedStaticMeshComponent;
    UPROPERTY() TObjectPtr<UCameraComponent> Eye;
    UPROPERTY() TObjectPtr<USpotLightComponent> Torch;
    UPROPERTY() TObjectPtr<AActor> WorldActor;
    UPROPERTY() TObjectPtr<ASeasonPawn> Environment;
    TMap<FString,Batch*> Batches;
    TArray<UBoxComponent*> PropColliders,TerrainColliders;
    TArray<UPointLightComponent*> PropLights;
    TArray<Batch*> Previews;
    Zend::Starter::Garden Garden;
    Zend::GrowthMotion Growth;
    std::vector<int> VisualIDs;
    std::vector<Zend::Starter::Object> MountedProps;
    std::array<int,16> MountedTerrain{};
    bool PropsReady=false,PropsAtDusk=false;
    void SyncFurniture();
    void SyncBeds();
    Zend::Starter::GroundPlan MountedGround;
    TMap<int,class UProceduralMeshComponent*> BedTiles;
    int Finish=Zend::Starter::GroundPlan::Soil;
    float BrushRadius=62.5f,SettleSoil=0;
    FVector LastDab=FVector::ZeroVector;
    bool Linking=false,Travelling=false;
    TArray<float> VisualFit;
    TArray<TArray<FString>> FormKeys;
    void PreparePlants();
    bool Ready=false,Menu=false,Quiet=false,Seated=false,HoeRaise=true,ProtectSave=false,Dirty=false,Test=false,TestResume=false,Reach=false,Stroke=false,AwaitRelease=false;
    int Tool=1,Seed=1,Layer=-1,MenuPage=0,SeedPage=0,BuildKind=-1,MovingPlant=0,MovingProp=0,StoredIndex=-1;
    float BuildYaw=0,PruneWidth=130,Cooldown=0,SaveTimer=0,MessageTime=0,Elapsed=0;
    FString Message,SaveFile,TestFolder;
    FVector Target=FVector::ZeroVector,StandPosition=FVector::ZeroVector;
    int TestChecks=0,TestStep=0,TestTicks=0,TestFailures=0,TestScreens=0;
    float TestTime=0,TestStartX=0,TestPeak=0;
    FString TestPendingShot;
    TArray<double> ReviewTimes;
    double ReviewLast=0;
    uint64 ReviewFrame=0;
    int VisibilityPass=INDEX_NONE;
    bool SpeckleFilter=true;
    void FilterSpeckles(bool Enabled);
    void BuildWorld();
    Batch* GetBatch(const FString& Key,const FString& Material=TEXT(""));
    UBoxComponent* Box(FVector At,FVector Extent,FRotator Rotation=FRotator::ZeroRotator,int UID=0);
    void Add(const FString& Key,const FTransform& Pose,const FString& Material=TEXT(""));
    void Cube(const FString& Key,FVector At,FVector Size,const FString& Material,FRotator Rotation=FRotator::ZeroRotator);
    void Label(const FString& Text,FVector At,float Size=18,float Yaw=180);
    void Sync(bool Animate=false);
    static constexpr int PlantData=20;
    bool Precision=false,AlongBranch=false;
    int AimKeep=0;
    int AimUID=0,AimShoot=-1,MapleFork=-1;
    TMap<int,int> ShootSlots;
    struct FPickStem { FVector Start,Tip; double Radius; };
    struct FPickPlant { FVector Centre; double Radius; int PlantIndex,First,Count; };
    TArray<FPickStem> PickStems;
    TArray<FPickPlant> PickPlants;
    TArray<FVector> NearbyTips;
    bool PickDirty=true;
    void CacheShoots();
    void Highlight(int UID,int Shoot,bool UpdateMask=false);
    FVector CutHere=FVector::ZeroVector,CutBase=FVector::ZeroVector,CutTip=FVector::ZeroVector;
    FTransform MaturePose(int Index) const;
    void AimShootAt(FVector From,FVector Ray,double Limit);
    void RenderPlants();
    float PlantZ(const Zend::Starter::Plant& P) const;
    void ReadInput(float Delta);
    void Aim();
    void Carry(float Delta);
    void PoseBody(float Delta);
    FVector ViewOrigin(FVector At,FRotator Rotation) const;
    void Swim(float Delta);
    TArray<FTransform> Ponds;
    TArray<Batch*> Carp;
    TMap<FString,UStaticMeshComponent*> Outfit;
    float Gait=0,SwimTime=0,SwimDelay=0;
    bool BareGrip=false,BodyShown=false;
    void GardenTour();
    void ArboretumTour();
    FVector ShootPoint(int I,const float* Local,const FTransform& Pose) const;
    void Equip(int Next);
    int HeldTool=0;
    float Raise=0,Stride=0,Pace=0,UseTime=0;
    TArray<class UStaticMeshComponent*> Implements;
    // Components are owned by this actor. Reuse the mounted meshes across swaps.
    TMap<FString,UStaticMeshComponent*> Equipment;
    TArray<UStaticMeshComponent*> Gloves,Sleeves;
    UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Spray;
    void PoseArms(const FTransform& Pose,float Use,float Lower,float Sway);
    void Pour(float Strength);
    FVector PourSpot=FVector::ZeroVector;
    void ShowCursor();
    bool Action(bool First=true);
    void SetTool(int Value);
    void Changed(bool Animate=false);
    void Tell(const FString& Text);
    void OpenMenu(int Page=-1);
    void Cancel();
    void Sit();
    void RestorePose();
    bool Save();
    bool RestoreBackup();
    void TestTick(float Delta);
    void CloseWork();
    void Check(bool Condition,const TCHAR* Name);
    void TestShot(const TCHAR* Name,FVector At,FVector Subject);
};
