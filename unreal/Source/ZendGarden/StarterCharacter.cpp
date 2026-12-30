#include "StarterCharacter.h"
#include "Furniture.h"
#include "Botany.h"
#include "StarterFile.h"
#include "GardenMode.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Engine/StaticMesh.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "DrawDebugHelpers.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
using namespace Zend::Starter;
namespace {
// Keep all parts of a purchase in the same local space during preview and after placement.
TArray<FString> FurnitureParts(int Kind) {
    return GardenParts(UTF8_TO_TCHAR(Objects[Kind].Mesh));
}
const TCHAR* ToolNames[]={TEXT("Walk"),TEXT("Plant"),TEXT("Water"),TEXT("Prune"),TEXT("Gather"),TEXT("Move"),TEXT("Remove / pack"),TEXT("Rake"),TEXT("Hoe")};
FString PlantName(int Kind) { return UTF8_TO_TCHAR(Titles[Kind]); }
}
AStarterCharacter::AStarterCharacter() {
    PrimaryActorTick.bCanEverTick=true;
    GetCapsuleComponent()->InitCapsuleSize(28,88);
    GetCharacterMovement()->MaxWalkSpeed=320;
    GetCharacterMovement()->JumpZVelocity=600;
    GetCharacterMovement()->GravityScale=1800.f/980.f;
    GetCharacterMovement()->MaxStepHeight=35;
    GetCharacterMovement()->AirControl=.35f;
    GetCharacterMovement()->MaxAcceleration=4096;
    GetCharacterMovement()->BrakingDecelerationWalking=2048;
    JumpMaxCount=2;JumpMaxHoldTime=0;
    Eye=CreateDefaultSubobject<UCameraComponent>(TEXT("StarterEye"));Eye->SetupAttachment(GetCapsuleComponent());Eye->SetRelativeLocation(FVector(0,0,74));Eye->bUsePawnControlRotation=true;Eye->SetFieldOfView(76);
    Eye->SetEnableFirstPersonScale(true);Eye->SetFirstPersonScale(.59f);
    Torch=CreateDefaultSubobject<USpotLightComponent>(TEXT("HandTorch"));Torch->SetupAttachment(Eye);Torch->SetRelativeLocation(FVector(10,0,-10));Torch->SetIntensity(2000);Torch->SetAttenuationRadius(1200);Torch->SetOuterConeAngle(29);Torch->SetInnerConeAngle(13);Torch->SetVisibility(false);
}
AStarterCharacter::Batch* AStarterCharacter::GetBatch(const FString& Key,const FString& Material) {
    if(auto** Existing=Batches.Find(Key))return *Existing;
    FString MeshKey=Key;int32 Split;if(Key.FindChar(TEXT(':'),Split))MeshKey=Key.Mid(Split+1);
    const FString Path=MeshKey==TEXT("Cube") ? TEXT("/Engine/BasicShapes/Cube.Cube") : TEXT("/Game/InSeason/SM_")+MeshKey+TEXT(".SM_")+MeshKey;
    auto* Mesh=LoadObject<UStaticMesh>(nullptr,*Path);
    if(!Mesh){UE_LOG(LogTemp,Error,TEXT("Starter missing %s"),*Path);return nullptr;}
    auto* B=NewObject<Batch>(WorldActor);WorldActor->AddInstanceComponent(B);B->SetupAttachment(WorldActor->GetRootComponent());B->SetMobility(EComponentMobility::Movable);
    if(Key.StartsWith(TEXT("Plant:"))){
        B->SetNumCustomDataFloats(PlantData);
        B->SetWorldPositionOffsetDisableDistance(1700);
    }
    if(Key.StartsWith(TEXT("RootEarth"))){
        B->SetCullDistances(0,1050);
        B->SetCastShadow(false);
    }
    B->SetStaticMesh(Mesh);B->SetCollisionEnabled(ECollisionEnabled::NoCollision);B->SetCanEverAffectNavigation(false);B->InstancingRandomSeed=81;B->RegisterComponent();
    if(!Material.IsEmpty()) {
        auto* M=LoadObject<UMaterialInterface>(nullptr,*(TEXT("/Game/InSeason/M_")+Material+TEXT(".M_")+Material));
        if(M)B->SetMaterial(0,M);
    }
    if(Environment && B->GetMaterial(0))B->SetMaterial(0,Environment->StarterMaterial(B->GetMaterial(0)));
    Batches.Add(Key,B);return B;
}
void AStarterCharacter::Add(const FString& Key,const FTransform& Pose,const FString& Material) {
    if(auto* B=GetBatch(Key,Material))B->AddInstance(Pose);
}
void AStarterCharacter::Cube(const FString& Key,FVector At,FVector Size,const FString& Material,FRotator Rotation) { Add(Key+TEXT(":Cube"),FTransform(Rotation,At,Size/100),Material); }
UBoxComponent* AStarterCharacter::Box(FVector At,FVector Extent,FRotator Rotation,int UID) {
    auto* B=NewObject<UBoxComponent>(WorldActor);WorldActor->AddInstanceComponent(B);B->SetupAttachment(WorldActor->GetRootComponent());B->SetMobility(EComponentMobility::Movable);B->SetBoxExtent(Extent);B->SetCollisionProfileName(TEXT("BlockAll"));B->SetCanEverAffectNavigation(false);B->RegisterComponent();B->SetWorldLocationAndRotation(At,Rotation);
    if(UID)B->ComponentTags.Add(FName(*FString::Printf(TEXT("Prop%d"),UID)));
    return B;
}
void AStarterCharacter::Label(const FString& Text,FVector At,float Size,float Yaw) {
    auto* C=NewObject<UTextRenderComponent>(WorldActor);WorldActor->AddInstanceComponent(C);C->SetupAttachment(WorldActor->GetRootComponent());C->SetText(FText::FromString(Text));C->SetWorldSize(Size);C->SetCullDistance(Size<=7?590:Size<=10?820:1200);C->SetCastShadow(false);C->SetHorizontalAlignment(EHTA_Center);C->SetTextRenderColor(FColor(231,221,185));C->RegisterComponent();C->SetWorldLocationAndRotation(At,FRotator(0,Yaw,0));
}
void AStarterCharacter::BuildWorld() {
    WorldActor=GetWorld()->SpawnActor<AActor>();auto* Root=NewObject<USceneComponent>(WorldActor);WorldActor->SetRootComponent(Root);WorldActor->AddInstanceComponent(Root);Root->RegisterComponent();
    Box(FVector(0,0,-15),FVector(HalfWidth,HalfDepth,15));
    for(int Sign:{-1,1}){Box(FVector(Sign*(HalfWidth+5),0,150),FVector(15,HalfDepth+20,200));Box(FVector(0,Sign*(HalfDepth+5),150),FVector(HalfWidth+20,15,200));}
    for(const auto& Lamp:FixedLamps)Box(FVector(Lamp[0],Lamp[1],50),FVector(13,13,50));
    Box(FVector(-95,-83,48),FVector(48,48,48));Box(FVector(65,-280,50),FVector(32,102,50),FRotator(0,-24,0));
    for(FVector P:{FVector(-35,375,150),FVector(115,-390,150),FVector(800,560,150),FVector(600,-960,150),FVector(-700,-900,150)})Box(P,FVector(16,16,150));
    for(int X:{79,403})for(int Y:{130,386})Box(FVector(X,Y,123),FVector(8,8,123));
    // Low timber edges and labelled habitats make layering and care readable in one small area.
    auto Rail=[this](FVector At,float Length,bool AlongY,float Thickness,float Height){
        // All rails are unit-length meshes. Match a nearby timber grain
        // density, then scale the board to the exact bed dimensions below.
        int Grain=140;
        for(int Candidate:{180,260,310,330,380,410,620})
            if(FMath::Abs(Length-Candidate)<FMath::Abs(Length-Grain))Grain=Candidate;
        const FString Key=FString::Printf(TEXT("Rail%d"),Grain);
        Add(Key,FTransform(FRotator(0,AlongY?90:0,0),At,FVector((Length+(AlongY?0:2*Thickness))/100,Thickness/7,Height/10)));
    };
    for(int I=0;!Garden.Current.Home&&I<3;++I) {
        const auto Soil=Bed(I);const FVector C(Soil.X,Soil.Y,0),Size(Soil.Width,Soil.Depth,4);
        Add(TEXT("BedEarth"),FTransform(FRotator::ZeroRotator,C+FVector(0,0,2),FVector(Size.X/100,Size.Y/100,1)));
        Box(C,Size*.5);
        for(int Sign:{-1,1}){
            const FVector A=C+FVector(Sign*(Size.X/2+4),0,5),B=C+FVector(0,Sign*(Size.Y/2+4),5);
            Rail(A,Size.Y,true,7,10);Box(A,FVector(3.5,Size.Y/2+7,5));
            Rail(B,Size.X,false,7,10);Box(B,FVector(Size.X/2+7,3.5,5));
        }
        const FVector Sign=C+FVector(-Size.X/2-5,0,38);
        Box(Sign+FVector(3,0,0),FVector(2,42.5,11));
        Cube(TEXT("BedSign"),Sign+FVector(3,0,0),FVector(4,85,22),TEXT("Cedar"));
        Cube(TEXT("BedSignPost"),Sign+FVector(3,0,-22),FVector(4,4,32),TEXT("Oak"));
        Label(I==0?TEXT("SUN"):I==1?TEXT("SHADE"):TEXT("WATERSIDE"),Sign,12);
    }
    for(int I=0;!Garden.Current.Home&&I<ExhibitCount;++I){
        const auto B=Exhibit(I);const FVector C(B.X,B.Y,0);
        Add(TEXT("BedEarth"),FTransform(FRotator::ZeroRotator,C+FVector(0,0,2),FVector(B.Width/100,B.Depth/100,1)));Box(C,FVector(B.Width/2,B.Depth/2,2));
        for(int Sign:{-1,1}){
            Rail(C+FVector(Sign*(B.Width/2+3),0,4),B.Depth,true,6,8);
            Rail(C+FVector(0,Sign*(B.Depth/2+3),4),B.Width,false,6,8);
        }
        const float Yaw=AcrossBed(I)?90.f*FaceSide(I):I<15?0.f:180.f;const FVector Facing=FRotator(0,Yaw,0).Vector();
        const FVector Sign=C+Facing*((AcrossBed(I)?B.Depth:B.Width)/2+10)+FVector(0,0,48);
        Box(Sign-Facing*3,FVector(2,110,16),FRotator(0,Yaw,0));
        Cube(TEXT("ExhibitSign"),Sign-Facing*3,FVector(4,220,32),TEXT("Cedar"),FRotator(0,Yaw,0));
        Cube(TEXT("ExhibitPost"),Sign-Facing*3-FVector(0,0,30),FVector(4,4,40),TEXT("Oak"));Label(UTF8_TO_TCHAR(Titles[ExhibitKind(I)]),Sign+FVector(0,0,5),10,Yaw);
        Label(FString::Printf(TEXT("Bed %03d   /   %s"),I+1,UTF8_TO_TCHAR(District(B.X,B.Y))),Sign-FVector(0,0,9),7,Yaw);
    }
    // Two workstations on the eastern service walk, each with a full tool set.
    for(int Y:{650,1450}){
        for(const auto& Key:GardenParts(TEXT("Workbench")))Add(Key,FTransform(FVector(4850,Y,0)));
        Box(FVector(4850,Y,44),FVector(45,115,44));
    }
    for(int Side:{-1,1}){
        for(int Y=-6076;Y<=6076;Y+=248){
            Cube(TEXT("FencePost"),FVector(Side*5190,Y,52),FVector(11,11,104),TEXT("Cedar"));
            for(int Z:{41,82})Rail(FVector(Side*5190,Y,Z),260,true,5,11);
        }
        for(int X=-5060;X<=5060;X+=253){
            Cube(TEXT("FencePost"),FVector(X,Side*(HalfDepth-10),52),FVector(11,11,104),TEXT("Cedar"));
            for(int Z:{41,82})Rail(FVector(X,Side*(HalfDepth-10),Z),260,false,5,11);
        }
    }
    for(const auto& Key:GardenParts(TEXT("PottingBench")))Add(Key,FTransform(FVector(-760,-610,0)));
    Box(FVector(-760,-610,50),FVector(36,83,50));
    if(!Garden.Current.Home){
        Label(TEXT("POTTING BENCH  /  E"),FVector(-760,-610,138),17);
        Label(TEXT("WILD PICKING PATCH"),FVector(-550,410,100),16);
        Label(TEXT("EARTH PRACTICE  /  9"),FVector(440,-450,90),17);
        Cube(TEXT("WalkRamp"),FVector(-680,650,16),FVector(220,150,8),TEXT("Slate"),FRotator(8,0,0));
        Box(FVector(-680,650,16),FVector(110,75,4),FRotator(8,0,0));
        for(int I=0;I<3;++I){Cube(TEXT("WalkStep"),FVector(-410+I*85,650,5+I*5),FVector(85,150,10+I*10),TEXT("Slate"));Box(FVector(-410+I*85,650,5+I*5),FVector(42.5,75,5+I*5));}
        Label(TEXT("WALK / SPRINT / DOUBLE JUMP"),FVector(-790,650,70),16);
        for(int I=0;I<16;++I)TerrainColliders.Add(Box(FVector(487.5+(I%4)*75,-562.5+(I/4)*75,-5),FVector(37.5,37.5,5)));
    }
    if(!Garden.Current.Home)PreparePlants();
    GetBatch(TEXT("Wet"));GetBatch(TEXT("Marker:Cube"),TEXT("Oak"));GetBatch(TEXT("Raked:Cube"),TEXT("Soil"));GetBatch(TEXT("Grooves:Cube"),TEXT("Soil"));GetBatch(TEXT("Earth:Cube"),TEXT("Soil"));
}
void AStarterCharacter::PreparePlants() {
    // The collection needs every mesh. Home only loads the families in
    // its own save, adding their stages on the first planting or restore.
    TSet<int> Wanted;
    if(Garden.Current.Home){
        for(const auto& P:Garden.Current.Plants){
            const int Parent=Looks[P.Kind].Parent;
            if(!FormKeys.IsValidIndex(Parent*3)||FormKeys[Parent*3].IsEmpty())Wanted.Add(Parent);
        }
        if(Wanted.IsEmpty())return;
    }
    Zend::Botany::FSurfaces Plants;
    // The second half indexes alternate woody forms. Retain the same fork
    // network for a saved plant across every stage, move, undo and reload.
    FormKeys.SetNum((GroveForm+VarietyCount-GroveStart)*3);
    for(int K=GroveStart;K<VarietyCount;++K){
        if(Garden.Current.Home&&!Wanted.Contains(Looks[K].Parent))continue;
        const float H=Profiles[K].Height;
        for(int S=0;S<3;++S){
            const FString Key=TEXT("Plant:")+FString(UTF8_TO_TCHAR(GroveKeys[K-GroveStart]))
                +(S==0?TEXT("Young"):S==1?TEXT("Developing"):TEXT(""))+TEXT("Leaf");
            auto* B=GetBatch(Key);
            if(!B)continue;
            FormKeys[Looks[K].Parent*3+S].Add(Key);
            const int Range=H<.28f?1090:H<.85f?1820:H<1.9f?2770:H<3.f?4170:13000;
            B->SetCullDistances(0,S==2?Range:FMath::Min(Range,H>=3?(S?4950:2750):(S?2070:1040)));
            B->SetWorldPositionOffsetDisableDistance(S==2?1320:710);
            if(S<2)B->ShadowCacheInvalidationBehavior=EShadowCacheInvalidationBehavior::Rigid;
            if(!S&&H<2)B->SetCastShadow(false);
            B->SetAffectDistanceFieldLighting(false);
            B->SetVisibleInRayTracing(false);
        }
    }
    for(int K=0;K<Zend::PlantCount;++K){
        if(Garden.Current.Home&&!Wanted.Contains(K))continue;
        const float H=Profiles[K].Height;
        // Small specimens are occluded by the rows in front at long range.
        const int Range=H<.25f?1120:H<.5f?1580:H<1.5f?2630:H<3.f?4550:12500;
        for(int Variant=0;Variant<=(SecondCrown[K]?1:0);++Variant)for(int S=0;S<3;++S){
            const FString Form=Zend::Botany::Form(K,S)+(Variant?TEXT("Crown"):TEXT(""));
            for(const FString& Organ:Zend::Botany::Parts(K)){
                const FString Key=TEXT("Plant:")+Form+Organ;
                auto* B=GetBatch(Key);
                if(!B)continue;
                FormKeys[(K+Variant*Zend::PlantCount)*3+S].Add(Key);
                const bool Bark=Organ==TEXT("Stem");
                if(H<1.5f){
                    B->SetWorldPositionOffsetDisableDistance(920);
                    B->SetAffectDistanceFieldLighting(false);
                    B->SetVisibleInRayTracing(false);
                }
                // Young foliage is under half scale and the first two forms
                // have no persistent cuts. Keep their shadows cached across
                // wind frames. Transform changes still invalidate the cache.
                if(S==0&&H<1.5f)B->SetCastShadow(false);
                if(S<2||(Profiles[K].Layer==0&&H<.4f))
                    B->ShadowCacheInvalidationBehavior=EShadowCacheInvalidationBehavior::Rigid;
                if(S<2)B->SetWorldPositionOffsetDisableDistance(S?850:640);
                if(Organ==TEXT("Floret")){
                    B->SetCastShadow(false); // The light flower cores retain the shadow.
                    B->SetCullDistances(0,900);
                }else if(Organ.StartsWith(TEXT("Peel"))){
                    const bool Far=Organ==TEXT("PeelFar");
                    B->InstanceMinDrawDistance=Far?1100:0;
                    B->SetCullDistances(0,Far?(S==0?2940:4800):1100);
                    B->SetCastShadow(!Far);
                }else{
                    // Keep the mature skyline intact. Cap the draw range of
                    // saplings and developing shrubs by their visible size.
                    const int Limit=S==2?Range:S==1?FMath::Min(Range,H>=3.f?5800:2480):
                        FMath::Min(Range,H>=3.f?3280:H>=1.5f?1800:1040);
                    B->SetCullDistances(0,Limit);
                    if(auto* Surface=Plants.Create(this,K,S,Bark))B->SetMaterial(0,Surface);
                }
            }
        }
    }
}
void AStarterCharacter::FilterSpeckles(bool Enabled) {
    auto& Passes=Eye->PostProcessSettings.WeightedBlendables.Array;
    if(Passes.IsValidIndex(VisibilityPass)){
        SpeckleFilter=Enabled;
        Passes[VisibilityPass].Weight=Enabled?1.f:0.f;
    }
}
void AStarterCharacter::BeginPlay() {
    Super::BeginPlay();Test=FParse::Param(FCommandLine::Get(),TEXT("ZendStarterTest"));TestResume=Test&&FParse::Param(FCommandLine::Get(),TEXT("ZendStarterResume"));
    const bool Collection=GetWorld()->URL.HasOption(TEXT("Collection"))||
        (!GetWorld()->URL.HasOption(TEXT("Home"))&&FParse::Param(FCommandLine::Get(),TEXT("ZendCollection")));
    const bool HomeTest=Test&&FParse::Param(FCommandLine::Get(),TEXT("ZendHomeTest"));
    const bool Home=(!Test||HomeTest)&&!Collection;
    SaveFile=FPaths::ProjectSavedDir()/(Home?TEXT("SaveGames/Home.plot"):TEXT("SaveGames/Starter.plot"));
    if(Test){FString Run;FParse::Value(FCommandLine::Get(),TEXT("ZendRun="),Run);if(!Run.StartsWith(TEXT("verify-"))||Run.Len()!=15||Run.Right(8).Contains(TEXT("/"))||Run.Right(8).Contains(TEXT("\\"))){UE_LOG(LogTemp,Error,TEXT("Invalid starter test folder"));FPlatformMisc::RequestExit(false);return;}TestFolder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/Run);SaveFile=TestFolder/(Home?TEXT("Home.plot"):TEXT("Starter.plot"));}
    if(auto* Pass=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_GardenVisibility.M_GardenVisibility"))){
        VisibilityPass=Eye->PostProcessSettings.WeightedBlendables.Array.Add(FWeightedBlendable(1.f,Pass));
    }else UE_LOG(LogTemp,Error,TEXT("Starter missing garden visibility pass"));
    if(Home)Garden.StartHome();else Garden.New(!Test||HomeTest);
    FString Bytes;
    if((!Test||TestResume||HomeTest) && IFileManager::Get().FileExists(*SaveFile)){
        State Loaded;
        ProtectSave=!FFileHelper::LoadFileToString(Bytes,*SaveFile)||!Zend::Starter::Decode(TCHAR_TO_UTF8(*Bytes),Loaded)||Loaded.Home!=Home;
        if(!ProtectSave)Garden.Current=std::move(Loaded);
    }
    if(!Home&&!Test&&!ProtectSave&&!Garden.Current.Arboretum){Garden.InstallExhibition();Dirty=true;SaveTimer=1;}
    Environment=GetWorld()->SpawnActorDeferred<ASeasonPawn>(ASeasonPawn::StaticClass(),FTransform::Identity);Environment->EnvironmentOnly=true;Environment->PersonalGarden=Home;UGameplayStatics::FinishSpawningActor(Environment,FTransform::Identity);
    BuildWorld();SetActorLocation(FVector(-750,-150,94));
    if(auto* PC=Cast<APlayerController>(GetController())){PC->SetControlRotation(FRotator(-15,0,0));PC->SetInputMode(FInputModeGameOnly());PC->bShowMouseCursor=false;PC->bEnableClickEvents=true;}
    Ready=true;Sync();RestorePose();Tell(ProtectSave?TEXT("Save could not be read. It is protected; restore a backup in Settings."):Home?TEXT("WASD to wander    ·    Tab for seeds and tools    ·    J for hints"):TEXT("Welcome. Tab opens seeds, shop and baskets. Grow two cosmos for Hazel."));
}
float AStarterCharacter::PlantZ(const Plant& P) const {
    const int O=Garden.ObjectIndex(P.Container);return O>=0?Garden.Height(P.X,P.Y)+Objects[Garden.Current.Props[O].Kind].Height-6:Garden.Height(P.X,P.Y)+.5f;
}
void AStarterCharacter::RenderPlants() {
    struct FPlantInstances { TArray<FTransform> Poses; TArray<float> Values; };
    TMap<FString,FPlantInstances> Groups;
    ShootSlots.Reset();PickDirty=true;
    auto* Markers=GetBatch(TEXT("Marker:Cube"),TEXT("Oak"));Markers->ClearInstances();
    for(int I=0;I<int(Garden.Current.Plants.size());++I) {
        const auto& P=Garden.Current.Plants[I];if(P.Wild && P.Cuts>=3)continue;
        const float F=I<int(Growth.Shown.size())?Growth.Shown[I]:Fraction(P),Scale=(.12f+.88f*F)*(1-std::min(2,P.Cuts)*.2f);
        const float Fit=VisualFit[I];
        const auto& FormSize=Looks[P.Kind];
        const float Width=FormSize.Width*Fit*(1-P.Pruned*(Profiles[P.Kind].Layer>=2?.20f:.07f)),Height=FormSize.Height*(SolidCrop(P.Kind)?Fit:1.f)*(1-P.Pruned*.30f);
        const auto W=Growth.Weights(I);
        const auto Habit=GrowthHabit(P.Kind);
        const float HabitSeed=FMath::Frac(P.UID*.61803398875);
        for(int S=0;S<3;++S)if(W[S]>.00001f){
            const float Size=Scale*Zend::GrowthMotion::FormScale(W[S]);
            const FTransform Pose(FRotator(0,P.UID*137.5f,0),FVector(P.X,P.Y,PlantZ(P)),FVector(Width,Width*Habit.Depth,Height)*Size);
            const int Form=PlantForm(P);
            if(S==2&&ShootCount(P)&&!FormKeys[Form*3+S].IsEmpty())
                ShootSlots.Add(P.UID,Groups.FindOrAdd(FormKeys[Form*3+S][0]).Poses.Num());
            for(const FString& Key:FormKeys[Form*3+S]){
                auto& Group=Groups.FindOrAdd(Key);
                Group.Poses.Add(Pose);
                Group.Values.Add(HabitSeed);
                Group.Values.Add(Size);
                Group.Values.Add(S==2?P.Trim&16383u:0u);
                Group.Values.Add(S==2?P.Trim>>14:0u);
                Group.Values.Add(S==2&&P.UID==AimUID?AimShoot+1+32*AimKeep:0);
                for(int N=0;N<10;++N)Group.Values.Add(S==2?PackedStops(P,N):0);
                Group.Values.Add(FormSize.Red);
                Group.Values.Add(FormSize.Green);
                Group.Values.Add(FormSize.Blue);
                Group.Values.Add(Habit.Rise*Width);
                Group.Values.Add(Habit.Length*Height);
            }
        }
        if(F<.52f && !P.Wild)Markers->AddInstance(FTransform(FRotator(0,0,-8),FVector(P.X-10,P.Y,PlantZ(P)+6),FVector(.02,.035,.12)));
    }
    for(auto& Pair:Batches)if(Pair.Key.StartsWith(TEXT("Plant:"))){
        auto* B=Pair.Value;
        auto* Group=Groups.Find(Pair.Key);
        if(!Group){if(B->GetInstanceCount())B->ClearInstances();continue;}
        auto& V=Group->Poses;
        bool Changed=B->GetInstanceCount()!=V.Num();
        if(Changed){
            B->ClearInstances();
            B->AddInstances(V,false,false,false);
        }else{
            for(int I=0;I<V.Num();++I){
                FTransform Old;
                B->GetInstanceTransform(I,Old);
                if(!V[I].Equals(Old,.00001)){
                    B->BatchUpdateInstancesTransforms(0,V,false,true,false);
                    break;
                }
            }
        }
        if(Changed||B->PerInstanceSMCustomData!=Group->Values){
            B->SetCustomData(0,V.Num()-1,Group->Values,true);
        }
    }
}
void AStarterCharacter::Sync(bool Animate) {
    if(Garden.Current.Home)PreparePlants();
    std::vector<Zend::Flower> Display;std::vector<int> IDs;
    for(const auto& P:Garden.Current.Plants){Display.push_back({P.X,P.Y,P.Kind,Fraction(P),P.Water>0});IDs.push_back(P.UID);}
    if(!Animate||IDs!=VisualIDs||Garden.Current.ReducedMotion)Growth.Snap(Display);else Growth.Begin(Display);
    // Clearance uses the mature crown, independent of the interpolated growth stage.
    std::vector<Plant> Solids;
    for(const auto& P:Garden.Current.Plants)if(SolidCrop(P.Kind))Solids.push_back(P);
    VisualFit.Reset();
    for(const auto& P:Garden.Current.Plants)
        VisualFit.Add(Garden.Fit(P.Kind,P.X,P.Y,P.Container,P.UID,&Solids));
    VisualIDs=IDs;RenderPlants();
    // A small scoop of soil around the roots. Clip its spreading skirt to
    // the bed and leave pots, paths, open grass and the hoe pad untouched.
    TArray<FTransform> Mounds[3];
    for(const auto& P:Garden.Current.Plants){
        if(P.Container||P.Wild)continue;
        const int Plot=Garden.FixedBed(P.X,P.Y);
        if(Plot<0)continue;
        const auto B=Bed(Plot);
        const float Room=FMath::Min(B.Width*.5f-FMath::Abs(B.X-P.X),B.Depth*.5f-FMath::Abs(B.Y-P.Y));
        const float Radius=FMath::Min(Room-5.f,FMath::Clamp(Profiles[P.Kind].Base*.56f,6.f,18.f));
        if(Radius<4.f)continue;
        Mounds[P.UID%3].Emplace(FRotator(0,P.UID*137.5f,0),FVector(P.X,P.Y,PlantZ(P)-.4f),
                                FVector(Radius/14.f,Radius/14.f,.86f));
    }
    for(int I=0;I<3;++I)if(auto* B=GetBatch(FString::Printf(TEXT("RootEarth%d"),I))){
        B->ClearInstances();
        if(Mounds[I].Num())B->AddInstances(Mounds[I],false,false,false);
    }
    SyncBeds();
    Environment->DressLawn(Garden);
    SyncFurniture();
    for(const auto* Key:{TEXT("Wet"),TEXT("Raked:Cube"),TEXT("Grooves:Cube"),TEXT("Earth:Cube")})
        Batches[Key]->ClearInstances();
    for(const auto& W:Garden.Current.Wet)Add(TEXT("Wet"),FTransform(FRotator::ZeroRotator,FVector(W.X,W.Y,Garden.Height(W.X,W.Y)+.6),FVector(W.Radius/100.f)));
    for(const auto& P:Garden.Current.Paths){Cube(TEXT("Raked"),FVector(P.X,P.Y,.35),FVector(P.Width,P.Width,.5),TEXT("Soil"));for(int I=-4;I<=4;++I)Cube(TEXT("Grooves"),FVector(P.X,P.Y+I*P.Width/10,.8),FVector(P.Width,1,.5),TEXT("Soil"));}
    for(int I=0;!Garden.Current.Home&&I<16;++I){const float H=Garden.Current.Terrain[I];const FVector At(487.5+(I%4)*75,-562.5+(I/4)*75,(H-10)/2);Cube(TEXT("Earth"),At,FVector(74.8,74.8,H+10),TEXT("Soil"));TerrainColliders[I]->SetBoxExtent(FVector(37.5,37.5,(H+10)/2));TerrainColliders[I]->SetWorldLocation(At);}
    if(Environment)Environment->SetEnvironment(Garden.Current.Day,Garden.Current.Rain,Garden.Current.Dusk,Garden.Current.Cut,GetActorLocation(),Seated);
}
// Watering, harvesting and growth do not change the furniture. Preserve
// registered lights and collision bodies across these frequent actions.
void AStarterCharacter::SyncFurniture(){
    const auto& Plot=Garden.Current;
    if(PropsReady&&MountedTerrain==Plot.Terrain&&PropsAtDusk==Plot.Dusk&&MountedProps==Plot.Props)return;
    Ponds.Reset();
    SwimDelay=0;
    MountedProps=Plot.Props;
    PropsAtDusk=Plot.Dusk;
    MountedTerrain=Plot.Terrain;
    PropsReady=true;
    for(auto* C:PropColliders)C->DestroyComponent();PropColliders.Reset();for(auto* L:PropLights)L->DestroyComponent();PropLights.Reset();
    for(auto& Pair:Batches)if(Pair.Key.StartsWith(TEXT("Prop:")))Pair.Value->ClearInstances();
    for(const auto& O:Garden.Current.Props) {
        const auto& Spec=Objects[O.Kind];const float Z=Garden.Height(O.X,O.Y);const FTransform Pose(FRotator(0,O.Yaw,0),FVector(O.X,O.Y,Z));
        if(O.Kind==15)Ponds.Add(Pose);
        for(const FString& Part:FurnitureParts(O.Kind))Add(FString(TEXT("Prop:"))+Part,Pose);
        if(O.Kind==5||O.Kind==15||(O.Kind>=36&&O.Kind<=38)){
            const bool Pond=O.Kind==15;
            const float Bulb=O.Kind==36?36:O.Kind==37?220:O.Kind==38?125:73;
            auto* L=NewObject<UPointLightComponent>(WorldActor);
            WorldActor->AddInstanceComponent(L);
            L->SetupAttachment(WorldActor->GetRootComponent());
            L->SetIntensity(Garden.Current.Dusk?(Pond?520:650):0);
            L->SetLightColor(FLinearColor(1,.57,.24));
            L->SetAttenuationRadius(Pond?385:300);
            L->SetCastShadows(false);
            L->RegisterComponent();
            // Local right/forward from pond.py become Unreal Y/X.
            L->SetWorldLocation(Pose.TransformPosition(Pond?FVector(91.5,119,57):FVector(0,0,Bulb)));
            PropLights.Add(L);
        }
        // Reserve the full footprint for planting, but allow a walk through
        // open frames. Local coordinates below are Unreal forward/right in cm.
        auto Solid=[&](FVector Center,FVector Extent,double Yaw=0){
            PropColliders.Add(Box(Pose.TransformPosition(Center),Extent,FRotator(0,O.Yaw+Yaw,0),O.UID));
        };
        const FString Mesh=UTF8_TO_TCHAR(Spec.Mesh);
        if(Mesh==TEXT("KitArbor")){
            for(int S:{-1,1})Solid(FVector(0,S*85,95),FVector(34,13,95));
            Solid(FVector(0,0,233),FVector(40,100,16));
        }else if(Mesh==TEXT("Pergola")||Mesh==TEXT("KitShadeCanopy")){
            const bool Timber=Mesh==TEXT("Pergola");
            for(int S:{-1,1})for(int D:{-1,1})
                Solid(FVector(S*(Timber?162:137),D*(Timber?128:169),110),FVector(11,11,110));
            Solid(FVector(0,0,Timber?249:214),FVector(Spec.X,Spec.Y,13));
        }else if(Mesh==TEXT("KitGazebo")){
            Solid(FVector(0,0,6),FVector(137,121,6));
            for(int S:{-1,1})for(int D:{-1,1}){
                Solid(FVector(S*142,D*82,117),FVector(10,10,117));
                Solid(FVector(S*71,D*123,49),FVector(83,6,45),-S*D*30);
            }
            for(int S:{-1,1})Solid(FVector(0,S*164,117),FVector(10,10,117));
            Solid(FVector(0,0,244),FVector(158,158,19));
        }else if(Mesh==TEXT("KitArchedBridge")){
            for(int I=-6;I<=6;++I){
                const double Y=28.*I;
                const double Deck=39.-36.*FMath::Square(Y/184.);
                Solid(FVector(0,Y,Deck*.5),FVector(67,14,Deck*.5));
                for(int S:{-1,1})Solid(FVector(S*64,Y,Deck+37),FVector(5,14,41));
            }
        }else Solid(FVector(0,0,Spec.Height/2),FVector(Spec.X,Spec.Y,Spec.Height/2));
    }
}

