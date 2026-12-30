#include "StarterCharacter.h"
#include "StarterInterface.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Canvas.h"
#include "GameFramework/PlayerController.h"
void AStarterHUD::NotifyHitBoxClick(FName Name){if(auto* P=Cast<AStarterCharacter>(GetOwningPawn());P&&P->Menu)P->MenuAction(Name);}
void AStarterHUD::DrawHUD(){
    Super::DrawHUD();auto* P=Cast<AStarterCharacter>(GetOwningPawn());if(!P||!GEngine->GameViewport)return;
    if(!Interface.IsValid()){SAssignNew(Interface,SStarterInterface).Player(P);GEngine->GameViewport->AddViewportWidgetContent(Interface.ToSharedRef());}
    if(P->Menu||P->Quiet||!Canvas)return;
    const float X=Canvas->SizeX*.5f,Y=Canvas->SizeY*.5f;
    const FLinearColor Gold(1,.72,.12),Ink(.025,.06,.045),Cream(.99,.94,.77);
    DrawRect(Ink,X-5,Y-2,10,4);DrawRect(Ink,X-2,Y-5,4,10);
    DrawRect(Cream,X-4,Y-1,8,2);DrawRect(Cream,X-1,Y-4,2,8);
    auto* PC=GetOwningPlayerController();
    if(!PC)return;
    if(P->Tool==8&&P->Garden.Current.Home&&P->Reach&&P->BuildKind<0&&!P->Seated){
        const bool Open=P->Garden.Paintable(P->Target.X,P->Target.Y,P->Finish);
        const FLinearColor Brush=Open?Gold:FLinearColor(1,.35,.2);
        FVector2D Previous;
        bool Visible=false;
        for(int I=0;I<=64;++I){
            const double T=I*UE_DOUBLE_PI/32;
            const FVector Point(P->Target.X+P->BrushRadius*FMath::Cos(T),P->Target.Y+P->BrushRadius*FMath::Sin(T),2);
            FVector2D Screen;
            const bool Shown=PC->ProjectWorldLocationToScreen(Point,Screen,true);
            if(Visible&&Shown){
                DrawLine(Previous.X,Previous.Y,Screen.X,Screen.Y,Ink,3.5f);
                DrawLine(Previous.X,Previous.Y,Screen.X,Screen.Y,Brush,1.5f);
            }
            if(Shown)Previous=Screen;
            Visible=Shown;
        }
    }
    auto Ring=[&](FVector2D Centre,double R,FLinearColor Colour){
        for(int I=0;I<24;++I){
            auto At=[&](int J){const double T=J*UE_DOUBLE_PI/12;return Centre+R*FVector2D(FMath::Cos(T),FMath::Sin(T));};
            const auto A=At(I),B=At(I+1);
            DrawLine(A.X,A.Y,B.X,B.Y,Ink,5);DrawLine(A.X,A.Y,B.X,B.Y,Colour,2);
        }
    };
    FVector2D Base,Tip;
    if(P->Precision)for(const auto& Point:P->NearbyTips)
        if(PC->ProjectWorldLocationToScreen(Point,Tip,true))Ring(Tip,7,Cream);
    if(P->Precision&&(P->AimUID||P->MapleFork>=0)&&PC->ProjectWorldLocationToScreen(P->CutBase,Base,true)){
        if(PC->ProjectWorldLocationToScreen(P->CutTip,Tip,true)){
            const double Span=(Tip-Base).Size();
            const auto Direction=(Tip-Base).GetSafeNormal();
            for(double L=18;L<Span&&L<3000;L+=13){
                const auto Dot=Base+L*Direction;
                DrawRect(Ink,Dot.X-2.5,Dot.Y-2.5,5,5);DrawRect(Gold,Dot.X-1.5,Dot.Y-1.5,3,3);
            }
        }
        Ring(Base,12,Gold);
        for(int Sign:{-1,1}){
            DrawLine(Base.X-5,Base.Y-5*Sign,Base.X+5,Base.Y+5*Sign,Ink,5);
            DrawLine(Base.X-5,Base.Y-5*Sign,Base.X+5,Base.Y+5*Sign,Gold,2);
        }
    }
    const auto& W=P->Garden.Current.Walk;
    if(W.Hints&&!W.Picked&&W.Flower&&(P->Tool==2||P->Tool==4)&&P->BuildKind<0){
        const int I=P->Garden.PlantIndex(W.Flower);
        if(I>=0){
            const auto& F=P->Garden.Current.Plants[I];
            if(PC->ProjectWorldLocationToScreen(FVector(F.X,F.Y,P->PlantZ(F)+8),Base,true))Ring(Base,9,Cream);
        }
    }
}
void AStarterHUD::EndPlay(const EEndPlayReason::Type Reason){if(Interface.IsValid()&&GEngine->GameViewport)GEngine->GameViewport->RemoveViewportWidgetContent(Interface.ToSharedRef());Interface.Reset();Super::EndPlay(Reason);}
