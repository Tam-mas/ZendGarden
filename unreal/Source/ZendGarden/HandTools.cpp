#include "StarterCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"

// All parts share a local pivot. Forward is the length of the tool, with
// the secateurs mounted at their bolt and the can at the centre of its body.
void AStarterCharacter::Equip(int Next)
{
    for(auto* Part:Implements)Part->DestroyComponent();
    Implements.Reset();
    if(Spray){Spray->DestroyComponent();Spray=nullptr;}
    HeldTool=Next;
    UseTime=0;
    if(!Next)return;
    auto Mount=[this](UStaticMeshComponent* Part,const FString& Name){
        AddInstanceComponent(Part);
        Part->SetupAttachment(Eye);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastShadow(false);
        Part->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::FirstPerson);
        const FString Path=TEXT("/Game/InSeason/SM_")+Name+TEXT(".SM_")+Name;
        if(auto* Mesh=LoadObject<UStaticMesh>(nullptr,*Path))Part->SetStaticMesh(Mesh);
        else UE_LOG(LogTemp,Error,TEXT("Missing handheld mesh %s"),*Name);
        Part->RegisterComponent();
    };
    const TCHAR* Tools[]={TEXT(""),TEXT("Trowel"),TEXT("Can"),TEXT("Jaw"),
        TEXT("Trug"),TEXT("Fork"),TEXT("Trowel"),TEXT("Rake"),TEXT("Hoe")};
    for(int I=0;I<(Next==4?1:2);++I){
        auto* Part=NewObject<UStaticMeshComponent>(this);
        FString Name=Tools[Next];
        if(Next==3&&I)Name=TEXT("Blade");
        Name+=Next==4||(Next!=3&&I)?TEXT("Oak"):TEXT("Metal");
        Mount(Part,TEXT("CraftHand")+Name);
        Implements.Add(Part);
    }
    if(Next==2){
        Spray=NewObject<UInstancedStaticMeshComponent>(this);
        Mount(Spray,TEXT("Drop"));
        for(int I=0;I<64;++I)Spray->AddInstance(FTransform::Identity);
        Spray->SetVisibility(false);
    }
}

void AStarterCharacter::Pour(float Strength)
{
    if(!Spray)return;
    Spray->SetVisibility(Strength>.08f);
    if(!Spray->IsVisible())return;
    const FVector Rose=Implements[0]->GetRelativeTransform().TransformPosition(FVector(29.9,0,13));
    const FVector End=Eye->GetComponentTransform().InverseTransformPositionNoScale(PourSpot);
    const FVector Lift=Eye->GetComponentQuat().UnrotateVector(FVector::UpVector);
    const FVector Bounds=Spray->GetStaticMesh()->GetBounds().BoxExtent;
    for(int I=0;I<64;++I){
        double T=FMath::Frac(Elapsed*1.88+I*.6180339);
        const double A=I*2.39996;
        const FVector Spread=FVector(0,FMath::Sin(A),FMath::Cos(A))*(.85+10*T);
        const FVector At=FMath::Lerp(Rose,End,T)+Lift*(28*T*(1.-T))+Spread;
        const FVector Velocity=End-Rose+Lift*(28-56*T);
        const FVector Scale=FVector(.17,.17,1.12)*Strength/Bounds.ComponentMax(FVector(.02));
        Spray->UpdateInstanceTransform(I,FTransform(FQuat::FindBetweenNormals(FVector::UpVector,
            Velocity.GetSafeNormal()),At,Scale),false,I==63,true);
    }
}

void AStarterCharacter::Carry(float Delta)
{
    const int Want=(Menu||Quiet||Seated||BuildKind>=0||MovingProp||MovingPlant)?0:Tool;
    const bool Still=Garden.Current.ReducedMotion;
    const float Step=Still?1.f:Delta*6.7f;
    if(Want!=HeldTool){
        Raise=FMath::Max(0.f,Raise-Step);
        if(Raise<=0)Equip(Want);
    }
    if(!HeldTool)return;
    if(Want==HeldTool)Raise=FMath::Min(1.f,Raise+Step);
    UseTime=FMath::Max(0.f,UseTime-Delta);
    Pace=FMath::FInterpTo(Pace,float(GetVelocity().Size2D()/320.),Delta,9.f);
    Stride+=Delta*FMath::Min(13.f,Pace*9.5f);
    const float Sway=Still?0.f:FMath::Min(Pace,1.32f);
    const float Bob=Sway*.82f*FMath::Sin(Stride*2)+(Still?0.f:.18f*FMath::Sin(Elapsed*2.4f));
    const float Lower=1-Raise*Raise*(3-2*Raise);
    const float Use=Still?0.f:FMath::Sin(PI*UseTime);
    FVector At(36,19,-11);
    FRotator R(12,-19,-17);
    float Scale=.84f;
    if(HeldTool==2){
        At=FVector(49,26,-19+Use*13);
        R=FRotator(-3-Use*24,-34,-5+Use*4);
        Scale=.86f;
    }else if(HeldTool==3){
        At=FVector(32+Use*5,14-Use*8,-7+Use*4);
        R=FRotator(15,-21,-28);
        Scale=1.08f;
    }else if(HeldTool==4){
        At=FVector(51,25,-15+Use*5);
        R=FRotator(-11,-16,9);
        Scale=.86f;
    }else{
        R.Pitch-=Use*23;
        At.X+=Use*6;
        At.Z-=Use*4;
        if(HeldTool>=7){R.Pitch=7-Use*16;Scale=.82f;}
    }
    At+=FVector(-5*Lower,Sway*FMath::Cos(Stride)*.91+Lower*6,Bob-39*Lower);
    R.Pitch-=26*Lower;
    R.Roll+=Sway*FMath::Cos(Stride)*2.2+13*Lower;
    for(int I=0;I<Implements.Num();++I){
        const float Jaw=HeldTool==3?(I?1.f:-1.f)*(8.5f-11.f*Use):0;
        const FQuat Q=R.Quaternion()*FQuat(FVector::UpVector,FMath::DegreesToRadians(Jaw));
        Implements[I]->SetRelativeTransform(FTransform(Q,At,FVector(Scale)));
    }
    Pour(Still?0.f:FMath::Min(1.f,Use*1.8f));
}