void AStarterCharacter::Tell(const FString& Text) { Message=Text;MessageTime=5; }
void AStarterCharacter::Cancel() {
    if(AimUID)Highlight(AimUID,-1);
    NearbyTips.Reset();AimUID=0;AimShoot=-1;AimKeep=0;MapleFork=-1;Linking=false;
    BuildKind=-1;MovingPlant=MovingProp=0;StoredIndex=-1;Stroke=false;for(auto* Part:Previews)Part->DestroyComponent();Previews.Reset(); }
void AStarterCharacter::SetTool(int Value) {
    Cancel();Tool=FMath::Clamp(Value,0,8);Precision=Tool==3;
    if(Precision)Layer=-1;
    if(Tool==8&&Garden.Current.Home)MessageTime=0;
    else Tell(Precision?TEXT("Aim at a mature branch    ·    Only the gold part will be cut"):ToolNames[Tool]);
}
void AStarterCharacter::OpenMenu(int Page) {
    Menu=Page>=0?true:!Menu;if(Menu)Quiet=false;if(Page>=0)MenuPage=Page;Cancel();Cooldown=.2f;if(!Menu)AwaitRelease=true;
    if(auto* PC=Cast<APlayerController>(GetController())){PC->bShowMouseCursor=Menu;if(Menu){FInputModeGameAndUI Input;Input.SetHideCursorDuringCapture(false);Input.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);PC->SetInputMode(Input);}else PC->SetInputMode(FInputModeGameOnly());}
}
void AStarterCharacter::Changed(bool Animate) { Dirty=true;SaveTimer=.7f;Sync(Animate); }
void AStarterCharacter::Sit() {
    if(Seated){SetActorLocation(StandPosition);Eye->SetRelativeLocation(FVector(0,0,74));GetCharacterMovement()->SetMovementMode(MOVE_Walking);Seated=false;Tell(TEXT("Back on your feet"));return;}
    FVector Seat(65,-280,100);float Best=FVector::Dist2D(GetActorLocation(),Seat);
    for(const auto& O:Garden.Current.Props)if(O.Kind==1||O.Kind==4){const FVector S(O.X,O.Y,Garden.Height(O.X,O.Y)+100);const float D=FVector::Dist2D(GetActorLocation(),S);if(D<Best){Best=D;Seat=S;}}
    if(Best>190){Tell(TEXT("Walk beside a chair or bench to sit"));return;}
    StandPosition=GetActorLocation();Seated=true;GetCharacterMovement()->StopMovementImmediately();GetCharacterMovement()->DisableMovement();SetActorLocation(Seat,false);Eye->SetRelativeLocation(FVector(0,0,22));Tell(TEXT("B to stand. Your garden can wait."));
}
void AStarterCharacter::Aim() {
    const FVector Head=Eye->GetComponentLocation();
    const FVector Camera=ViewOrigin(Head,Eye->GetComponentRotation());
    // Preserve the same reach when the camera pulls back. Do not pick
    // plants between the gardener and the shoulder camera.
    const FVector From=Camera+Eye->GetForwardVector()*FMath::Max(0.,
        FVector::DotProduct(Head-Camera,Eye->GetForwardVector())-26.);
    const double Range=Precision&&BuildKind<0?1000.:570.;
    const FVector To=From+Eye->GetForwardVector()*Range;
    FCollisionQueryParams Params;Params.AddIgnoredActor(this);FHitResult Hit;
    Reach=GetWorld()->LineTraceSingleByChannel(Hit,From,To,ECC_Visibility,Params);
    if(Reach)Target=Hit.ImpactPoint;
    if(Precision||AimUID||MapleFork>=0)AimShootAt(From,Eye->GetForwardVector(),Reach?Hit.Distance:Range);
}
FTransform AStarterCharacter::MaturePose(int I) const {
    const auto& P=Garden.Current.Plants[I];
    const float Fit=VisualFit[I];
    const auto& FormSize=Looks[P.Kind];
    const float Width=FormSize.Width*Fit*(1-P.Pruned*(Profiles[P.Kind].Layer>=2?.20f:.07f));
    const float Height=FormSize.Height*(SolidCrop(P.Kind)?Fit:1.f)*(1-P.Pruned*.30f);
    return FTransform(FRotator(0,P.UID*137.5f,0),FVector(P.X,P.Y,PlantZ(P)),
        FVector(Width,Width*GrowthHabit(P.Kind).Depth,Height)*(1-std::min(2,P.Cuts)*.2f));
}
// The organ layers share one ordering. A hovering cursor only touches
// the selected instance, leaving the rest of the garden batched.
void AStarterCharacter::Highlight(int UID,int Shoot,bool UpdateMask) {
    const int* Slot=ShootSlots.Find(UID);
    if(!Slot)return;
    const int I=Garden.PlantIndex(UID);
    if(I<0)return;
    const auto& P=Garden.Current.Plants[I];
    for(const auto& Key:FormKeys[PlantForm(P)*3+2]){
        auto* B=Batches[Key];
        if(UpdateMask){
            B->SetCustomDataValue(*Slot,2,float(P.Trim&16383u),false);
            B->SetCustomDataValue(*Slot,3,float(P.Trim>>14),false);
            for(int N=0;N<10;++N)B->SetCustomDataValue(*Slot,5+N,float(PackedStops(P,N)),false);
        }
        B->SetCustomDataValue(*Slot,4,Shoot<0?0.f:float(Shoot+1+32*AimKeep),true);
    }
}

