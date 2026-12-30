#include "StarterCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

// All parts share a local pivot. Forward is the length of the tool, with
// the secateurs mounted at their bolt and the can at the centre of its body.
void AStarterCharacter::Equip(int Next)
{
    for(auto* Part:Implements)Part->SetVisibility(false);
    for(auto* Part:Gloves)Part->SetVisibility(false);
    for(auto* Part:Sleeves)Part->SetVisibility(false);
    Implements.Reset();Gloves.Reset();Sleeves.Reset();
    if(Spray)Spray->SetVisibility(false);
    HeldTool=Next;BareGrip=Garden.Current.Bare;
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
    auto Wear=[&](const FString& Name,int Side=0){
        const FString Key=Name+FString::FromInt(Side);
        UStaticMeshComponent*& Part=Equipment.FindOrAdd(Key);
        if(!Part){
            Part=NewObject<UStaticMeshComponent>(this);
            Mount(Part,Name);
            if(Name.StartsWith(TEXT("CraftWear"))){
                if(auto* Material=Part->CreateDynamicMaterialInstance(0))
                    if(Name.Contains(TEXT("Bare")))Material->SetVectorParameterValue(TEXT("Bare"),FLinearColor::White);
            }
        }
        Part->SetVisibility(true);
        return Part;
    };
    for(int Side=0;Side<(Next>=7?2:1);++Side){
        const FString Style=BareGrip?TEXT("CraftWearBare"):TEXT("CraftWear");
        Gloves.Add(Wear(Style+(Next==3?TEXT("ShearsCanvas"):TEXT("GripCanvas")),Side));
        Sleeves.Add(Wear(Style+TEXT("SleeveCanvas"),Side));
    }
    const TCHAR* Tools[]={TEXT(""),TEXT("Trowel"),TEXT("Can"),TEXT("Jaw"),
        TEXT("Trug"),TEXT("Fork"),TEXT("Trowel"),TEXT("Rake"),TEXT("Hoe")};
    for(int I=0;I<(Next==4?1:2);++I){
        FString Name=Tools[Next];
        if(Next==3&&I)Name=TEXT("Blade");
        Name+=Next==4||(Next!=3&&I)?TEXT("Oak"):TEXT("Metal");
        Implements.Add(Wear(TEXT("CraftHand")+Name));
    }
    if(Next==2&&!Spray){
        Spray=NewObject<UInstancedStaticMeshComponent>(this);
        Mount(Spray,TEXT("Drop"));
        for(int I=0;I<64;++I)Spray->AddInstance(FTransform::Identity);
        Spray->SetVisibility(false);
    }
}

// Constrain the palm to the tool. The cuff pivots about the wrist and
// the forearm reaches back to a camera-space elbow, independently of pitch.
void AStarterCharacter::PoseArms(const FTransform& Pose,float Use,float Lower,float Sway)
{
    for(int Side=0;Side<Gloves.Num();++Side){
        const double Sign=Side?-1.:1.;
        FVector Grip(Side?22.:-6.5,0,0);
        if(HeldTool==2)Grip=FVector(0,0,16.65);
        if(HeldTool==3)Grip=FVector(-9.35,0,0);
        if(HeldTool==4)Grip=FVector(0,0,18.12);
        const float Twist=HeldTool==4?-90:0;
        const float Size=HeldTool==3?.96f:HeldTool==4?.87f:.925f;
        FQuat Q=Pose.GetRotation()*FRotator(0,Twist,Side?-53:0).Quaternion();
        const FTransform Hand(Q,Pose.TransformPosition(Grip),FVector(Size,Sign*Size,Size));
        Gloves[Side]->SetRelativeTransform(Hand);
        if(auto* Glove=Cast<UMaterialInstanceDynamic>(Gloves[Side]->GetMaterial(0))){
            const FQuat World=Eye->GetComponentQuat()*Q;
            const float Pressure=HeldTool==3?1.67f*Use:.38f*Use;
            const FVector Close=World.RotateVector(FVector(0,Sign*(Pressure-.48f*Lower),0));
            const FVector Flex=World.RotateVector(FVector(0,Sign*(.28f*Use-.41f*Lower),.29f*Use-.48f*Lower));
            Glove->SetVectorParameterValue(TEXT("Squeeze"),FLinearColor(Close));
            Glove->SetVectorParameterValue(TEXT("Curl"),FLinearColor(Flex));
        }
        const FVector Wrist=Hand.TransformPosition(FVector(-5.9,3.61,1.96));
        const FVector Elbow(Side?16:6,Sign*(24+Use*3+Sway*1.4),-23-21*Lower+Use*2);
        const FVector Arm=Elbow-Wrist;
        const FTransform Sleeve(Arm.Rotation(),Wrist,FVector(Arm.Size()/28.,1,1));
        Sleeves[Side]->SetRelativeTransform(Sleeve);
    }
}

