#include "GardenMode.h"
#include "Furniture.h"
#include "Botany.h"
#include "StarterCharacter.h"
#include "PlotFile.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Components/LocalFogVolumeComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformTime.h"
#include "HAL/IConsoleManager.h"
#include "UnrealClient.h"
#include "Modules/ModuleManager.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundWave.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, ZendGarden, "ZendGarden");

namespace
{
const TCHAR* const Tools[] = {TEXT("Oxeye daisy"), TEXT("Cosmos"), TEXT("Forest grass"),
    TEXT("Painted fern"), TEXT("Lavender"), TEXT("Water"), TEXT("Lift"), TEXT("Secateurs"), TEXT("Transplant")};
FString PlotPath() { return FPaths::ProjectSavedDir()/TEXT("SaveGames/InSeason.plot"); }
FVector Position(const TArray<TSharedPtr<FJsonValue>>& Row)
{
    return FVector(Row[2]->AsNumber(), Row[1]->AsNumber(), Row[3]->AsNumber()) * 100.;
}
}

AGardenMode::AGardenMode()
{
    const bool Legacy=FParse::Param(FCommandLine::Get(),TEXT("ZendLegacy")) || FParse::Param(FCommandLine::Get(),TEXT("ZendSmoke"));
    DefaultPawnClass=Legacy ? ASeasonPawn::StaticClass() : AStarterCharacter::StaticClass();
    HUDClass=Legacy ? AGardenHUD::StaticClass() : AStarterHUD::StaticClass();
}

ASeasonPawn::ASeasonPawn()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Garden")));
    Eye=CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(GetRootComponent());
    Eye->SetFieldOfView(76);
}

template<class T> T* ASeasonPawn::Part()
{
    T* C=NewObject<T>(this);
    C->SetMobility(EComponentMobility::Movable);
    C->SetupAttachment(GetRootComponent());
    C->RegisterComponent();
    return C;
}

ASeasonPawn::Batch* ASeasonPawn::MakeBatch(const FString& Key)
{
    const FString AssetKey=EnvironmentOnly&&Key==TEXT("Earth")?TEXT("StarterGround"):EnvironmentOnly&&Key.StartsWith(TEXT("Meadow"))?TEXT("Starter")+Key:Key;
    const FString Path=TEXT("/Game/InSeason/SM_")+AssetKey+TEXT(".SM_")+AssetKey;
    UStaticMesh* Mesh=LoadObject<UStaticMesh>(nullptr,*Path);
    if (!Mesh || !Mesh->GetMaterial(0))
    {
        UE_LOG(LogTemp,Error,TEXT("Run the garden importer. Missing %s"),*Path);
        return nullptr;
    }
    Batch* B=Part<Batch>();
    if(Key.StartsWith(TEXT("Valley"))){
        // Keep sunlight on the terrain without rendering the entire basin
        // again into shadow pages far beyond the playable garden.
        B->SetCastShadow(false);
    }
    if(Key.StartsWith(TEXT("Slope"))){
        B->SetCastShadow(false);
        B->SetWorldPositionOffsetDisableDistance(2500);
    }
    if(Key.StartsWith(TEXT("Sward"))){
        B->SetCastShadow(false);
        B->SetCullDistances(0,1050);
        B->SetWorldPositionOffsetDisableDistance(780);
    }
    if(Key.StartsWith(TEXT("Understory"))){
        B->SetCastShadow(false);
        B->SetCullDistances(0,540);
    }
    if(Key.StartsWith(TEXT("Thicket"))){
        B->InstanceMinDrawDistance=2600;
        B->SetCastShadow(false);
        B->SetWorldPositionOffsetDisableDistance(2500);
    }
    if(Key.StartsWith(TEXT("Distant"))){
        B->SetCullDistances(0,2600);
        // These fixed background stands need no per-frame shadow rebuild for canopy flutter.
        // Keep nearby plant shadows fully animated; stop distant canopy WPO beyond 25 metres.
        B->ShadowCacheInvalidationBehavior=EShadowCacheInvalidationBehavior::Rigid;
        B->SetWorldPositionOffsetDisableDistance(2500);
    }
    B->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    B->SetCanEverAffectNavigation(false);
    // Thin landscape cards already have screen-space lighting. Keep
    // thousands of them out of Lumen's off-screen scene representation.
    if(Key.StartsWith(TEXT("Slope"))||Key.StartsWith(TEXT("Sward"))||
       Key.StartsWith(TEXT("Understory"))||Key.StartsWith(TEXT("Thicket"))){
        B->SetAffectDistanceFieldLighting(false);
        B->SetAffectDynamicIndirectLighting(false);
        B->SetVisibleInRayTracing(false);
    }
    B->SetStaticMesh(Mesh);
    UMaterialInterface* Origin=Mesh->GetMaterial(0);
    auto& Mat=Surfaces.FindOrAdd(Origin->GetName());
    if (!Mat) Mat=UMaterialInstanceDynamic::Create(Origin,this);
    if(PersonalGarden&&Key==TEXT("Earth"))Mat->SetScalarParameterValue(TEXT("HomeGarden"),1.f);
    B->SetMaterial(0,Mat);
    if (Key==TEXT("Drop") || Key==TEXT("Ripple")) B->SetCastShadow(false);
    B->InstancingRandomSeed=156;
    return B;
}