// Only build world-space segments when someone actually uses fine pruning.
// RenderPlants invalidates them on growth, a move, a broad cut or an undo.
// Snipping an individual shoot changes its bit only, never the plant pose.
FVector AStarterCharacter::ShootPoint(int I,const float* Local,const FTransform& Pose) const {
    const auto Habit=GrowthHabit(Garden.Current.Plants[I].Kind);
    FVector Out=Pose.TransformPosition(FVector(Local[0],Local[1],Local[2]));
    // Mirror the shared material's still-air arch so the target follows
    // the variety, including after a broad cut and clearance adjustment.
    const double Radius=std::hypot(Local[0],Local[1]);
    Out.Z+=Habit.Rise*Pose.GetScale3D().X*Radius*FMath::Clamp(Local[2]*.052,0.,1.);
    return Out;
}
void AStarterCharacter::CacheShoots(){
    PickPlants.Reset();PickStems.Reset();
    for(int I=0;I<int(Garden.Current.Plants.size());++I){
        const auto& P=Garden.Current.Plants[I];
        if(!Garden.CanShape(P)||Growth.Weights(I)[2]<.995f)continue;
        const FTransform Pose=MaturePose(I);
        const int First=PickStems.Num();
        FBox Box(ForceInit);
        auto Point=[&](const float* V){return ShootPoint(I,V,Pose);};
        for(int J=0;J<ShootCount(P);++J){
            const auto& S=BranchLine(P,J);
            const FVector Root=Point(S.Base),Tip=Point(S.Tip);
            Box+=Root;Box+=Tip;
            PickStems.Add(FPickStem{Root,Tip,
                FMath::Clamp(FVector::Dist(Root,Tip)*.095,2.4,14.)});
        }
        // Largest hit radius is 14 cm plus 1.4 percent of a 1000 cm ray.
        PickPlants.Add(FPickPlant{Box.GetCenter(),Box.GetExtent().Size()+28.,I,First,ShootCount(P)});
    }
    PickDirty=false;
}
void AStarterCharacter::AimShootAt(FVector From,FVector Ray,double Limit) {
    int UID=0,Choice=-1,Keep=0;
    double Best=1.e9;
    NearbyTips.Reset();
    const bool Active=Precision&&Tool==3&&!Menu&&!Quiet&&!Seated&&BuildKind<0;
    if(Active&&PickDirty)CacheShoots();
    const FVector End=From+Ray*Limit;
    if(Active)for(const FPickPlant& Group:PickPlants){
        const double Along=FMath::Clamp(FVector::DotProduct(Group.Centre-From,Ray),0.,Limit);
        if(FVector::DistSquared(Group.Centre,From+Along*Ray)>FMath::Square(Group.Radius+Along*.13))continue;
        const auto& P=Garden.Current.Plants[Group.PlantIndex];
        if(Layer>=0&&Profiles[P.Kind].Layer!=Layer)continue;
        for(int J=0;J<Group.Count;++J){
            if(P.Trim&(1u<<J))continue;
            const auto& Stem=PickStems[Group.First+J];
            FVector Look,Hit;
            const FVector Axis=Stem.Tip-Stem.Start;
            const double Span=P.Stops[J]?P.Stops[J]/255.:1.;
            FMath::SegmentDistToSegmentSafe(From,End,Stem.Start+Axis*(AlongBranch?0.:.18*Span),
                Stem.Start+Axis*Span,Look,Hit);
            const double D=FVector::DotProduct(Hit-From,Ray);
            if(D<12||D>Limit)continue;
            // Show a handful of nearby cuttable tips before a branch is
            // selected. A closer solid surface still stops the ray.
            const FVector EndPoint=Stem.Start+Axis*Span;
            const double Depth=FVector::DotProduct(EndPoint-From,Ray);
            if(Depth>20&&Depth<=Limit&&FVector::DistSquared(EndPoint,From+Depth*Ray)<FMath::Square(Depth*.29))
                NearbyTips.Add(EndPoint);
            const double Gap=FVector::Dist(Look,Hit);
            const double Radius=Stem.Radius+D*.014;
            const double Score=Gap/Radius+D*.001;
            if(Gap<Radius&&Score<Best){
                const int At=FMath::RoundToInt(255.*FVector::DotProduct(Hit-Stem.Start,Axis)/FMath::Max(.001,Axis.SizeSquared()));
                Keep=AlongBranch?FMath::Clamp(At,0,P.Stops[J]?P.Stops[J]-1:254):0;
                UID=P.UID;Choice=J;Best=Score;CutHere=Hit;
                CutBase=Stem.Start+Axis*(Keep/255.);
                CutTip=Stem.Start+Axis*Span;
            }
        }
    }
    if(UID!=AimUID||Choice!=AimShoot||Keep!=AimKeep){
        if(AimUID!=UID)Highlight(AimUID,-1);
        AimUID=UID;AimShoot=Choice;AimKeep=Keep;Highlight(UID,Choice);
    }
    MapleFork=-1;
    if(Active&&!UID&&!AlongBranch&&Environment){
        const int Fork=Environment->StarterBranch(From,Ray);
        if(Fork>=0&&FVector::Dist(From,Environment->Perches[Fork])<=Limit){
            MapleFork=Fork;CutBase=CutTip=CutHere=Environment->Perches[Fork];
        }
    }
    if(UID||MapleFork>=0)NearbyTips.Reset();
    else if(NearbyTips.Num()>6){
        NearbyTips.Sort([&](const FVector& A,const FVector& B){
            return FVector::DistSquared(A,From+Ray*FVector::DotProduct(A-From,Ray))<
                   FVector::DistSquared(B,From+Ray*FVector::DotProduct(B-From,Ray));
        });
        NearbyTips.SetNum(6,EAllowShrinking::No);
    }
    if(Active){Reach=UID!=0||MapleFork>=0;if(Reach)Target=CutHere;}
}
bool AStarterCharacter::Action(bool First) {
    Garden.Error.clear();
    if(Tool==3&&Precision&&!Seated&&BuildKind<0){
        if(Reach&&MapleFork>=0){
            if(!Garden.CutBranch(MapleFork))return false;
            MapleFork=-1;Reach=false;Tell(TEXT("Maple branch shaped    ·    Z undo"));return true;
        }
        if(!Reach||!AimUID){Garden.Error="Aim at a mature stem or bough. R for broad pruning.";return false;}
        const bool Cut=Garden.Snip(AimUID,AimShoot,AimKeep);
        if(Cut){Highlight(AimUID,-1,true);AimUID=0;AimShoot=-1;Reach=false;Tell(TEXT("One shoot trimmed   ·   Z undo   ·   R area"));}
        return Cut;
    }
    if(!Reach||Seated){Garden.Error="Walk closer and aim at a planting spot";return false;}
    const float X=Target.X,Y=Target.Y;
    const int O=Garden.ObjectAt(X,Y),P=Garden.Nearest(X,Y,Layer);
    const int Container=O>=0 && Objects[Garden.Current.Props[O].Kind].Container ? Garden.Current.Props[O].UID : 0;
    if(BuildKind>=0){const bool Did=Garden.Buy(BuildKind,X,Y,BuildYaw,GetActorLocation().X,GetActorLocation().Y);if(Did){Cancel();Tool=0;Tell(TEXT("Placed. Z undoes the purchase; Remove packs it away for a full refund."));}return Did;}
    if(StoredIndex>=0){const bool Did=Garden.Replant(StoredIndex,X,Y,Container);if(Did){Cancel();Tool=0;Tell(TEXT("Replanted with its saved growth and care"));}return Did;}
    if(Tool==1)return Garden.PlantAt(Seed,X,Y,Container,First);
    if(Tool==2)return Garden.Water(X,Y,First);
    if(Tool==3)return Garden.Prune(X,Y,PruneWidth,First);
    if(Tool==4)return Garden.Gather(X,Y,First);
    if(Tool==5) {
        if(MovingProp){const bool Did=Garden.MoveObject(MovingProp,X,Y,BuildYaw,GetActorLocation().X,GetActorLocation().Y);if(Did)Cancel();return Did;}
        if(MovingPlant){const bool Did=Garden.MovePlant(MovingPlant,X,Y,Container);if(Did)Cancel();return Did;}
        if(O>=0 && (Layer<0||P<0)){MovingProp=Garden.Current.Props[O].UID;BuildYaw=Garden.Current.Props[O].Yaw;Tell(TEXT("Choose a new home. Q/E rotates; right mouse cancels."));return false;}
        if(P>=0 && !Garden.Current.Plants[P].Wild){MovingPlant=Garden.Current.Plants[P].UID;Tell(TEXT("Choose soil or an empty pot. Right mouse cancels."));return false;}
        Garden.Error="Aim at your plant or a purchased object";return false;
    }
    if(Tool==6){if(O>=0&&(Layer<0||P<0))return Garden.Pack(Garden.Current.Props[O].UID);if(P>=0)return Garden.Lift(Garden.Current.Plants[P].UID);Garden.Error="Choose a planted item or purchased object";return false;}
    if(Tool==7)return Garden.Rake(X,Y,First);
    if(Tool==8&&Garden.Current.Home){
        const FVector Start=!First&&Linking&&FVector::Dist2D(LastDab,Target)<180?LastDab:Target;
        Linking=true;LastDab=Target;
        return Garden.Paint(Start.X,Start.Y,X,Y,BrushRadius,Finish,First);
    }
    if(Tool==8){if(FVector::Dist2D(GetActorLocation(),Target)<90){Garden.Error="Step off the square before shaping its ground";return false;}return Garden.Hoe(X,Y,HoeRaise,First);}
    return false;
}
void AStarterCharacter::ShowCursor() {
    if(Menu||Quiet||!Reach){for(auto* Part:Previews)Part->SetVisibility(false);return;}
    if(BuildKind<0&&((Tool==3&&Precision)||(Tool==8&&Garden.Current.Home)))return;
    const int O=Garden.ObjectAt(Target.X,Target.Y),Container=O>=0&&Objects[Garden.Current.Props[O].Kind].Container?Garden.Current.Props[O].UID:0;
    bool Valid=true;float Width=18;
    int Kind=BuildKind;const int MovingO=Garden.ObjectIndex(MovingProp);if(MovingO>=0)Kind=Garden.Current.Props[MovingO].Kind;
    if(Kind>=0){Valid=Garden.CanObject(Kind,Target.X,Target.Y,BuildYaw,MovingProp,GetActorLocation().X,GetActorLocation().Y);if(BuildKind>=0)Valid&=Garden.Current.Coins>=Objects[Kind].Price;Width=FMath::Max(Objects[Kind].X,Objects[Kind].Y);}
    else if(Tool==1||MovingPlant||StoredIndex>=0){int K=Seed;const int P=Garden.PlantIndex(MovingPlant);if(P>=0)K=Garden.Current.Plants[P].Kind;if(StoredIndex>=0&&StoredIndex<int(Garden.Current.Stored.size()))K=Garden.Current.Stored[StoredIndex].Kind;Width=Container?20.f:Crown(K);Valid=Garden.CanPlant(K,Target.X,Target.Y,Container,MovingPlant);}
    if(Tool==2)Width=65+Garden.Current.Upgrades[0]*125;
    if(Tool==3)Width=PruneWidth/2;if(Tool==4)Width=65+40*Garden.Current.Upgrades[4];if(Tool==7)Width=(110+40*Garden.Current.Upgrades[3])/2;if(Tool==8)Width=37.5;
    const auto Colour=Valid?FColor(127,215,134):FColor(235,104,79);
    if(Kind<0&&(Tool==1||Tool==2||MovingPlant||StoredIndex>=0)){
        DrawDebugCircle(GetWorld(),Target+FVector(0,0,3),Width,64,Colour,false,0,0,1.5f,FVector::ForwardVector,FVector::RightVector,false);
    }else DrawDebugBox(GetWorld(),Target+FVector(0,0,2),FVector(Width,Width,1),FQuat::Identity,Colour,false,0,0,1.4f);
    for(auto* Part:Previews)Part->SetVisibility(false);
    if(Kind<0)return;
    const FTransform Pose(FRotator(0,BuildYaw,0),FVector(Target.X,Target.Y,Garden.Height(Target.X,Target.Y)));
    const TArray<FString> Parts=FurnitureParts(Kind);
    for(int I=0;I<Parts.Num();++I){
        if(I==Previews.Num()){
            auto* Part=NewObject<Batch>(WorldActor);
            WorldActor->AddInstanceComponent(Part);
            Part->SetupAttachment(WorldActor->GetRootComponent());
            Part->SetMobility(EComponentMobility::Movable);
            Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Part->SetCastShadow(false);
            auto* Source=GetBatch(TEXT("Prop:")+Parts[I]);
            if(!Source){Part->DestroyComponent();return;}
            Part->SetStaticMesh(Source->GetStaticMesh());
            Part->RegisterComponent();
            Previews.Add(Part);
        }
        auto* Part=Previews[I];
        Part->SetVisibility(true);
        if(Part->GetInstanceCount())Part->UpdateInstanceTransform(0,Pose,false,true);
        else Part->AddInstance(Pose);
    }
}
void AStarterCharacter::ReadInput(float Delta) {
    auto* PC=Cast<APlayerController>(GetController());if(!PC)return;
    auto Tap=[&](FKey K){return PC->WasInputKeyJustPressed(K);};auto Held=[&](FKey K){return PC->IsInputKeyDown(K);};
    if(Tap(EKeys::Tab)){OpenMenu();return;}if(Tap(EKeys::Escape)){if(Menu)OpenMenu();else if(BuildKind>=0||MovingPlant||MovingProp||StoredIndex>=0){Cancel();Tell(TEXT("Cancelled; nothing spent or moved"));}else OpenMenu(4);return;}
    if(Menu)return;
    float DX,DY;PC->GetInputMouseDelta(DX,DY);FRotator R=PC->GetControlRotation();R.Yaw+=DX*Garden.Current.Sensitivity;R.Pitch=FMath::Clamp(FRotator::NormalizeAxis(R.Pitch)+DY*Garden.Current.Sensitivity,-85.f,85.f);PC->SetControlRotation(R);
    const bool Kneel=Held(EKeys::LeftControl)&&!Seated;
    Eye->SetRelativeLocation(FVector(0,0,FMath::FInterpTo(Eye->GetRelativeLocation().Z,Seated?22.f:Kneel?-24.f:74.f,Delta,9)));
    GetCharacterMovement()->MaxWalkSpeed=Kneel?90:Held(EKeys::LeftShift)?550:320;
    if(!Seated){const float F=float(Held(EKeys::W)||Held(EKeys::Up))-float(Held(EKeys::S)||Held(EKeys::Down)),S=float(Held(EKeys::D)||Held(EKeys::Right))-float(Held(EKeys::A)||Held(EKeys::Left));const FRotator Yaw(0,R.Yaw,0);FVector Input=Yaw.RotateVector(FVector(F,S,0)).GetClampedToMaxSize(1);AddMovementInput(Input);if(Tap(EKeys::SpaceBar))Jump();if(PC->WasInputKeyJustReleased(EKeys::SpaceBar))StopJumping();}
    if(Garden.Current.Home&&Tap(EKeys::J))MenuAction(TEXT("hints"));
    if(Tap(EKeys::V))MenuAction(TEXT("view"));
    if(Tap(EKeys::N))MenuAction(TEXT("hands"));
    if(Tap(EKeys::B))Sit();if(Tap(EKeys::T))Torch->ToggleVisibility();if(Tap(EKeys::H)){Quiet=!Quiet;Cancel();}
    const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
    for(int I=0;I<9;++I)if(Tap(Keys[I])){Quiet=false;SetTool(I);}
    if(Tap(EKeys::L)){Layer=(Layer+2)%5-1;Tell(Layer<0?TEXT("Target all layers and objects"):FString::Printf(TEXT("Target layer %d: %s"),Layer,Layer==0?TEXT("groundcover"):Layer==1?TEXT("flowers"):Layer==2?TEXT("shrubs"):TEXT("trees")));}
    if(Tap(EKeys::LeftBracket)||Tap(EKeys::RightBracket)){
        const int D=Tap(EKeys::RightBracket)?1:-1;
        if(Tool==8&&Garden.Current.Home)BrushRadius=FMath::Clamp(BrushRadius+D*12.5f,25.f,150.f);
        else if(Tool==3)PruneWidth=FMath::Clamp(PruneWidth+D*13.f,40.f,Garden.PruneMax());else{SetTool(1);Seed=(Seed+D+VarietyCount)%VarietyCount;Tell(PlantName(Seed));}
    }
    if(Tap(EKeys::RightMouseButton)){Cancel();Tell(TEXT("Cancelled"));}
    if((BuildKind>=0||MovingProp) && (Tap(EKeys::Q)||Tap(EKeys::E)))BuildYaw=FMath::Fmod(BuildYaw+(Tap(EKeys::E)?15.f:345.f),360.f);
    else if(Tap(EKeys::E) && FVector::Dist2D(GetActorLocation(),FVector(-760,-610,0))<230)OpenMenu(1);

    if(Tap(EKeys::R)&&Tool==3&&BuildKind<0){
        Precision=!Precision;Stroke=false;AwaitRelease=Held(EKeys::LeftMouseButton);Aim();
        Tell(Precision?TEXT("Click to snip   ·   hold Alt to cut at cursor   ·   R area"):TEXT("Prune area   ·   [ ] width   ·   R individual shoot"));
        return;
    }
    if(Tap(EKeys::R)&&Tool==8&&Garden.Current.Home){
        Finish=(Finish+1)%3;Linking=Stroke=false;MessageTime=0;AwaitRelease=Held(EKeys::LeftMouseButton);return;
    }
    if(Tap(EKeys::R)&&Tool==8){HoeRaise=!HoeRaise;Tell(HoeRaise?TEXT("Hoe: raise ground"):TEXT("Hoe: lower ground"));}
    if(Tap(EKeys::Z)){Cancel();if(Garden.Undo()){Changed();Tell(TEXT("Undone"));}return;}
    if(Tap(EKeys::G)){Cancel();Garden.Morning();Changed(true);Tell(TEXT("A new morning. Plants grow, water reserves fall and pruning recovers."));return;}
    if(Tap(EKeys::F)&&Environment){
        const int Cut=Environment->StarterBranch(Eye->GetComponentLocation(),Eye->GetForwardVector());
        if(Garden.CutBranch(Cut)){Changed();Tell(TEXT("Maple branch shaped. Z restores it."));}else Tell(TEXT("Aim at a maple bough to shape it"));
    }
    if(AwaitRelease){if(!Held(EKeys::LeftMouseButton))AwaitRelease=false;return;}
    if(!Held(EKeys::LeftMouseButton)){Stroke=Linking=false;return;}
    if(!Reach)Linking=false;
    if(Cooldown>0||Quiet)return;
    const bool Repeat=Tool==1||Tool==2||Tool==4||Tool==7||Tool==8;
    if(!Repeat&&!Tap(EKeys::LeftMouseButton))return;
    const bool SingleCut=Tool==3&&Precision&&BuildKind<0;
    const bool Did=Action(!Stroke);if(Did){if(Tool==HeldTool){UseTime=1;PourSpot=Target;}
        Stroke=true;
        if(SingleCut){Dirty=true;SaveTimer=.7f;}
        else if(Tool==8&&Garden.Current.Home){
            // Keep dragging independent of the size of the lawn. Refit
            // grass and roots once when the pen lifts or pauses.
            SyncBeds();Dirty=true;SaveTimer=.7f;SettleSoil=.18f;
        }
        else Changed(Tool==3||Tool==4);if(Tool==4)Tell(TEXT("Gathered into your basket. Tab opens orders."));}
    else if(!Garden.Error.empty()&&Tap(EKeys::LeftMouseButton))Tell(UTF8_TO_TCHAR(Garden.Error.c_str()));
    Cooldown=Tool==8&&Garden.Current.Home?.075f:Tool==1?.55f/(1+Garden.Current.Upgrades[2]):Tool==4?.12f:.3f;
}
void AStarterCharacter::MenuAction(FName Name) {
    const FString A=Name.ToString();bool Did=false;
    if(A==TEXT("garden")&&!Travelling){
        if(!Save()){OpenMenu();Tell(TEXT("Could not save this garden. Check the backup in Settings."));return;}
        Travelling=true;
        UGameplayStatics::OpenLevel(this,GetWorld()->GetOutermost()->GetFName(),true,
            Garden.Current.Home?TEXT("Collection"):TEXT("Home"));
        return;
    }
    if(A==TEXT("hints")&&Garden.Current.Home){
        Garden.Current.Walk.Hints=!Garden.Current.Walk.Hints;Dirty=true;SaveTimer=.5f;
        Tell(Garden.Current.Walk.Hints?TEXT("Garden hints on"):TEXT("Garden hints off    ·    J to bring them back"));return;
    }
    if(A==TEXT("share"))Did=Garden.ShareBloom();
    if(A==TEXT("close")){OpenMenu();return;}
    if(A.StartsWith(TEXT("tab"))){MenuPage=FMath::Clamp(FCString::Atoi(*A.Mid(3)),0,5);SeedPage=0;return;}
    if(A==TEXT("next")){const int Pages=MenuPage==5?FMath::Max(1,(int(Garden.Current.Stored.size())+9)/10):(VarietyCount+9)/10;SeedPage=(SeedPage+1)%Pages;return;}
    if(A.StartsWith(TEXT("seed"))){const int K=FCString::Atoi(*A.Mid(4));if(K>=0&&K<VarietyCount){OpenMenu();SetTool(1);Seed=K;Tell(PlantName(K));}return;}
    if(A.StartsWith(TEXT("buy"))){const int K=FCString::Atoi(*A.Mid(3));if(K>=0&&K<ObjectCount){OpenMenu();SetTool(0);BuildKind=K;BuildYaw=0;Tell(TEXT("Preview on open lawn. Click to buy and place; Q/E rotates; right mouse cancels."));}return;}
    if(A.StartsWith(TEXT("stored"))){const int I=FCString::Atoi(*A.Mid(6));if(I>=0&&I<int(Garden.Current.Stored.size())){OpenMenu();SetTool(1);StoredIndex=I;Tell(TEXT("Choose soil or an empty pot for your stored plant"));}return;}
    if(A.StartsWith(TEXT("upgrade"))){Did=Garden.Upgrade(FCString::Atoi(*A.Mid(7)));PruneWidth=Garden.PruneMax();}
    if(A==TEXT("deliver"))Did=Garden.Deliver();
    if(A.StartsWith(TEXT("sell")))Did=Garden.Sell(FCString::Atoi(*A.Mid(4)));
    if(A==TEXT("view")||A==TEXT("hands")){
        auto& S=Garden.Current;
        if(A==TEXT("view")){
            S.ThirdPerson=!S.ThirdPerson;
            Tell(S.ThirdPerson?TEXT("Garden walk    ·    V first person"):TEXT("First person    ·    V garden walk"));
        }else{
            S.Bare=!S.Bare;
            Tell(S.Bare?TEXT("Bare hands    ·    N gloves"):TEXT("Gardening gloves    ·    N bare hands"));
        }
        Dirty=true;SaveTimer=.5f;return;
    }
    if(A==TEXT("wind")){Garden.Current.Wind=!Garden.Current.Wind;Did=true;}
    if(A.StartsWith(TEXT("fav"))){const int K=FCString::Atoi(*A.Mid(3));if(K>=0&&K<VarietyCount){Garden.Current.ToggleFavourite(K);Did=true;}}
    if(A==TEXT("motion")){Garden.Current.ReducedMotion=!Garden.Current.ReducedMotion;Did=true;}
    if(A==TEXT("slower")||A==TEXT("faster")){Garden.Current.Sensitivity=FMath::Clamp(Garden.Current.Sensitivity+(A==TEXT("faster")?.02f:-.02f),.03f,.4f);Did=true;}
    if(A==TEXT("rain")){Garden.Before();Garden.Current.Rain=!Garden.Current.Rain;Did=true;}
    if(A==TEXT("dusk")){Garden.Before();Garden.Current.Dusk=!Garden.Current.Dusk;Did=true;}
    if(A==TEXT("save")){Tell(Save()?TEXT("Starter garden saved"):TEXT("Save protected or unavailable; inspect Settings"));return;}
    if(A==TEXT("backup")){Tell(RestoreBackup()?TEXT("Backup restored; the replaced file was retained"):TEXT("No valid backup to restore"));return;}
    if(Did){Changed();Tell(TEXT("Done. Your garden has been updated."));}else if(!Garden.Error.empty())Tell(UTF8_TO_TCHAR(Garden.Error.c_str()));
}
void AStarterCharacter::RestorePose() {
    const auto& S=Garden.Current;
    bool Clear=Garden.ClearSite(S.PlayerX,S.PlayerY,28);
    for(const auto& O:S.Props)if(O.Kind!=3&&Covers(O,S.PlayerX,S.PlayerY,30))Clear=false;
    const FVector At=Clear?FVector(S.PlayerX,S.PlayerY,Garden.Height(S.PlayerX,S.PlayerY)+90):FVector(-750,-150,92);
    Seated=false;GetCharacterMovement()->StopMovementImmediately();GetCharacterMovement()->SetMovementMode(MOVE_Walking);SetActorLocation(At);
    Eye->SetRelativeLocation(FVector(0,0,74));
    if(auto* PC=Cast<APlayerController>(GetController()))PC->SetControlRotation(FRotator(S.ViewPitch,S.ViewYaw,0));
}
bool AStarterCharacter::Save() {
    if(!Ready||ProtectSave)return false;
    auto& Files=IFileManager::Get();Files.MakeDirectory(*FPaths::GetPath(SaveFile),true);
    FString Previous;State Old;
    const bool Exists=Files.FileExists(*SaveFile);
    if(Exists && (!FFileHelper::LoadFileToString(Previous,*SaveFile)||!Zend::Starter::Decode(TCHAR_TO_UTF8(*Previous),Old)||Old.Home!=Garden.Current.Home)){ProtectSave=true;Tell(TEXT("The save changed or is damaged; it will not be overwritten."));return false;}
    const FVector At=Seated?StandPosition:GetActorLocation();
    Garden.Current.PlayerX=At.X;Garden.Current.PlayerY=At.Y;
    if(auto* PC=Cast<APlayerController>(GetController())){const FRotator R=PC->GetControlRotation();Garden.Current.ViewYaw=FRotator::NormalizeAxis(R.Yaw);Garden.Current.ViewPitch=FMath::Clamp(FRotator::NormalizeAxis(R.Pitch),-85.f,85.f);}
    const FString Bytes=UTF8_TO_TCHAR(Zend::Starter::Encode(Garden.Current).c_str());
    if(!FFileHelper::SaveStringToFile(Bytes,*(SaveFile+TEXT(".tmp")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))return false;
    if(Exists&&!FFileHelper::SaveStringToFile(Previous,*(SaveFile+TEXT(".bak")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))return false;
    if(!Files.Move(*SaveFile,*(SaveFile+TEXT(".tmp")),true))return false;
    Dirty=false;return true;
}
bool AStarterCharacter::RestoreBackup() {
    FString Bytes,Original;State Restored;
    if(!FFileHelper::LoadFileToString(Bytes,*(SaveFile+TEXT(".bak")))||!Zend::Starter::Decode(TCHAR_TO_UTF8(*Bytes),Restored)||Restored.Home!=Garden.Current.Home)return false;
    if(IFileManager::Get().FileExists(*SaveFile)){
        if(!FFileHelper::LoadFileToString(Original,*SaveFile)||!FFileHelper::SaveStringToFile(Original,*(SaveFile+TEXT(".replaced")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))return false;
    }
    if(!FFileHelper::SaveStringToFile(Bytes,*(SaveFile+TEXT(".tmp")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)||!IFileManager::Get().Move(*SaveFile,*(SaveFile+TEXT(".tmp")),true))return false;
    Garden.Current=std::move(Restored);
    if(!Garden.Current.Home&&!Bytes.StartsWith(TEXT("ZENDSTARTER 6 ")))Garden.InstallExhibition();
    Garden.History.clear();ProtectSave=false;Cancel();Sync();RestorePose();Dirty=false;return true;
}
void AStarterCharacter::Tick(float Delta) {
    Super::Tick(Delta);if(!Ready)return;Elapsed+=Delta;Cooldown-=Delta;MessageTime-=Delta;
    Environment->StillSky=Garden.Current.ReducedMotion;
    Environment->WindEnabled=Garden.Current.Wind&&!Garden.Current.ReducedMotion;
    Environment->SetEnvironment(Garden.Current.Day,Garden.Current.Rain,Garden.Current.Dusk,Garden.Current.Cut,GetActorLocation(),Seated);
    if(!Test||!FParse::Param(FCommandLine::Get(),TEXT("ZendGardenTour")))Swim(Delta);
    if(Test){TestTick(Delta);return;}
    if(auto* PC=Cast<APlayerController>(GetController()))
        AlongBranch=PC->IsInputKeyDown(EKeys::LeftAlt)||PC->IsInputKeyDown(EKeys::RightAlt);
    Aim();ReadInput(Delta);Carry(Delta);if(Growth.Advance(Delta))RenderPlants();ShowCursor();
    if(SettleSoil>0&&(!Stroke||(SettleSoil-=Delta)<=0)){SettleSoil=0;Sync();}
    if(Dirty && (SaveTimer-=Delta)<=0){if(!Save())Tell(TEXT("Could not save; your existing file is protected."));SaveTimer=5;}
}
void AStarterCharacter::EndPlay(const EEndPlayReason::Type Reason) { if(!Test&&!Travelling)Save();Super::EndPlay(Reason); }
