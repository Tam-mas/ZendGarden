#include "StarterCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

FVector AStarterCharacter::ViewOrigin(FVector At,FRotator Rotation) const
{
    if(!Garden.Current.ThirdPerson)return At;
    // Trace the same boom for the camera and the interaction ray. Shorten
    // smoothly down the viewing axis when backing up against furniture.
    // Use the pelvis as the lower limit. The first-person kneel drops
    // the eye farther than the seated or crouching body's centre.
    const double MinZ=GetActorLocation().Z+(Seated?33.:-28.);
    const FVector Pivot(At.X,At.Y,FMath::Max(MinZ,At.Z-70.));
    const FVector End=Pivot+Rotation.RotateVector(FVector(-344,71,0));
    FHitResult Wall;
    FCollisionQueryParams Query;
    Query.AddIgnoredActor(this);
    return GetWorld()->SweepSingleByChannel(Wall,Pivot,End,FQuat::Identity,ECC_Visibility,
        FCollisionShape::MakeSphere(11),Query)?Wall.Location:End;
}

void AStarterCharacter::CalcCamera(float Delta,FMinimalViewInfo& Out)
{
    Super::CalcCamera(Delta,Out);
    Out.Location=ViewOrigin(Out.Location,Out.Rotation);
}

void AStarterCharacter::PoseBody(float Delta)
{
    const bool Show=Garden.Current.ThirdPerson;
    if(BodyShown!=Show){
        BodyShown=Show;
        Eye->SetEnableFirstPersonScale(!Show);
        if(!Show)for(auto& Pair:Outfit)Pair.Value->SetVisibility(false);
    }
    if(!Show)return;
    const FRotator Gaze=GetControlRotation().GetNormalized();
    const FQuat Heading=FRotator(0,Gaze.Yaw,0).Quaternion();
    const FVector Velocity=Heading.UnrotateVector(GetVelocity());
    const bool Air=GetCharacterMovement()->IsFalling();
    const float Speed=FMath::Min(float(Velocity.Size2D()/320.),1.35f);
    const bool Still=Garden.Current.ReducedMotion;
    Gait+=Delta*Speed*8.4f;
    const float Swing=Still||Seated?0:Speed*FMath::Sin(Gait);
    const float Step=Air?0:Swing;
    const float Bend=Seated?0.f:FMath::Clamp(float((74-Eye->GetRelativeLocation().Z)/95.),0.f,1.f);
    const float Drop=Seated?42.f:37.f*Bend+2.f*FMath::Abs(Step);
    const float Use=Still?0:FMath::Sin(PI*UseTime);
    const FVector Hip(Seated?-4:-9*Bend,0,-Drop);
    const FTransform Base(Heading,GetActorLocation());
    const FTransform Chest(FRotator(-5*Speed-18*Bend-6*Use,4*Swing,1.8*Swing),Hip);
    // Reuse each articulated part, including the off-hand options.
    auto Part=[&](const FString& Name,int Side,const FTransform& Local){
        auto*& C=Outfit.FindOrAdd(Name+FString::FromInt(Side));
        if(!C){
            C=NewObject<UStaticMeshComponent>(this);
            AddInstanceComponent(C);
            C->SetupAttachment(GetRootComponent());
            C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            C->SetCanEverAffectNavigation(false);
            const FString Key=TEXT("Craft")+Name+TEXT("Canvas");
            const FString Path=TEXT("/Game/InSeason/SM_")+Key+TEXT(".SM_")+Key;
            if(auto* Mesh=LoadObject<UStaticMesh>(nullptr,*Path))C->SetStaticMesh(Mesh);
            else UE_LOG(LogTemp,Error,TEXT("Missing garment %s"),*Key);
            C->RegisterComponent();
            if(Name.Contains(TEXT("Bare"))){
                if(auto* Material=C->CreateDynamicMaterialInstance(0))
                    Material->SetVectorParameterValue(TEXT("Bare"),FLinearColor::White);
            }
        }
        C->SetVisibility(true);
        C->SetWorldTransform(Local*Base);
    };
    Part(TEXT("Apron"),0,Chest);
    Part(TEXT("Portrait"),0,FTransform(FRotator(.39*Gaze.Pitch,0,0),Chest.TransformPosition(FVector(0,0,51))));
    // The implements retain the same jaw, wrist and pouring animations,
    // anchored at chest height in third person instead of the camera.
    const FTransform Hold(FRotator(FMath::Clamp(.55*Gaze.Pitch,-37.,24.),0,0),
        Chest.TransformPosition(FVector(-5,6,39)));
    for(auto* Item:Implements)Item->SetWorldTransform(Item->GetRelativeTransform()*Hold*Base);
    for(auto* Hand:Gloves)Hand->SetWorldTransform(Hand->GetRelativeTransform()*Hold*Base);
    for(int I=0;I<2;++I){
        const double S=I?-1.:1.;
        const FVector Joint=Hip+FVector(0,9*S,0);
        const double Rise=Still?0:FMath::Max(0.,S*FMath::Cos(Gait))*Speed*10;
        const FVector Ankle=Seated?FVector(40,10*S,-80):
            FVector(0,10*S,-78+Rise+(Air?12+6*S:0))+Velocity.GetSafeNormal2D()*S*(Step*24);
        // Two-bone solve in the sagittal plane. Flexion accommodates
        // foot lift, the lower seated pelvis, jumping and kneeling.
        auto Hinge=[](FVector A,FVector B,FVector Pole,double Length){
            const FVector Axis=(B-A).GetSafeNormal();
            const double H=FMath::Sqrt(FMath::Max(0.,Length*Length-.25*FVector::DistSquared(A,B)));
            return .5*(A+B)+FVector::VectorPlaneProject(Pole,Axis).GetSafeNormal()*H;
        };
        auto Limb=[](FVector A,FVector B){
            return FTransform(FQuat::FindBetweenNormals(FVector::DownVector,(B-A).GetSafeNormal()),
                A,FVector(1,1,FVector::Dist(A,B)/38.));
        };
        const FVector Knee=Hinge(Joint,Ankle,FVector(1,0,.4),39.4);
        Part(TEXT("Thigh"),I,Limb(Joint,Knee));
        Part(TEXT("Calf"),I,Limb(Knee,Ankle));
        Part(TEXT("Boot"),I,FTransform(FRotator(-Rise*.84,S*5,0),Ankle));
        const FVector Shoulder=Chest.TransformPosition(FVector(0,S*19,45));
        const bool Working=Gloves.IsValidIndex(I);
        const bool Bare=Garden.Current.Bare;
        const FString IdleGrip=Bare?TEXT("WearBareGrip"):TEXT("WearGrip");
        const FString IdleSleeve=Bare?TEXT("WearBareSleeve"):TEXT("WearSleeve");
        for(const FString& Key:{FString(TEXT("WearGrip")),FString(TEXT("WearBareGrip")),
                                FString(TEXT("WearSleeve")),FString(TEXT("WearBareSleeve"))}){
            if((Working||(Key!=IdleGrip&&Key!=IdleSleeve)))
                if(auto* C=Outfit.FindRef(Key+FString::FromInt(I)))C->SetVisibility(false);
        }
        const FVector Wrist=Working?Base.InverseTransformPosition(
            Gloves[I]->GetComponentTransform().TransformPosition(FVector(-5.9,3.61,1.96))):
            Hip+FVector(Seated?32:9-18*S*Swing,24*S,Seated?5:-10+4*FMath::Abs(Swing));
        const FVector Elbow=Hinge(Shoulder,Wrist,FVector(-.5,.4*S,-1),29);
        Part(TEXT("Arm"),I,Limb(Shoulder,Elbow));
        const FVector Fore=Elbow-Wrist;
        const FTransform Sleeve(Fore.Rotation(),Wrist,FVector(Fore.Size()/28.,1,1));
        if(Working)Sleeves[I]->SetWorldTransform(Sleeve*Base);
        else{
            Part(IdleSleeve,I,Sleeve);
            Part(IdleGrip,I,FTransform(FRotator(-56,0,S*45),Wrist+FVector(3,0,-5),FVector(.92,.92*S,.92)));
        }
    }
}