bool ASeasonPawn::Build()
{
    FString Data;
    TSharedPtr<FJsonObject> Layout;
    if (!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Garden/layout.json")))
        || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Layout) || !Layout) return false;
    // Only these decorative species share the original placement list. Growable
    // foliage has its own batches. Avoid registering hundreds of empty components.
    const TSet<FString> BorderSpecies={TEXT("DaisyLeaf"),TEXT("CosmosLeaf"),TEXT("GrassLeaf"),TEXT("FernLeaf"),TEXT("LavenderLeaf")};
    TSet<FString> Unused;
    for(int K=0;K<Zend::PlantCount;++K)for(int S=0;S<3;++S){
        const FString Form=Zend::Botany::Form(K,S);
        const FString Leaves=Form+TEXT("Leaf");
        if(!BorderSpecies.Contains(Leaves)&&Leaves!=TEXT("SweetVioletLeaf")&&Leaves!=TEXT("SheepFescueLeaf")
            &&Leaves!=TEXT("SnowdropLeaf")&&Leaves!=TEXT("CrocusLeaf"))Unused.Add(Leaves);
        if(EnvironmentOnly)Unused.Add(Form+TEXT("Stem"));
    }
    for (const auto& Pair:Layout->GetObjectField(TEXT("surfaces"))->Values)
    {
        const FString Key(*Pair.Key);
        if(Key.StartsWith(TEXT("RootEarth"))||Unused.Contains(Key)||Key.EndsWith(TEXT("CrownLeaf"))||Key.EndsWith(TEXT("CrownStem")))continue;
        Batch* B=MakeBatch(Key);
        if (!B) return false;
        Beds.Add(Key,B);
    }
    TSharedPtr<FJsonObject> Scenery;
    if(!FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Garden/scenery.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Scenery))return false;
    for(const auto& Pair:Scenery->GetObjectField(TEXT("surfaces"))->Values){auto* B=MakeBatch(FString(*Pair.Key));if(!B)return false;Beds.Add(FString(*Pair.Key),B);}
    TMap<FString,TArray<FTransform>> Groups;
    for (const auto& Value:Layout->GetArrayField(TEXT("instances")))
    {
        const auto& Row=Value->AsArray();
        if (Row.Num()!=6) return false;
        const FString Key=Row[0]->AsString();
        if (!Beds.Contains(Key)) return false;
        if(Key==TEXT("Needle")||Key.StartsWith(TEXT("Hill")))continue;
        if(EnvironmentOnly) {
            const FVector At=Position(Row);
            if(Key.StartsWith(TEXT("Meadow")))continue;
            if(Key.StartsWith(TEXT("Slate")) && (FMath::Abs(At.X)>980||FMath::Abs(At.Y)>980) && Row[4]->AsNumber()>.8)continue;
            const bool GroundPlant=Key==TEXT("Needle") || Key==TEXT("GrassLeaf") || Key==TEXT("FernLeaf") || Key==TEXT("DaisyLeaf") || Key==TEXT("CosmosLeaf") || Key==TEXT("LavenderLeaf");
            if(GroundPlant){
                if(!Zend::Starter::WorkArea(At.X,At.Y)&&Zend::Starter::StaticClear(At.X,At.Y,22))
                    GroundCover.FindOrAdd(Key).Emplace(FRotator(0,-Row[5]->AsNumber(),0),At,FVector(Row[4]->AsNumber()));
                continue;
            }
            if((Key==TEXT("Lamp") || Key==TEXT("Glow")) && Zend::Starter::WorkArea(At.X,At.Y))continue;
        }
        // Bath and lantern assemblies now include their own water and glazing.
        if(Key!=TEXT("Pool")&&Key!=TEXT("Glow")){
            for(const auto& Piece:GardenParts(Key)){
                if(!Beds.Contains(Piece)){
                    auto* B=MakeBatch(Piece);
                    if(!B)return false;
                    Beds.Add(Piece,B);
                }
                FVector PieceScale(Row[4]->AsNumber());
                // The metre-based 104 x 88 m ground exchanges X and Y on import.
                if(EnvironmentOnly&&Key==TEXT("Earth"))
                    PieceScale*=FVector(Zend::Starter::HalfWidth/4400,Zend::Starter::HalfDepth/5200,1);
                Groups.FindOrAdd(Piece).Emplace(FRotator(0,-Row[5]->AsNumber(),0),Position(Row),PieceScale);
            }
        }
        if (Key==TEXT("Glow"))
        {
            auto* Light=Part<UPointLightComponent>();
            Light->SetWorldLocation(Position(Row)+FVector(0,0,72));
            Light->SetLightColor(FLinearColor(1,.49f,.16f));
            Light->SetAttenuationRadius(325);
            Light->SetCastShadows(false);
            Lamps.Add(Light);
        }
    }
    for(const auto& Value:Scenery->GetArrayField(TEXT("instances"))){
        const auto& R=Value->AsArray();const FString Key=R[0]->AsString();
        FVector At=Position(R),Scale(R[4]->AsNumber());
        // Move the foothills and their tree roots together beyond the new fence.
        if(EnvironmentOnly&&Key==TEXT("Valley0"))Scale*=FVector(3,4.2,1);
        if(EnvironmentOnly&&Key.StartsWith(TEXT("Distant")))At*=FVector(3,4.2,1);
        Groups.FindOrAdd(Key).Emplace(FRotator(0,-R[5]->AsNumber(),0),At,Scale);
    }
    if(EnvironmentOnly){
        // Frame each walk with irregular groves beyond the boundary.
        FRandomStream Grove(389);
        for(int Axis:{0,1})for(int Side:{-1,1})for(int I=0;I<53;++I){
            const float T=Grove.FRandRange(-5800,5800);
            const float D=Side*((Axis?Zend::Starter::HalfWidth:Zend::Starter::HalfDepth)+Grove.FRandRange(260,1400));
            const FVector At(Axis?D:T,Axis?T:D,-5);
            // Low, uneven windows between groups let the ridgeline show.
            const float Canopy=.81f+.225f*FMath::Cos(T*.0027f+Side+2*Axis);
            const float Scale=Grove.FRandRange(.53,1.41)*Canopy;
            const float Yaw=Grove.FRandRange(0,360);
            const int Kind=Grove.RandRange(0,2);
            for(const TCHAR* PartName:{TEXT("Bark"),TEXT("Leaf")})
                Groups.FindOrAdd(FString::Printf(TEXT("Distant%d%s"),Kind,PartName)).Emplace(FRotator(0,Yaw,0),At,FVector(Scale));
        }
        // Broken runs of stepping stones leave stretches of gravel between beds.
        FRandomStream Stone(139);
        for(int Axis=0;Axis<2;++Axis)for(int Side:{-1,1}){
            const int Count=Axis?14:17;
            for(int I=-Count;I<=Count;++I){
                const float Along=I*66.f,Across=Side*(Axis?1200.f:1000.f)+Stone.FRandRange(-6,6);
                const FVector At(Axis?Across:Along,Axis?Along:Across,-.35);
                if((I+Count)%9>=6||!Zend::Starter::StaticClear(At.X,At.Y,24))continue;
                const FString Key=FString::Printf(TEXT("Slate%d"),Stone.RandRange(0,4));
                Groups.FindOrAdd(Key).Emplace(FRotator(0,(Axis?90:0)+Stone.FRandRange(-13,13),0),At,
                    FVector(Stone.FRandRange(.8f,1.f),Stone.FRandRange(.69f,.91f),.7f));
            }
        }
        // Low companion drifts soften the outer rows. These follow the same
        // placement masks as the lawn and never become extra harvest targets.
        FRandomStream Border(1682);
        for(int I=Zend::Starter::InnerCount;!PersonalGarden&&I<Zend::Starter::ExhibitCount;++I){
            const auto Bed=Zend::Starter::Exhibit(I);
            const float Side=Border.FRand()>.5?1:-1;
            const float X=Bed.X+Side*(Bed.Width*.5f+72);
            const float Y=Bed.Y+Border.FRandRange(-60,60);
            for(int J=0;J<9;++J){
                const FVector At(X+Border.FRandRange(-22,22),Y+Border.FRandRange(-75,75),-.8);
                if(!Zend::Starter::StaticClear(At.X,At.Y,30)||Zend::Starter::BedGap(At.X,At.Y).Rail<32)continue;
                const TCHAR* Flower=I%3==0?TEXT("SweetVioletLeaf"):I%3==1?TEXT("SnowdropLeaf"):TEXT("CrocusLeaf");
                const FString Key=J%3==0?TEXT("SheepFescueLeaf"):Flower;
                Beds[Key]->SetCullDistances(0,1550);
                Beds[Key]->SetWorldPositionOffsetDisableDistance(880);
                GroundCover.FindOrAdd(Key).Emplace(FRotator(0,Border.FRandRange(0,360),0),At,FVector(Border.FRandRange(.60f,1.05f)));
            }
        }
        // All random choices precede masking so a moved chair only changes its own patch.
        FRandomStream R(963);
        for(int J=-155;J<155;++J)for(int I=-130;I<130;++I){
            const float X=I*40+R.FRandRange(3,37),Y=J*40+R.FRandRange(3,37);
            const float Lush=.5f+.23f*FMath::Sin(.015f*X+.01f*Y)+.16f*FMath::Cos(.027f*Y)+R.FRandRange(-.16f,.16f);
            const float Size=R.FRandRange(.72f,1.08f),Yaw=R.FRandRange(0,360);
            if(Lush<.13f||(!PersonalGarden&&(Zend::Starter::BedIndex(X,Y)>=0||Zend::Starter::BedGap(X,Y).Rail<41||
               Zend::Starter::Inside(X,Y,409,791,-641,-259)))||!Zend::Starter::StaticClear(X,Y,32,PersonalGarden))continue;
            const float Z=-1.f+.5f*FMath::Sin(.03f*Y+.01f*X)*FMath::Cos(.02f*X)+.4f*FMath::Sin(.05f*X-.02f*Y);
            const int Index=FMath::Clamp(int(Lush*5),0,4);
            GroundCover.FindOrAdd(FString::Printf(TEXT("Sward%d"),Index)).Emplace(FRotator(0,Yaw,0),FVector(X,Y,Z),FVector(Size,Size,Size*(.65f+.53f*Lush)));
        }
    }
    // The distant field uses the same roots, UVs and leaf tips as the near
    // surface. Near plants retain wind and full shadows along the path.
    for(const FString& Key:BorderSpecies){
        const FString FarKey=TEXT("Field")+Key;
        const int Edge=Key==TEXT("GrassLeaf")?300:450;
        auto* Far=Beds[FarKey];
        Far->InstanceMinDrawDistance=Edge;
        Far->SetCullDistances(0,Key==TEXT("GrassLeaf")?1750:2450);
        Far->SetWorldPositionOffsetDisableDistance(920);
        if(Key==TEXT("GrassLeaf")||Key==TEXT("FernLeaf"))Far->SetCastShadow(false);
        Far->ShadowCacheInvalidationBehavior=EShadowCacheInvalidationBehavior::Rigid;
        Beds[Key]->SetCullDistances(0,Edge);
        if(!EnvironmentOnly){
            auto Poses=Groups.FindRef(Key);
            Groups.Add(FarKey,MoveTemp(Poses));
        }
    }
    // Swap the full tessellation for a decimated stand on the same roots.
    for(int K=0;K<3;++K)for(const TCHAR* PartName:{TEXT("Bark"),TEXT("Leaf")}){
        const FString Suffix=FString::FromInt(K)+PartName;
        auto Trees=Groups.FindRef(TEXT("Distant")+Suffix);
        Groups.Add(TEXT("Thicket")+Suffix,MoveTemp(Trees));
    }
    for (auto& G:Groups) Beds[G.Key]->AddInstances(G.Value,false,true,false);
    if (!Groups.Contains(TEXT("MapleBark"))) return false;
    for (const auto& Value:Layout->GetArrayField(TEXT("forks")))
    {
        const auto& Row=Value->AsArray();
        if (Row.Num()!=4) return false;
        FString ID=FString::FromInt(int32(Row[0]->AsNumber()));
        if (!Beds.Contains(TEXT("MapleBark")+ID) || !Beds.Contains(TEXT("MapleLeaf")+ID)) return false;
        Forks.Add(ID);
        Perches.Add(Groups[TEXT("MapleBark")][0].TransformPosition(Position(Row))+FVector(0,0,3));
    }
    if(!EnvironmentOnly){
        Zend::Botany::FSurfaces Materials;
        for(int K=0;K<Zend::PlantCount;++K)for(int Stage=0;Stage<3;++Stage){
            const FString Form=Zend::Botany::Form(K,Stage);
            auto* Plants=MakeBatch(Form+TEXT("Leaf"));
            auto* Surface=Materials.Create(this,K,Stage,false);
            if(!Plants||!Surface)return false;
            Plants->SetMaterial(0,Surface);
            Plantings.Add(Plants);
            if(auto* Trunk=Beds.FindRef(Form+TEXT("Stem"))){
                auto* Bark=Materials.Create(this,K,Stage,true);
                if(!Bark)return false;
                Trunk->SetMaterial(0,Bark);
            }
            const FString Species=UTF8_TO_TCHAR(Zend::PlantKeys[K]);
            if(Zend::Botany::Fruit(Species)||Zend::Botany::Flowers(Species)){
                const FString Extra=Form+(Zend::Botany::Fruit(Species)?TEXT("Peel"):TEXT("Floret"));
                auto* Layer=MakeBatch(Extra);
                if(!Layer)return false;
                Beds.Add(Extra,Layer);
            }
        }
    }
    return Forks.Num()==4 && Beds.Contains(TEXT("Wet")) && Beds.Contains(TEXT("Drop"))
        && Beds.Contains(TEXT("Wren")) && Beds.Contains(TEXT("Ripple"))
        && Beds.Contains(TEXT("PortWing")) && Beds.Contains(TEXT("StarboardWing"));
}