void AStarterCharacter::Pour(float Strength)
{
    if(!Spray||HeldTool!=2||!Spray->GetStaticMesh())return;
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
    if(BareGrip!=Garden.Current.Bare)Equip(HeldTool);
    if(Want!=HeldTool){
        Raise=FMath::Max(0.f,Raise-Step);
        if(Raise<=0)Equip(Want);
    }
    if(!HeldTool){PoseBody(Delta);return;}
    if(Want==HeldTool)Raise=FMath::Min(1.f,Raise+Step);
    UseTime=FMath::Max(0.f,UseTime-Delta);
    Pace=FMath::FInterpTo(Pace,float(GetVelocity().Size2D()/320.),Delta,9.f);
    Stride+=Delta*FMath::Min(13.f,Pace*9.5f);
    const float Sway=Still?0.f:FMath::Min(Pace,1.32f);
    const float Bob=Sway*.82f*FMath::Sin(Stride*2)+(Still?0.f:.18f*FMath::Sin(Elapsed*2.4f));
    const float Lower=1-Raise*Raise*(3-2*Raise);
    const float Use=Still?0.f:FMath::Sin(PI*UseTime);
    FVector At(44,13,-7.8);
    FRotator R(6,-19,-12);
    float Scale=.84f;
    if(HeldTool==2){
        At=FVector(58,20,-18+Use*9);
        R=FRotator(-3-Use*26,-33,-3+Use*7);
        Scale=.86f;
    }else if(HeldTool==3){
        At=FVector(45+Use*5,13-Use*7,-6.8+Use*3.8);
        R=FRotator(9+Use*4,-22,-39+Use*6);
        Scale=.99f;
    }else if(HeldTool==4){
        At=FVector(60,19,-15+Use*3);
        R=FRotator(-7,-16,5);
        Scale=.86f;
    }else{
        R.Pitch-=Use*23;
        At.X+=Use*6;
        At.Z-=Use*4;
        if(HeldTool>=7){
            const bool Hoe=HeldTool==8;
            At=FVector(43+Use*(Hoe?6:-6),8+Use*2,-8+Use*(Hoe?2:1));
            R=FRotator(3-Use*(Hoe?21:11),-19+Use*5,-4);
            Scale=.88f;
        }
    }
    At+=FVector(-5*Lower,Sway*FMath::Cos(Stride)*.91+Lower*6,Bob-39*Lower);
    R.Pitch-=26*Lower;
    R.Roll+=Sway*FMath::Cos(Stride)*2.2+13*Lower;
    for(int I=0;I<Implements.Num();++I){
        const float Jaw=HeldTool==3?(I?1.f:-1.f)*(8.5f-11.f*Use):0;
        const FQuat Q=R.Quaternion()*FQuat(FVector::UpVector,FMath::DegreesToRadians(Jaw));
        Implements[I]->SetRelativeTransform(FTransform(Q,At,FVector(Scale)));
    }
    PoseArms(FTransform(R,At,FVector(Scale)),Use,Lower,Sway*FMath::Cos(Stride));
    PoseBody(Delta);
    Pour(Still?0.f:FMath::Min(1.f,Use*1.8f));
}
