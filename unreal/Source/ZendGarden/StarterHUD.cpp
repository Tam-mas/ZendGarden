#include "StarterCharacter.h"
#include "StarterInterface.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Canvas.h"
void AStarterHUD::NotifyHitBoxClick(FName Name){if(auto* P=Cast<AStarterCharacter>(GetOwningPawn());P&&P->Menu)P->MenuAction(Name);}
void AStarterHUD::DrawHUD(){
    Super::DrawHUD();auto* P=Cast<AStarterCharacter>(GetOwningPawn());if(!P||!GEngine->GameViewport)return;
    if(!Interface.IsValid()){SAssignNew(Interface,SStarterInterface).Player(P);GEngine->GameViewport->AddViewportWidgetContent(Interface.ToSharedRef());}
    if(!P->Menu&&!P->Quiet&&Canvas){DrawRect(FLinearColor(.9,.85,.65),Canvas->SizeX*.5f-3,Canvas->SizeY*.5f-1,6,2);DrawRect(FLinearColor(.9,.85,.65),Canvas->SizeX*.5f-1,Canvas->SizeY*.5f-3,2,6);}
}
void AStarterHUD::EndPlay(const EEndPlayReason::Type Reason){if(Interface.IsValid()&&GEngine->GameViewport)GEngine->GameViewport->RemoveViewportWidgetContent(Interface.ToSharedRef());Interface.Reset();Super::EndPlay(Reason);}