void ASeasonPawn::DressLawn(const Zend::Starter::Garden& Plot)
{
    using namespace Zend::Starter;
    // A tuft never reaches into a bed. Only free plantings can clear it.
    TArray<const Plant*> Outside;
    for(const auto& P:Plot.Current.Plants)if(Plot.FixedBed(P.X,P.Y)<0||SolidCrop(P.Kind))Outside.Add(&P);
    // Watering, growing and opening the shop leave the ground unchanged.
    // Cache the exact exclusions (including user paths) rather than hashing the save.
    TArray<FVector4> Mask;
    Mask.Emplace(Plot.Current.Paths.size(),Plot.Current.Props.size(),Outside.Num(),0);
    for(const auto& Path:Plot.Current.Paths)Mask.Emplace(Path.X,Path.Y,Path.Width,0);
    for(const auto& O:Plot.Current.Props)Mask.Emplace(O.X,O.Y,ExtentX(O),ExtentY(O));
    for(const auto* P:Outside)Mask.Emplace(P->X,P->Y,P->Kind,P->Wild&&P->Cuts>=3?1:0);
    if(LawnMask==Mask&&LastGround==Plot.Current.Ground.Tiles)return;
    LastGround=Plot.Current.Ground.Tiles;
    LawnMask=MoveTemp(Mask);
    for(const auto& Group:GroundCover){
        TArray<FTransform> Shown;
        const bool Lawn=Group.Key.StartsWith(TEXT("Sward"));
        for(const auto& Pose:Group.Value){
            const auto At=Pose.GetLocation();
            const float Radius=Lawn?40.f:55.f*Pose.GetScale3D().X;
            if(Plot.OnPath(At.X,At.Y,Lawn?26:6))continue;
            if(!LastGround.empty()){
                const float Pad=Lawn?25:15;
                bool Worked=false;
                for(float A:{-Pad,0.f,Pad})for(float B:{-Pad,0.f,Pad})
                    if(Plot.Current.Ground.At(At.X+A,At.Y+B))Worked=true;
                if(Worked)continue;
            }
            bool Clear=true;
            for(const auto& O:Plot.Current.Props)if(Covers(O,At.X,At.Y,Radius)){Clear=false;break;}
            if(Clear)for(const auto* Item:Outside){const auto& P=*Item;
                if(P.Wild&&P.Cuts>=3)continue;
                if(FMath::Square(Radius+(SolidCrop(P.Kind)?Crown(P.Kind):10.f))>Zend::Distance2(At.X,At.Y,P.X,P.Y)){Clear=false;break;}
            }
            if(Clear)Shown.Add(Pose);
        }
        if(Lawn){
            auto* Herbs=Beds[TEXT("Understory")+Group.Key.Right(1)];
            TArray<FTransform> Rosettes;
            for(const auto& Pose:Shown){
                const FVector At=Pose.GetLocation();
                if((FMath::RoundToInt(At.X)+FMath::RoundToInt(At.Y))%3==0)Rosettes.Add(Pose);
            }
            Herbs->ClearInstances();
            if(Rosettes.Num())Herbs->AddInstances(Rosettes,false,false,false);
        }
        if(auto* Far=Beds.FindRef(TEXT("Field")+Group.Key)){
            Far->ClearInstances();
            if(Shown.Num())Far->AddInstances(Shown,false,false,false);
        }
        auto* BatchMesh=Beds[Group.Key];
        BatchMesh->ClearInstances();
        if(Shown.Num())BatchMesh->AddInstances(Shown,false,false,false);
    }
}