void AStarterCharacter::Swim(float Delta)
{
    if(Ponds.IsEmpty()&&Carp.IsEmpty())return;
    if(!Garden.Current.ReducedMotion)SwimTime+=Delta;
    SwimDelay-=Delta;
    if(SwimDelay>0)return;
    // Ignore distant ponds. Each of the three varieties is one instanced
    // draw, even when the player has placed several ponds side by side.
    TArray<FTransform,TInlineAllocator<4>> Nearby;
    for(const auto& Pond:Ponds)
        if(FVector::DistSquared2D(GetActorLocation(),Pond.GetLocation())<FMath::Square(1450.))Nearby.Add(Pond);
    SwimDelay=Nearby.IsEmpty()||Garden.Current.ReducedMotion?.24f:0;
    if(Carp.IsEmpty()&&!Nearby.IsEmpty())for(int I=0;I<3;++I){
        auto* B=GetBatch(FString::Printf(TEXT("CraftKoi%dCanvas"),I));
        if(!B)return;
        B->CreateDynamicMaterialInstance(0);
        B->SetCastShadow(false);
        Carp.Add(B);
    }
    for(int I=0;I<Carp.Num();++I){
        auto* B=Carp[I];
        if(B->GetInstanceCount()!=Nearby.Num()){
            B->ClearInstances();
            for(const auto& Pose:Nearby)B->AddInstance(Pose);
        }
        if(Nearby.IsEmpty())continue;
        const double T=SwimTime;
        auto Course=[I](double Time){
            const double A=Time*(I==1?-.384:.312)+I*2.14+.21*FMath::Sin(Time*.79+I);
            const double R=I==1?31.:I==0?59.:49.;
            return FVector(R*FMath::Cos(A)+4*FMath::Sin(A*3),R*1.24*FMath::Sin(A),8.26+.64*FMath::Sin(A*2.));
        };
        const auto Heading=(Course(T+.04)-Course(T-.04)).Rotation();
        const FTransform Pose(Heading,Course(T),FVector(I==0?1.06:I==1?.74:.88));
        for(int J=0;J<Nearby.Num();++J)
            B->UpdateInstanceTransform(J,Pose*Nearby[J],false,J+1==Nearby.Num(),true);
        if(auto* M=Cast<UMaterialInstanceDynamic>(B->GetMaterial(0))){
            const FVector Across=(Pose*Nearby[0]).GetRotation().GetRightVector()*4.2;
            M->SetVectorParameterValue(TEXT("Squeeze"),FLinearColor(Across*FMath::Sin(T*6.31+I)));
            M->SetVectorParameterValue(TEXT("Curl"),FLinearColor(Across*FMath::Cos(T*6.31+I)));
        }
    }
}