void ASeasonPawn::BeginPlay()
{
    Super::BeginPlay();
    SetActorTransform(FTransform::Identity);
    Eye->SetWorldLocationAndRotation(Feet+FVector(0,0,154),View);
    Smoke=EnvironmentOnly || FParse::Param(FCommandLine::Get(),TEXT("ZendSmoke"));
    if (!EnvironmentOnly && Smoke && FParse::Param(FCommandLine::Get(),TEXT("ZendCapture")))
    {
        FString Run;
        if (!FParse::Value(FCommandLine::Get(),TEXT("ZendRun="),Run)
            || !Run.StartsWith(TEXT("verify-")) || Run.Len()!=15 ||
            Run.Right(8).Contains(TEXT("/")) || Run.Right(8).Contains(TEXT("\\")))
        {
            UE_LOG(LogTemp,Error,TEXT("Invalid capture directory"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        StudyFolder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/Run);
        Quiet=true;
    }
    if (!Build())
    {
        UE_LOG(LogTemp,Error,TEXT("Failed to load In Season layout or assets"));
        if (Smoke) FPlatformMisc::RequestExit(false);
        return;
    }
    Atmosphere=Part<USkyAtmosphereComponent>();
    Atmosphere->SetMieAnisotropy(.79f);
    Atmosphere->SetRayleighScatteringScale(.039f);
    // The atmosphere supplies the clear sky. A depth-tested shell above
    // the summits composites the optically integrated cloud field.
    auto* Shell=Part<UStaticMeshComponent>();
    auto* Sphere=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    auto* CloudSource=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_CloudLight.M_CloudLight"));
    if(CloudSource&&Sphere){
        Shell->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Shell->SetCanEverAffectNavigation(false);
        Shell->SetCastShadow(false);
        Shell->SetStaticMesh(Sphere);
        Shell->SetWorldScale3D(FVector(9000));
        Shell->SetTranslucentSortPriority(-100);
        CloudMaterial=UMaterialInstanceDynamic::Create(CloudSource,this);
        Shell->SetMaterial(0,CloudMaterial);
    }else UE_LOG(LogTemp,Error,TEXT("Missing garden sky assets"));
    Sun=Part<UDirectionalLightComponent>();
    if(auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_ValleyCloud.M_ValleyCloud"))){
        ValleyCloud=UMaterialInstanceDynamic::Create(Material,this);
        auto* Deck=Part<UVolumetricCloudComponent>();
        Deck->SetMaterial(ValleyCloud);
        Deck->SetLayerBottomAltitude(.79f);
        Deck->SetLayerHeight(.84f);
        Deck->SetTracingStartMaxDistance(32.f);
        Deck->SetTracingMaxDistance(18.f);
        // The filtered lower deck has no features finer than a ray step.
        Deck->SetViewSampleCountScale(.44f);
        Deck->SetShadowViewSampleCountScale(.24f);
        Deck->SetReflectionViewSampleCountScale(.16f);
        Deck->SetStopTracingTransmittanceThreshold(.036f);
        Sun->bCastCloudShadows=true;
        Sun->CloudShadowExtent=4.f;
        Sun->CloudShadowStrength=.49f;
        Sun->CloudShadowMapResolutionScale=.50f;
        Sun->CloudShadowRaySampleCountScale=.375f;
        Sun->MarkRenderStateDirty();
    }else UE_LOG(LogTemp,Error,TEXT("Missing valley cloud volume"));
    Sun->SetAtmosphereSunLight(true);
    Sun->SetLightSourceAngle(.72f);
    // Trace the final few centimetres under leaf margins without long halos.
    Sun->ContactShadowLengthInWS=true;
    Sun->ContactShadowLength=4.f;
    Sun->ContactShadowCastingIntensity=.55f;
    Sun->ContactShadowNonCastingIntensity=.22f;
    Mist=Part<UExponentialHeightFogComponent>();
    Mist->SetFogHeightFalloff(.31f);
    Mist->SetDirectionalInscatteringStartDistance(3600.f);
    Mist->SetFogMaxOpacity(.91f);
    Mist->SetVolumetricFog(true);
    Mist->SetVolumetricFogDistance(8400.f);
    Mist->SetVolumetricFogScatteringDistribution(.62f);
    Mist->SetVolumetricFogAlbedo(FColor(215,227,238));
    for(int I=0;I<7;++I){
        auto* Haze=Part<ULocalFogVolumeComponent>();
        Haze->SetWorldScale3D(FVector(4.8f+I%3));
        Haze->SetFogAlbedo(FLinearColor(.71f,.80f,.87f));
        Haze->SetHeightFogFalloff(3.6f);
        Haze->SetFogPhaseG(.24f);
        Vapour.Add(Haze);
    }
    Bounce=Part<USkyLightComponent>();
    Bounce->SetMobility(EComponentMobility::Movable);
    auto Loop=[this](const FString& Key)
    {
        auto* Sound=Part<UAudioComponent>();
        Sound->SetVolumeMultiplier(0.001f);
        if (auto* Wave=LoadObject<USoundWave>(nullptr,*(TEXT("/Game/InSeason/")+Key+TEXT(".")+Key)))
        {
            Sound->SetSound(Wave);
            Sound->Play();
        }
        return Sound;
    };
    DaySound=Loop(TEXT("day"));
    NightSound=Loop(TEXT("night"));
    RainSound=Loop(TEXT("rain"));
    Birds=Loop(TEXT("bath_birds"));
    FString Text;
    if (!Smoke && IFileManager::Get().FileExists(*PlotPath()))
    {
        ProtectSave=!FFileHelper::LoadFileToString(Text,*PlotPath()) ||
            !Zend::Decode(TCHAR_TO_UTF8(*Text),Garden.Current);
    }
    Landing=Departure=FVector(-95,-126,99.5);
    Ready=true;
    Refresh();
    Sky();
}

void ASeasonPawn::SetEnvironment(int Day,bool Rain,bool Dusk,unsigned Cut,const FVector& Observer,bool Sitting)
{
    Feet=Observer;Seated=Sitting;Eye->SetWorldLocation(Observer+FVector(0,0,154));
    if (!Ready) return;
    const int Season=((Day-1)/12)%4;
    if (Garden.Current.Season!=Season || Garden.Current.Rain!=Rain || Garden.Current.Dusk!=Dusk || Garden.Current.Cut!=Cut)
    {
        Garden.Current.Season=Season;Garden.Current.Day=Day;Garden.Current.Rain=Rain;Garden.Current.Dusk=Dusk;Garden.Current.Cut=Cut;
        Refresh();Sky();
    }
}

void ASeasonPawn::Save()
{
    if (!Dirty || ProtectSave || Smoke) return;
    const FString File=PlotPath(), Temp=File+TEXT(".tmp");
    auto& Files=IFileManager::Get();
    Files.MakeDirectory(*FPaths::GetPath(File),true);
    const auto Bytes=Zend::Encode(Garden.Current);
    if (FFileHelper::SaveStringToFile(UTF8_TO_TCHAR(Bytes.c_str()),*Temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
        && Files.Move(*File,*Temp,true))
        Dirty=false;
    else { Hint(TEXT("Could not save this visit")); SaveIn=10; }
}

void ASeasonPawn::EndPlay(const EEndPlayReason::Type Reason)
{
    Save();
    Super::EndPlay(Reason);
}

void ASeasonPawn::Hint(const FString& Text)
{
    Message=Text;
    MessageTime=3;
}

void ASeasonPawn::Changed(bool AnimateGrowth)
{
    Dirty=true;
    SaveIn=.65f;
    if (AnimateGrowth) GrowthMotion.Begin(Garden.Current.Flowers);
    Refresh(AnimateGrowth);
}

void ASeasonPawn::Sky()
{
    const auto& P=Garden.Current;
    const bool Late=P.Dusk;
    const float SunHeight=P.Season==3 ? -19.f : P.Season==1 ? -48.f : -35.f;
    if(CloudMaterial){
        CloudMaterial->SetScalarParameterValue(TEXT("Rain"),P.Rain?1.f:0.f);
        CloudMaterial->SetScalarParameterValue(TEXT("Dusk"),Late?1.f:0.f);
    }
    if(ValleyCloud)ValleyCloud->SetScalarParameterValue(TEXT("Rain"),P.Rain?1.f:0.f);
    for(auto* Haze:Vapour){
        Haze->SetHeightFogExtinction(P.Rain?.51f:Late?.38f:.098f);
        Haze->SetRadialFogExtinction(P.Rain?.14f:.031f);
    }
    Mist->SetVolumetricFogExtinctionScale(P.Rain?1.1f:Late?1.23f:.74f);
    Sun->SetVolumetricScatteringIntensity(P.Rain?.65f:Late?1.76f:1.16f);
    Atmosphere->SetSkyLuminanceFactor(Late?FLinearColor(1.52f,1.24f,1.43f):
        P.Rain?FLinearColor(.89f,.94f,1.f):FLinearColor(.56f,.76f,1.05f));
    Atmosphere->SetMieScatteringScale(P.Rain?.009f:Late?.006f:.0027f);
    Sun->SetWorldRotation(FRotator(Late?-11.f:SunHeight,Late?-118:-67,0));
    Sun->SetIntensity((Late?4.95f:8.1f)*(P.Rain?.49f:1.f));
    Sun->SetLightColor(Late?FLinearColor(1,.62f,.39f):
        P.Rain?FLinearColor(.86f,.94f,1):FLinearColor(1,.901f,.767f));
    Mist->SetStartDistance(P.Rain?320:1190);
    Mist->SetFogDensity(P.Rain?.044f:Late?.017f:.0105f);
    Mist->SetFogInscatteringColor(Late?FLinearColor(.31f,.265f,.415f):
        P.Rain?FLinearColor(.57f,.68f,.72f):FLinearColor(.45f,.615f,.76f));
    Mist->SetDirectionalInscatteringColor(Late?FLinearColor(.63f,.22f,.062f):FLinearColor(.128f,.112f,.092f));
    Bounce->SetIntensity(Late?1.63f:P.Rain?1.58f:1.24f);
    Bounce->RecaptureSky();
    for (auto* Lamp:Lamps) Lamp->SetIntensity(Late ? 800.f : 0.f);
    for (auto& Pair:Surfaces)
    {
        auto* M=Pair.Value.Get();
        const FString& Key=Pair.Key;
        FLinearColor Tint=FLinearColor::White;
        if(Key.EndsWith(TEXT("Leaf")) || Key==TEXT("M_Turf")){
            M->SetScalarParameterValue(TEXT("Roughness"),.91f);
            Tint=Key==TEXT("M_Turf")?FLinearColor(.62f,.72f,.52f):FLinearColor(.8f,.84f,.78f);
        }
        if (Key==TEXT("M_Glow")) M->SetScalarParameterValue(TEXT("Light"),Late ? 4.f : .04f);
        if (Key==TEXT("M_Slate") || Key==TEXT("M_Granite") || Key==TEXT("M_Oak") || Key==TEXT("M_Cedar"))
        {
            M->SetScalarParameterValue(TEXT("Roughness"),P.Rain ? .19f : (Key==TEXT("M_Slate") ? .4f : .62f));
            if(Key==TEXT("M_Cedar"))Tint=FLinearColor(.74f,.7f,.68f);
            if (P.Rain) Tint=FLinearColor(.58f,.62f,.65f);
        }
        if(Key==TEXT("M_Ground")||Key==TEXT("M_Forest")||Key==TEXT("M_Soil")||Key==TEXT("M_Loam")||Key==TEXT("M_Gravel")){
            M->SetScalarParameterValue(TEXT("Roughness"),P.Rain?.64f:(Key==TEXT("M_Loam")?1.23f:Key==TEXT("M_Ground")?1.18f:.85f));
            if(Key==TEXT("M_Ground"))Tint=FLinearColor(.70f,.84f,.705f);
            if(P.Rain)Tint*=FLinearColor(.64f,.70f,.64f);
            else if(P.Season==3)Tint=FLinearColor(.89f,.88f,.86f);
        }
        if(Key==TEXT("M_Summit")){
            M->SetScalarParameterValue(TEXT("Roughness"),.94f);
            Tint=Late?FLinearColor(.73f,.69f,.77f):FLinearColor(.62f,.695f,.825f);
            if(P.Rain)Tint*=FLinearColor(.68f,.74f,.82f);
        }
        if(Key==TEXT("M_Ridge")){
            M->SetScalarParameterValue(TEXT("Roughness"),.91f);
            Tint=Late?FLinearColor(.78f,.74f,.86f):FLinearColor(.57f,.62f,.71f);
        }
        if(Key==TEXT("M_HillsideLeaf"))Tint=P.Season==2?FLinearColor(1.1f,.91f,.6f):FLinearColor(.46f,.65f,.61f);
        if(Key==TEXT("M_Distant2Leaf")&&P.Season==2)Tint=FLinearColor(1.8f,1.1f,.34f);
        if (Key==TEXT("M_Meadow") || Key==TEXT("M_Turf") || Key==TEXT("M_GrassLeaf"))
        {
            if (P.Season==1) Tint=FLinearColor(.81f,.94f,.74f);
            if (P.Season==2) Tint=FLinearColor(1.23f,.73f,.44f);
            if (P.Season==3) Tint=FLinearColor(.94f,.82f,.79f);
        }
        if (Key==TEXT("M_MapleLeaf") || Key==TEXT("M_CherryLeaf") || Key==TEXT("M_WillowLeaf"))
        {
            if (P.Season==1) Tint=FLinearColor(.81f,1.2f,.81f);
            if (P.Season==2) Tint=FLinearColor(2.9f,.63f,.24f);
        }
        M->SetVectorParameterValue(TEXT("Tint"),Tint);
    }
    DaySound->AdjustVolume(2,Late ? .001f : .48f);
    NightSound->AdjustVolume(2,Late ? .52f : .001f);
    RainSound->AdjustVolume(1.5f,P.Rain ? .58f : .001f);
}

void ASeasonPawn::RenderPlants()
{
    if(EnvironmentOnly)return;
    TArray<TArray<FTransform>> Transforms; Transforms.SetNum(Plantings.Num());
    for (int32 I=0; I<int32(Garden.Current.Flowers.size()); ++I)
    {
        const auto& F=Garden.Current.Flowers[I];
        const float Growth=Grown ? 1.f : GrowthMotion.Shown[I];
        const auto Blend=Grown ? Zend::GrowthMotion::Settled(1) : GrowthMotion.Weights(I);
        for (int32 Stage=0;Stage<3;++Stage) if (Blend[Stage]>.00001f)
        {
            const int32 BatchIndex=F.Kind*3+Stage;
            Transforms[BatchIndex].Emplace(FRotator(0,F.X*2.3+F.Y,0),FVector(F.X,F.Y,0),FVector(Growth*Zend::GrowthMotion::FormScale(Blend[Stage])));
        }
    }
    for (int32 I=0;I<Plantings.Num();++I)
    {
        const FString Form=Zend::Botany::Form(I/3,I%3);
        for(auto* B:{Plantings[I],Beds.FindRef(Form+TEXT("Stem")),Beds.FindRef(Form+TEXT("Peel")),Beds.FindRef(Form+TEXT("Floret"))}){
            if(!B)continue;
            if (B->GetInstanceCount()!=Transforms[I].Num()){
                B->ClearInstances();
                if (!Transforms[I].IsEmpty()) B->AddInstances(Transforms[I],false,false,false);
            }else if (!Transforms[I].IsEmpty()) B->BatchUpdateInstancesTransforms(0,Transforms[I],false,true,false);
        }
    }
}

void ASeasonPawn::Refresh(bool KeepGrowth)
{
    const auto& P=Garden.Current;
    if (!KeepGrowth || GrowthMotion.Shown.size()!=P.Flowers.size()) GrowthMotion.Snap(P.Flowers);
    RenderPlants();
    auto* Wet=Beds[TEXT("Wet")]; Wet->ClearInstances();
    for (const auto& F:P.Flowers) if (F.Watered)
        Wet->AddInstance(FTransform(FRotator(0,F.X*2.3+F.Y,0),FVector(F.X,F.Y,0),FVector(.58)));
    const bool Leaves=P.Season!=3;
    // Established flowering borders rest in winter; player plants remain visible and editable.
    for (const TCHAR* Key:{TEXT("DaisyLeaf"),TEXT("CosmosLeaf"),TEXT("LavenderLeaf"),TEXT("FieldDaisyLeaf"),TEXT("FieldCosmosLeaf"),TEXT("FieldLavenderLeaf")})
        Beds[Key]->SetVisibility(Leaves);
    for (const TCHAR* Key:{TEXT("CherryLeaf"),TEXT("WillowLeaf"),TEXT("MapleLeaf"),TEXT("Distant2Leaf"),TEXT("Thicket2Leaf")})
        Beds[Key]->SetVisibility(Leaves);
    for (int32 I=0; I<Forks.Num(); ++I)
    {
        const bool Show=!(P.Cut & (1u<<I)) && Preview!=I;
        Beds[TEXT("MapleBark")+Forks[I]]->SetVisibility(Show);
        Beds[TEXT("MapleLeaf")+Forks[I]]->SetVisibility(Show && Leaves);
    }
}

void ASeasonPawn::Visit(float Delta)
{
    // Choose the next stop only at take-off. Reroute immediately if a limb is lost.
    const int32 Perch=Garden.Perch();
    BirdShy=Zend::BirdDisturbed(BirdShy,Feet.X,Feet.Y,Seated);
    const bool Lost=Stop>=0 && (Garden.Current.Cut & (1u<<Stop));
    const bool Retreat=BirdShy && Stop!=-2;
    if (Lost || Retreat || (Rest<=0 && !(BirdShy && Stop==-2)))
    {
        // Continue from the current flight position if a perch disappears or a visitor approaches.
        Departure=BirdPositionValid ? BirdPosition : Landing;
        Stop=BirdShy ? -2 : (Stop==-1 && Perch>=0) ? Perch : (Stop==-1 ? -2 : -1);
        Landing=Stop>=0 ? Perches[Stop] : Stop==-1 ? FVector(-95,-38,99.5) : FVector(244,130,270);
        Flight=0;
        Rest=FMath::FRandRange(7.f,15.f);
    }
    Rest-=Delta;
    Flight=FMath::Min(1.f,Flight+Delta*.74f);
    FVector At=FMath::Lerp(Departure,Landing,double(Flight));
    At.Z+=FMath::Sin(Flight*UE_PI)*112;
    if (Flight==1 && Rest>2) At.Z+=.8*FMath::Max(0.f,FMath::Sin(Clock*4));
    BirdPosition=At;
    BirdPositionValid=true;
    const double Facing=Flight<1 ? (Landing-Departure).Rotation().Yaw : (Stop==-1 ? -96 : -78)+18*FMath::Sin(Clock*1.4);
    auto* Bird=Beds[TEXT("Wren")];
    const FTransform Pose(FRotator(0,Facing,0),At,FVector(1.25));
    if (!Bird->GetInstanceCount()) Bird->AddInstance(Pose);
    else Bird->UpdateInstanceTransform(0,Pose,false,true,false);
    for (const int Side:{-1,1})
    {
        auto* Wing=Beds[Side<0 ? TEXT("PortWing") : TEXT("StarboardWing")];
        Wing->SetVisibility(Flight<1);
        if (Flight>=1) continue;
        const float Spread=FMath::Clamp(FMath::Sin(Flight*UE_PI)*4.f,.04f,1.f);
        const FTransform Hinge(FRotator(0,0,Side*54*FMath::Sin(Clock*55)),
                               FVector(.3,Side*1.4,5.3),FVector(1,Spread,1));
        if (!Wing->GetInstanceCount()) Wing->AddInstance(Hinge*Pose);
        else Wing->UpdateInstanceTransform(0,Hinge*Pose,false,true,false);
    }
    const bool Drinking=Stop==-1 && Flight==1;
    Birds->SetVolumeMultiplier(Drinking ? .21f : .001f);
    auto* Wave=Beds[TEXT("Ripple")];
    Wave->SetVisibility(Drinking || Garden.Current.Rain);
    const float Phase=FMath::Fmod(Clock*.61f,1.f);
    const double Size=.08+.9*Phase;
    Surfaces[TEXT("M_Ripple")]->SetScalarParameterValue(TEXT("WaveOpacity"),
        .24f*(1.f-Phase)*(1.f-Phase)*FMath::Min(1.f,Phase*12.f));
    const FTransform Ring(FRotator::ZeroRotator,FVector(-95,-83,96.6),FVector(Size));
    if (!Wave->GetInstanceCount()) Wave->AddInstance(Ring);
    else Wave->UpdateInstanceTransform(0,Ring,false,true,true);

    auto* Drops=Beds[TEXT("Drop")];
    Drops->SetVisibility(Garden.Current.Rain);
    if (!Garden.Current.Rain) return;
    const FVector Here=Eye->GetComponentLocation();
    constexpr int Count=420;
    TArray<FTransform> Rain;
    Rain.Reserve(Count);
    for (int I=0; I<Count; ++I)
    {
        const float Z=510-FMath::Fmod(Clock*654+I*131,510.f);
        const double X=std::floor((Here.X-((I*733)%1141)+570)/1141.)*1141+((I*733)%1141)-Z*.06;
        const double Y=std::floor((Here.Y-((I*199)%1061)+530)/1061.)*1061+((I*199)%1061);
        Rain.Emplace(FRotator(0,0,0),FVector(X,Y,Z),FVector(.63,.63,1));
    }
    if (!Drops->GetInstanceCount()) Drops->AddInstances(Rain,false,false,false);
    else Drops->BatchUpdateInstancesTransforms(0,Rain,false,true,true);
}

void ASeasonPawn::Look(float Delta,APlayerController* PC)
{
    float DX,DY;
    PC->GetInputMouseDelta(DX,DY);
    View.Yaw+=DX*.145;
    View.Pitch=FMath::Clamp(View.Pitch+DY*.145,-86.,86.);
    if (PC->WasInputKeyJustPressed(EKeys::B))
    {
        Seated=!Seated;
        if (Seated) { WalkView=View; View=FRotator(-6,62,0); }
        else View=WalkView;
        Hint(Seated ? TEXT("B   Return to your walk") : TEXT("Back on the path"));
    }
    const bool Kneeling=!Seated && PC->IsInputKeyDown(EKeys::LeftControl);
    EyeHeight=FMath::FInterpTo(EyeHeight,Kneeling ? 62.f : 154.f,Delta,8.f);
    Eye->SetFieldOfView(FMath::FInterpTo(Eye->FieldOfView,Kneeling ? 58.f : 76.f,Delta,8.f));
    if (!Seated)
    {
        auto Held=[PC](FKey K){return PC->IsInputKeyDown(K) ? 1. : 0.;};
        const FVector Direction(Held(EKeys::W)-Held(EKeys::S),Held(EKeys::D)-Held(EKeys::A),0);
        const FVector Step=FRotator(0,View.Yaw,0).RotateVector(Direction.GetSafeNormal())*((Kneeling ? 65.f : 165.f)*Delta);
        if (Zend::Open(Feet.X+Step.X,Feet.Y)) Feet.X+=Step.X;
        if (Zend::Open(Feet.X,Feet.Y+Step.Y)) Feet.Y+=Step.Y;
    }
    Eye->SetWorldLocationAndRotation(Seated ? FVector(65,-280,119) : Feet+FVector(0,0,EyeHeight),View);
    const FVector From=Eye->GetComponentLocation(), Ray=View.Vector();
    Reach=Ray.Z<-.22;
    if (Reach)
    {
        Target=From-Ray*(From.Z/Ray.Z);
        Reach=FVector::Dist(From,Target)<570;
    }
    float Along[4],Side[4];
    for (int I=0; I<4; ++I)
    {
        const FVector V=Perches[I]-From;
        Along[I]=FVector::DotProduct(V,Ray);
        Side[I]=(V-Ray*Along[I]).Size();
    }
    Focus=Garden.Aim(Along,Side,Focus);
}

void ASeasonPawn::Tend(APlayerController* PC)
{
    auto Tap=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if (Tap(EKeys::H)) Quiet=!Quiet;
    if (Tap(EKeys::F1)) { Quiet=false; Guide=Guide>0 ? 0 : 25; }
    const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,
                       EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
    for (int I=0; I<9; ++I) if (Tap(Keys[I]))
    { Moving=-1; Refresh(); Tool=I; if (I<5) SelectedSeed=I; Stroke=false; StrokeTargetValid=false; Quiet=false; }
    if (Tap(EKeys::LeftBracket) || Tap(EKeys::RightBracket))
    {
        SelectedSeed=(SelectedSeed+(Tap(EKeys::RightBracket)?1:Zend::PlantCount-1))%Zend::PlantCount;
        Moving=-1; Tool=0; Stroke=false; StrokeTargetValid=false; Quiet=false; Refresh();
        Hint(FString::Printf(TEXT("%s    [ / ]  Browse 25 plants"),UTF8_TO_TCHAR(Zend::PlantNames[SelectedSeed])));
    }
    if (Moving>=0 && (Quiet || Tap(EKeys::B) || Tap(EKeys::RightMouseButton) || Tap(EKeys::Escape)
        || Tap(EKeys::Z) || Tap(EKeys::G) || Tap(EKeys::R) || Tap(EKeys::T) || Tap(EKeys::C)))
    { Moving=-1; Refresh(); Hint(TEXT("Transplant cancelled")); return; }
    const bool Show=!Quiet && Tool!=8 && PC->IsInputKeyDown(EKeys::RightMouseButton);
    const int NextPreview=Show && Tool==7 ? Focus : -1;
    const bool NextGrown=Show && Tool<5;
    if (NextPreview!=Preview || NextGrown!=Grown)
    {
        Preview=NextPreview;
        Grown=NextGrown;
        Refresh(true);
    }
    if (Quiet || Show || PC->WasInputKeyJustReleased(EKeys::RightMouseButton))
    {
        Stroke=false; StrokeTargetValid=false;
        return;
    }
    auto& P=Garden.Current;
    if (Tap(EKeys::Z))
    {
        if (Garden.Undo()) { Changed(); Sky(); Hint(TEXT("Undone")); }
        Stroke=false; StrokeTargetValid=false;
        return;
    }
    if (Tap(EKeys::G) || Tap(EKeys::R) || Tap(EKeys::T) || Tap(EKeys::C))
    {
        if (Tap(EKeys::G)) Garden.Morning();
        else
        {
            Garden.Before();
            if (Tap(EKeys::R)) P.Rain=!P.Rain;
            else if (Tap(EKeys::T)) P.Dusk=!P.Dusk;
            else P.Season=(P.Season+1)%4;
        }
        Changed(Tap(EKeys::G));
        Sky();
        Stroke=false; StrokeTargetValid=false;
        return;
    }
    if (!PC->IsInputKeyDown(EKeys::LeftMouseButton)) { Stroke=false; StrokeTargetValid=false; return; }
    if (Tool==7)
    {
        if (Tap(EKeys::LeftMouseButton) && Garden.Prune(Focus))
        {
            Changed();
            Hint(TEXT("Bough removed    Z   Undo"));
        }
        return;
    }
    if (Tool==8)
    {
        if (!Tap(EKeys::LeftMouseButton) || Seated || !Reach) return;
        if (Moving<0)
        {
            Refresh();
            Moving=Garden.Nearest(Target.X,Target.Y,46);
            Hint(Moving>=0 ? TEXT("Choose open soil    Click to settle    RMB to cancel") : TEXT("Choose a plant you added"));
        }
        else if (Garden.Move(Moving,Target.X,Target.Y))
        { Moving=-1; Changed(); Hint(TEXT("Settled with its growth and water    Z   Undo")); }
        else Hint(TEXT("Choose open soil with room to grow"));
        return;
    }
    if (Seated || !Reach) { StrokeTargetValid=false; return; }
    bool Did=false;
    if (Tool<=5)
    {
        const FVector Start=StrokeTargetValid ? StrokeTarget : Target;
        Did=Garden.Sweep(Start.X,Start.Y,Target.X,Target.Y,SelectedSeed,!Stroke,Tool==5);
        StrokeTarget=Target;
        StrokeTargetValid=true;
    }
    else if (Tap(EKeys::LeftMouseButton)) Did=Garden.Lift(Target.X,Target.Y);
    if (Did) { Stroke=true; Changed(); }
    else if (!Stroke && Tap(EKeys::LeftMouseButton))
        Hint(Tool<5 ? TEXT("Try open soil, away from the path") : TEXT("Aim at a plant you added"));
}

void ASeasonPawn::MovePreview()
{
    if (Moving<0 || Moving>=int(Garden.Current.Flowers.size())) return;
    const auto& F=Garden.Current.Flowers[Moving];
    const bool Valid=!Seated && Reach && Garden.CanMove(Moving,Target.X,Target.Y);
    const FVector At=Valid ? FVector(Target.X,Target.Y,0) : FVector(F.X,F.Y,0);
    const FRotator Twist(0,F.X*2.3+F.Y,0);
    const auto Blend=GrowthMotion.Weights(Moving);
    for (int32 Stage=0;Stage<3;++Stage) if (Blend[Stage]>.00001f)
    {
        int32 Instance=0;
        for (int32 I=0;I<Moving;++I)
        {
            const auto& Other=Garden.Current.Flowers[I];
            if (Other.Kind==F.Kind && GrowthMotion.Weights(I)[Stage]>.00001f) ++Instance;
        }
        const FString Form=Zend::Botany::Form(F.Kind,Stage);
        for(auto* B:{Plantings[F.Kind*3+Stage],Beds.FindRef(Form+TEXT("Stem")),Beds.FindRef(Form+TEXT("Peel")),Beds.FindRef(Form+TEXT("Floret"))})
            if(B)B->UpdateInstanceTransform(Instance,FTransform(Twist,At,FVector(F.Growth*Zend::GrowthMotion::FormScale(Blend[Stage]))),false,true,true);
    }
    if (F.Watered)
    {
        int32 WetInstance=0;
        for (int32 I=0; I<Moving; ++I) if (Garden.Current.Flowers[I].Watered) ++WetInstance;
        Beds[TEXT("Wet")]->UpdateInstanceTransform(WetInstance,FTransform(Twist,At,FVector(.58)),false,true,true);
    }
}

void ASeasonPawn::Tick(float Seconds)
{
    Super::Tick(Seconds);
    if (!Ready) return;
    const float Delta=FMath::Min(Seconds,.08f);
    Clock+=Delta;
    const float Drift=WindOverride>=0?WindOverride:StillSky?0.f:Clock;
    for(int I=0;I<Vapour.Num();++I){
        const float A=I*.8976f+.13f;
        Vapour[I]->SetWorldLocation(FVector(8100*FMath::Cos(A)+783*FMath::Sin(Drift*.027f+I),
            7180*FMath::Sin(A)+446*FMath::Cos(Drift*.034f+I),-260+65*I));
    }
    if(!WindCollection)WindCollection=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/InSeason/GardenWind.GardenWind"));
    if(WindCollection){auto* W=GetWorld()->GetParameterCollectionInstance(WindCollection);W->SetScalarParameterValue(TEXT("Clock"),Drift);W->SetScalarParameterValue(TEXT("Enabled"),WindEnabled?1.45f:0.f);}
    Guide-=Delta;
    MessageTime-=Delta;
    if (!Smoke)
    {
        if (auto* PC=Cast<APlayerController>(GetController()))
        {
            Look(Delta,PC);
            Tend(PC);
            MovePreview();
        }
    }
    if (!Smoke && !Grown && Moving<0 && GrowthMotion.Advance(Seconds)) RenderPlants();
    Visit(Delta);
    if (!StudyFolder.IsEmpty())
    { if (FParse::Param(FCommandLine::Get(),TEXT("ZendMotion"))) CaptureMotion(); else CaptureStudy(); return; }
    if (Smoke && !EnvironmentOnly && Clock>3)
    {
        if (GetController() && Eye->IsActive() && Beds[TEXT("Wren")]->GetInstanceCount()==1)
            UE_LOG(LogTemp,Display,TEXT("In Season ready. Loaded %d meshes and %d perches."),Beds.Num(),Perches.Num());
        FPlatformMisc::RequestExit(false);
    }
    if (Dirty && (SaveIn-=Seconds)<=0) Save();
}

// Run with a fresh plot. Never read or write the player's save in this mode.
void ASeasonPawn::CaptureStudy()
{
    TArray<FString> Labels={TEXT("Spring"),TEXT("AutumnRain"),TEXT("WinterBench"),
        TEXT("SummerPergola"),TEXT("BirdbathClose")};
    const bool Catalogue=FParse::Param(FCommandLine::Get(),TEXT("ZendCatalogue"));
    const bool PlantStudies=Catalogue || FParse::Param(FCommandLine::Get(),TEXT("ZendPlants"));
    const bool ObjectStudies=FParse::Param(FCommandLine::Get(),TEXT("ZendObjects"));
    const int32 PlantEnd=5+(PlantStudies ? (Catalogue ? Zend::PlantCount : 5)*3 : 0);
    if (PlantStudies)
        for (int32 I=0;I<(Catalogue ? Zend::PlantCount : 5);++I)
            for (const TCHAR* Stage:{TEXT("Young"),TEXT("Developing"),TEXT("Mature")})
                Labels.Add(FString(UTF8_TO_TCHAR(Zend::PlantKeys[I]))+Stage);
    if (ObjectStudies)
        for (const TCHAR* Name:{TEXT("BirdbathDetail"),TEXT("ChairDetail"),TEXT("BenchDetail"),TEXT("PottingDetail"),TEXT("PlanterDetail"),TEXT("TroughDetail"),TEXT("RaisedBedDetail"),TEXT("PaversDetail"),TEXT("LanternDetail")}) Labels.Add(Name);
    const int32 SceneCount=PlantStudies || ObjectStudies ? Labels.Num() : FParse::Param(FCommandLine::Get(),TEXT("ZendScenes")) ? 5 : 2;
    const FString Label=Labels[StudyIndex];
    const FString Shot=StudyFolder/(Label+TEXT(".png"));
    if (WaitingForShot)
    {
        if (FScreenshotRequest::IsScreenshotRequested()) return;
        if (IFileManager::Get().FileSize(*Shot)<=0)
        {
            UE_LOG(LogTemp,Error,TEXT("Could not capture %s"),*Shot);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (StudyIndex==1)
            StudyChecksPassed &= GetController() && Eye->IsActive()
                && Beds[TEXT("Wren")]->GetInstanceCount()==1
                && Beds[TEXT("Drop")]->GetInstanceCount()>0 && Garden.Perch()==1
                && !Beds[TEXT("MapleBark")+Forks[0]]->IsVisible()
                && Plantings[Zend::PlantBatch(4,.64f)]->GetInstanceCount()==1;
        if (StudyIndex==2)
            StudyChecksPassed &= !Beds[TEXT("MapleLeaf")]->IsVisible()
                && !Beds[TEXT("CherryLeaf")]->IsVisible() && !Beds[TEXT("WillowLeaf")]->IsVisible()
                && !Beds[TEXT("DaisyLeaf")]->IsVisible() && !Beds[TEXT("CosmosLeaf")]->IsVisible()
                && !Beds[TEXT("LavenderLeaf")]->IsVisible();
        if (StudyIndex==3)
            StudyChecksPassed &= Beds[TEXT("MapleLeaf")]->IsVisible() && !Beds[TEXT("Drop")]->IsVisible()
                && Beds[TEXT("DaisyLeaf")]->IsVisible() && Beds[TEXT("CosmosLeaf")]->IsVisible();
        if (StudyIndex>=5 && StudyIndex<PlantEnd)
        {
            const int32 Kind=(StudyIndex-5)/3,Stage=(StudyIndex-5)%3;
            StudyChecksPassed &= Garden.Current.Flowers.size()==1 && Garden.Current.Day==Stage+1;
            if (Garden.Current.Flowers.size()==1)
            {
                const auto& F=Garden.Current.Flowers[0];
                StudyChecksPassed &= F.Kind==Kind && Zend::GrowthStage(F.Growth)==Stage
                    && FMath::IsNearlyEqual(F.Growth,.28f+Stage*.36f,.0001f) && !F.Watered;
                for (int32 I=0; I<Plantings.Num(); ++I)
                    StudyChecksPassed &= Plantings[I]->GetInstanceCount()==(I==Kind*3+Stage ? 1 : 0);
                // Mature preview must switch mesh forms without altering the plot or undo history.
                const auto Before=Zend::Encode(Garden.Current);
                const auto History=Garden.History.size();
                Grown=true; Refresh();
                StudyChecksPassed &= Plantings[Kind*3+2]->GetInstanceCount()==1;
                Grown=false; Refresh();
                StudyChecksPassed &= Before==Zend::Encode(Garden.Current) && History==Garden.History.size()
                    && Plantings[Kind*3+Stage]->GetInstanceCount()==1;
                UE_LOG(LogTemp,Display,TEXT("In Season growth %s | day %d | growth %.2f | stage %d | mesh %s"),
                    *Label,Garden.Current.Day,F.Growth,Stage,*Plantings[Kind*3+Stage]->GetStaticMesh()->GetName());
            }
        }
        if (StudyIndex==SceneCount-1)
        {
            if (StudyChecksPassed)
            { UE_LOG(LogTemp,Display,TEXT("In Season ready. Verified %d scenes, planting, growth, pruning and transplant undo."),SceneCount); }
            else
            { UE_LOG(LogTemp,Error,TEXT("In Season scene assertions failed")); }
            FPlatformMisc::RequestExit(false);
            return;
        }
        ++StudyIndex;
        auto SetCamera=[this](FVector At,FVector Subject,float Lens)
        {
            Eye->SetWorldLocationAndRotation(At,(Subject-At).Rotation());
            Eye->SetFieldOfView(Lens);
            Feet=At-FVector(0,0,154);
        };
        if (StudyIndex==1)
        {
            StudyChecksPassed &= Garden.Plant(-305,-84,4) && Garden.Water(-305,-84);
            Garden.Morning();
            StudyChecksPassed &= Garden.Water(-305,-84);
            Refresh();
            const auto BeforePreview=Zend::Encode(Garden.Current);
            Moving=0; Reach=true; Target=FVector(-365,-100,0);
            MovePreview();
            FTransform PreviewPlant,PreviewWet;
            Plantings[Zend::PlantBatch(4,.64f)]->GetInstanceTransform(0,PreviewPlant);
            Beds[TEXT("Wet")]->GetInstanceTransform(0,PreviewWet);
            StudyChecksPassed &= PreviewPlant.GetLocation().Equals(Target,.01)
                && PreviewWet.GetLocation().Equals(Target,.01)
                && Zend::Encode(Garden.Current)==BeforePreview;
            Moving=-1;
            Refresh();
            Plantings[Zend::PlantBatch(4,.64f)]->GetInstanceTransform(0,PreviewPlant);
            Beds[TEXT("Wet")]->GetInstanceTransform(0,PreviewWet);
            StudyChecksPassed &= PreviewPlant.GetLocation().Equals(FVector(-305,-84,0),.01)
                && PreviewWet.GetLocation().Equals(FVector(-305,-84,0),.01);
            const auto BeforeMove=Zend::Encode(Garden.Current);
            StudyChecksPassed &= Garden.Move(0,-365,-100) && Garden.Undo()
                && Zend::Encode(Garden.Current)==BeforeMove;
            StudyChecksPassed &= Garden.Prune(0);
            Garden.Current.Dusk=true;
            Garden.Current.Season=2;
            Garden.Current.Rain=true;
        }
        else if (StudyIndex==2)
        {
            Garden.Current.Season=3; Garden.Current.Rain=false; Garden.Current.Dusk=false;
            Seated=true;
            SetCamera(FVector(65,-280,119),FVector(220,180,155),76);
        }
        else if (StudyIndex==3)
        {
            Garden.Current.Season=1;
            Seated=false;
            SetCamera(FVector(210,260,148),FVector(1100,80,155),68);
            StudyChecksPassed &= Garden.Move(0,-355,-100);
        }
        else if (StudyIndex==4)
        {
            Garden.Current.Season=0;
            SetCamera(FVector(-275,-190,131),FVector(-95,-83,94),58);
        }
        else if (StudyIndex>=5 && StudyIndex<PlantEnd)
        {
            const int32 Kind=(StudyIndex-5)/3,Stage=(StudyIndex-5)%3;
            Seated=false;
            if (Stage==0)
            {
                Garden=Zend::Garden{};
                StudyChecksPassed &= Garden.Plant(-330,-120,Kind);
            }
            else
            {
                StudyChecksPassed &= Garden.Water(-330,-120);
                const auto BeforeMorning=Zend::Encode(Garden.Current);
                Garden.Morning();
                const auto AfterMorning=Zend::Encode(Garden.Current);
                StudyChecksPassed &= Garden.Undo() && Zend::Encode(Garden.Current)==BeforeMorning;
                Garden.Morning();
                StudyChecksPassed &= Zend::Encode(Garden.Current)==AfterMorning;
            }
            if (!Garden.Current.Flowers.empty())
            {
                const auto& Flower=Garden.Current.Flowers[0];
                const auto Bounds=Plantings[Kind*3+Stage]->GetStaticMesh()->GetBounds();
                const FTransform PlantPose(FRotator(0,Flower.X*2.3+Flower.Y,0),
                    FVector(Flower.X,Flower.Y,0),FVector(Flower.Growth));
                const FVector Subject=PlantPose.TransformPosition(Bounds.Origin);
                const float Distance=FMath::Max(30.f,float(Bounds.SphereRadius)*Flower.Growth*5.6f+3.f);
                SetCamera(Subject+FVector(-.82,-.42,.39).GetSafeNormal()*Distance,Subject,42);
                // Macro studies refocus for each actual growth form; the report states its size.
                Eye->PostProcessSettings.bOverride_DepthOfFieldFocalDistance=true;
                Eye->PostProcessSettings.DepthOfFieldFocalDistance=Distance;
                Eye->PostProcessSettings.bOverride_DepthOfFieldFstop=true;
                Eye->PostProcessSettings.DepthOfFieldFstop=16.f;
            }
        }
        else if (ObjectStudies && StudyIndex>=PlantEnd)
        {
            for (auto* B:StudyObjects) B->DestroyComponent();
            StudyObjects.Reset();
            for (auto* L:StudyLights) L->DestroyComponent();
            StudyLights.Reset();
            // Request collection at the safe end-of-frame point between object views.
            if(FParse::Param(FCommandLine::Get(),TEXT("ZendCheckMaterialGC")))GEngine->ForceGarbageCollection(true);
            Garden=Zend::Garden{}; Seated=false;
            Garden.Current.Dusk=Labels[StudyIndex]==TEXT("LanternDetail");
            FString Data; TArray<TSharedPtr<FJsonValue>> Objects;
            const bool Loaded=FFileHelper::LoadFileToString(Data,*(FPaths::ProjectContentDir()/TEXT("Garden/objects.json")))
                && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Data),Objects);
            StudyChecksPassed &= Loaded && Objects.IsValidIndex(StudyIndex-PlantEnd);
            if (Loaded && Objects.IsValidIndex(StudyIndex-PlantEnd))
            {
                const auto Spec=Objects[StudyIndex-PlantEnd]->AsObject();
                StudyChecksPassed &= Spec->GetStringField(TEXT("id"))==Labels[StudyIndex];
                const FVector Origin(1500,0,0);
                auto Add=[&](FString Key,FVector At,float Scale)
                {
                    if (Key!=TEXT("Glow")){
                        if (auto* B=MakeBatch(Key)) { B->AddInstance(FTransform(FRotator::ZeroRotator,Origin+At,FVector(Scale))); StudyObjects.Add(B); }
                        else StudyChecksPassed=false;
                    }
                    if (Key==TEXT("Glow"))
                    {
                        auto* Light=Part<UPointLightComponent>();
                        Light->SetWorldLocation(Origin+At+FVector(0,0,73*Scale));
                        Light->SetLightColor(FLinearColor(1,.66f,.35f));
                        Light->SetIntensity(650.f);
                        Light->SetAttenuationRadius(300.f);
                        Light->SetCastShadows(false);
                        StudyLights.Add(Light);
                    }
                };
                Add(TEXT("StudyGround"),FVector::ZeroVector,1);
                for (const auto& Value:Spec->GetArrayField(TEXT("parts")))
                {
                    const auto& R=Value->AsArray();
                    const FString Item=R[0]->AsString();
                    if(Item==TEXT("Pool")||Item==TEXT("RaisedSoil")||
                       (Item==TEXT("TerracottaPot")&&Spec->GetStringField(TEXT("id"))==TEXT("PottingDetail")))continue;
                    for(const auto& Piece:GardenParts(Item))Add(Piece,FVector(R[1]->AsNumber(),R[2]->AsNumber(),R[3]->AsNumber())*100,R[4]->AsNumber());
                }
                const float Span=Spec->GetNumberField(TEXT("span"))*100;
                const FVector Subject=Origin+FVector(0,0,Span*.29f);
                SetCamera(Subject+FVector(-.82,-.55,.48).GetSafeNormal()*Span*3.5,Subject,42);
                Eye->PostProcessSettings.bOverride_DepthOfFieldFocalDistance=true;
                Eye->PostProcessSettings.DepthOfFieldFocalDistance=Span*3.5;
                Eye->PostProcessSettings.bOverride_DepthOfFieldFstop=true;
                Eye->PostProcessSettings.DepthOfFieldFstop=16;
                UE_LOG(LogTemp,Display,TEXT("In Season object %s | parts %d"),*Labels[StudyIndex],StudyObjects.Num()-1);
            }
        }
        Refresh();
        Sky();
        WaitingForShot=false;
        FrameTimes.Reset();
        PreviousFrame=0;
        Clock=0;
        return;
    }
    // Exclude setup and screenshot readback. Use real time, not the clamped animation step.
    const int32 Samples=(Catalogue || ObjectStudies) && StudyIndex>=5 ? 60 : 600;
    if (Clock<(Samples==600 ? 8.f : 1.5f)) return;
    const double Now=FPlatformTime::Seconds();
    if (PreviousFrame>0) FrameTimes.Add((Now-PreviousFrame)*1000.);
    PreviousFrame=Now;
    if (FrameTimes.Num()<Samples) return;
    FrameTimes.Sort();
    double Total=0;
    for (double Millis:FrameTimes) Total+=Millis;
    UE_LOG(LogTemp,Display,TEXT("In Season timing %s | %d frames | %.2f fps | p95 %.2f ms"),
           *Label,Samples,Samples*1000./FMath::Max(0.001,Total),FrameTimes[FMath::CeilToInt(Samples*.95f)-1]);
    auto CVar=[](const TCHAR* Name) { auto* V=IConsoleManager::Get().FindConsoleVariable(Name); return V ? V->GetFloat() : -1.f; };
    UE_LOG(LogTemp,Display,TEXT("In Season settings | screen %.1f | vsync %.0f | cap %.1f"),
        CVar(TEXT("r.ScreenPercentage")),CVar(TEXT("r.VSync")),CVar(TEXT("t.MaxFPS")));
    if (FParse::Param(FCommandLine::Get(),TEXT("ZendProfile")))
        if (auto* PC=Cast<APlayerController>(GetController())) PC->ConsoleCommand(TEXT("profilegpu"));
    WaitingForShot=true;
    FScreenshotRequest::RequestScreenshot(Shot,false,false,false);
}

void ASeasonPawn::CaptureMotion()
{
    if (!MotionStarted)
    {
        FParse::Value(FCommandLine::Get(),TEXT("ZendMotionPlant="),MotionPlant);
        if (MotionPlant<0 || MotionPlant>=Zend::PlantCount) { FPlatformMisc::RequestExit(false); return; }
        Garden=Zend::Garden{}; Garden.Plant(-330,-120,MotionPlant); Refresh(); Sky();
        const auto Bounds=Plantings[MotionPlant*3+2]->GetStaticMesh()->GetBounds();
        const FTransform Pose(FRotator(0,-330*2.3-120,0),FVector(-330,-120,0),FVector(1));
        const FVector Subject=Pose.TransformPosition(Bounds.Origin);
        const float Distance=float(Bounds.SphereRadius)*5.6f+3;
        const FVector At=Subject+FVector(-.82,-.42,.39).GetSafeNormal()*Distance;
        Eye->SetWorldLocationAndRotation(At,(Subject-At).Rotation()); Eye->SetFieldOfView(42);
        Feet=At-FVector(0,0,154);
        Eye->PostProcessSettings.bOverride_DepthOfFieldFocalDistance=true;
        Eye->PostProcessSettings.DepthOfFieldFocalDistance=Distance;
        Eye->PostProcessSettings.bOverride_DepthOfFieldFstop=true;
        Eye->PostProcessSettings.DepthOfFieldFstop=16;
        MotionStarted=true; Clock=0; return;
    }
    if (Clock<3) return;
    const FString Shot=StudyFolder/FString::Printf(TEXT("Motion%04d.png"),MotionFrame);
    if (MotionWaiting)
    {
        if (FScreenshotRequest::IsScreenshotRequested()) return;
        if (IFileManager::Get().FileSize(*Shot)<=0) { FPlatformMisc::RequestExit(false); return; }
        const auto Weights=GrowthMotion.Weights(0);
        UE_LOG(LogTemp,Display,TEXT("In Season motion %d | growth %.6f | weights %.6f %.6f %.6f"),
            MotionFrame,GrowthMotion.Shown[0],Weights[0],Weights[1],Weights[2]);
        if (MotionFrame==180)
        {
            if (!GrowthMotion.Active && FMath::IsNearlyEqual(GrowthMotion.Shown[0],1.f,.00001f)
                && Garden.Current.Day==3 && Garden.Current.Flowers[0].Growth==1.f)
            { UE_LOG(LogTemp,Display,TEXT("In Season motion ready. Verified 181 frames for %s"),UTF8_TO_TCHAR(Zend::PlantKeys[MotionPlant])); }
            FPlatformMisc::RequestExit(false); return;
        }
        if (MotionFrame==0 || MotionFrame==90)
        {
            Garden.Water(-330,-120); Garden.Morning(); GrowthMotion.Begin(Garden.Current.Flowers,6);
        }
        GrowthMotion.Advance(1.f/15.f);
        // Avoid accumulated float rounding at the two exact endpoint frames.
        if (MotionFrame==89 || MotionFrame==179) GrowthMotion.Advance(.001f);
        RenderPlants();
        ++MotionFrame; MotionWaiting=false; MotionHold=0; return;
    }
    // Let temporal anti-aliasing settle at every authored sample; do not interpolate images.
    if (++MotionHold<6) return;
    FScreenshotRequest::RequestScreenshot(Shot,false,false,false); MotionWaiting=true;
}

void AGardenHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* PC=GetOwningPlayerController();
    auto* P=PC ? Cast<ASeasonPawn>(PC->GetPawn()) : nullptr;
    if (!Canvas || !P) return;
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float K=FMath::Clamp(W/1152.f,.8f,2.f);
    const FLinearColor Paper(.96f,.94f,.8f), Ink(.012f,.026f,.021f,.8f), Mint(.48f,.95f,.65f);
    auto Line=[&](const FString& Text,float Y)
    {
        float XSize,YSize;
        GetTextSize(Text,XSize,YSize,GEngine->GetMediumFont(),K);
        DrawRect(Ink,(W-XSize)/2-12*K,Y-5*K,XSize+24*K,YSize+10*K);
        DrawText(Text,Paper,(W-XSize)/2,Y,GEngine->GetMediumFont(),K);
    };
    if (!P->Ready) { Line(TEXT("Garden assets missing. Run the Linux importer and restart."),H/2); return; }
    if (P->ProtectSave) Line(TEXT("Previous save unreadable. This visit will not overwrite it."),H*.07f);
    if (P->Quiet) return;
    const auto& Plot=P->Garden.Current;
    const TCHAR* Seasons[]={TEXT("Spring"),TEXT("Summer"),TEXT("Autumn"),TEXT("Winter")};
    if (P->Guide>0)
    {
        Line(TEXT("WASD  Walk   Ctrl  Kneel   B  Bench   H  Hide   F1  Guide   Z  Undo"),H*.13f);
        Line(TEXT("1-5  Plant   6  Water   7  Lift   8  Prune   9  Transplant   RMB  Preview"),H*.13f+30*K);
        Line(TEXT("[ / ]  Browse plants    G  Grow into morning    R  Rain    T  Light    C  Season"),H*.13f+60*K);
    }
    if (!P->Seated && P->Tool!=7 && P->Reach)
    {
        // Project the actual tool footprint onto the bed, without a depth trace per blade.
        const float Radius=P->Tool==5 ? 76 : P->Tool==6 ? 46 : 12;
        const bool Allowed=P->Tool==8 && P->Moving>=0 ? P->Garden.CanMove(P->Moving,P->Target.X,P->Target.Y) :
            P->Tool>=5 || P->Garden.CanPlace(P->Target.X,P->Target.Y);
        FVector2D Previous=FVector2D::ZeroVector;
        bool Last=false;
        for (int I=0; I<=40; ++I)
        {
            const double A=UE_DOUBLE_PI*I/20;
            const FVector World=P->Target+FVector(Radius*FMath::Cos(A),Radius*FMath::Sin(A),1);
            FVector2D Screen;
            const bool OnScreen=PC->ProjectWorldLocationToScreen(World,Screen,true);
            if (Last && OnScreen)
                DrawLine(Previous.X,Previous.Y,Screen.X,Screen.Y,
                    Allowed ? FLinearColor(.67f,1.f,.76f,.61f) : FLinearColor(.96f,.71f,.45f,.45f),K);
            if (OnScreen) Previous=Screen;
            Last=OnScreen;
        }
    }
    if (P->Tool==7)
    {
        for (int I=0; I<4; ++I)
        {
            FVector2D Point;
            if ((Plot.Cut & (1u<<I)) || !PC->ProjectWorldLocationToScreen(P->Perches[I],Point,true)) continue;
            const float R=(P->Focus==I ? 5 : 3)*K;
            DrawRect(Ink,Point.X-R-1,Point.Y-R-1,2*R+2,2*R+2);
            DrawRect(P->Focus==I ? Mint : Paper,Point.X-R,Point.Y-R,R*2,R*2);
        }
    }
    const bool Valid=P->Tool==7 ? P->Focus>=0 : !P->Seated && P->Reach &&
        (P->Tool==8 ? (P->Moving>=0 ? P->Garden.CanMove(P->Moving,P->Target.X,P->Target.Y) :
            P->Garden.Nearest(P->Target.X,P->Target.Y,46)>=0) :
            P->Tool>=5 || P->Garden.CanPlace(P->Target.X,P->Target.Y));
    DrawRect(Ink,W/2-3*K,H/2-3*K,6*K,6*K);
    DrawRect(Valid ? Mint : Paper,W/2-1.6f*K,H/2-1.6f*K,3.2f*K,3.2f*K);
    FString Label=P->Tool<5 ? UTF8_TO_TCHAR(Zend::PlantNames[P->SelectedSeed]) : Tools[P->Tool];
    if (P->Moving>=0) Label=P->Reach && P->Garden.CanMove(P->Moving,P->Target.X,P->Target.Y) ?
        TEXT("Transplant preview    Click to settle    RMB to cancel") : TEXT("Transplant    Choose open soil    RMB to cancel");
    else if (P->GrowthMotion.Active && !P->Grown) Label=TEXT("Growing into the morning...");
    else if (P->Grown) Label=TEXT("Mature size preview");
    else if (P->Preview>=0) Label=TEXT("Preview only    Release to restore");
    else if (P->Tool==7 && P->Focus>=0) Label=P->Garden.Perch()==P->Focus ?
        TEXT("Wren perch    Hold RMB to preview") : TEXT("Prune bough    Hold RMB to preview");
    else if (P->Seated && P->Tool!=7) Label=TEXT("B   Stand up");
    const int32 Nearby=P->Reach && !P->Seated ? P->Garden.Nearest(P->Target.X,P->Target.Y,46) : -1;
    if (Nearby>=0 && P->Moving<0 && !P->Grown && P->Tool!=7)
    {
        const auto& Flower=Plot.Flowers[Nearby];
        const TCHAR* Stages[]={TEXT("Young"),TEXT("Developing"),TEXT("Mature")};
        const FString Care=Flower.Growth>=1.f ? TEXT("Fully grown") : FString::Printf(
            TEXT("%s   G: next morning %d%%"),Flower.Watered || Plot.Rain ? TEXT("Watered") : TEXT("6: water to grow faster"),
            FMath::RoundToInt(Zend::NextGrowth(Flower,Plot.Rain)*100));
        Line(FString::Printf(TEXT("%s  /  %s  %d%%   %s"),UTF8_TO_TCHAR(Zend::PlantNames[Flower.Kind]),
            Stages[Zend::GrowthStage(Flower.Growth)],FMath::RoundToInt(Flower.Growth*100),*Care),H-124*K);
    }
    if (P->MessageTime>0) Line(P->Message,H-85*K);
    Line(FString::Printf(TEXT("%s   /   Day %d       %s       F1"),Seasons[Plot.Season],Plot.Day,*Label),H-47*K);
}

int ASeasonPawn::StarterBranch(FVector From,FVector Direction) const {
    float Along[4],Side[4];if(Perches.Num()<4)return -1;
    for(int I=0;I<4;++I){const FVector V=Perches[I]-From;Along[I]=FVector::DotProduct(V,Direction);Side[I]=(V-Direction*Along[I]).Size();}
    return Garden.Aim(Along,Side,-1);
}

UMaterialInterface* ASeasonPawn::StarterMaterial(UMaterialInterface* Original) const {
    if(Original){if(auto* Found=Surfaces.Find(Original->GetName()))return Found->Get();}
    return Original;
}
