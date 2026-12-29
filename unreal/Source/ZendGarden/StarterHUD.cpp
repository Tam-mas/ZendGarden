#include "StarterCharacter.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "GameFramework/PlayerController.h"
using namespace Zend::Starter;
namespace {
FString PlantTitle(int K) { return UTF8_TO_TCHAR(Zend::PlantNames[K]); }
const TCHAR* Tools[]={TEXT("WALK"),TEXT("PLANT"),TEXT("WATER"),TEXT("PRUNE"),TEXT("GATHER"),TEXT("MOVE"),TEXT("REMOVE / PACK"),TEXT("RAKE"),TEXT("HOE")};
const TCHAR* Seasons[]={TEXT("Spring"),TEXT("Summer"),TEXT("Autumn"),TEXT("Winter")};
const TCHAR* Sites[]={TEXT("any site"),TEXT("sun"),TEXT("shade"),TEXT("waterside")};
const TCHAR* PlantLayers[]={TEXT("groundcover"),TEXT("flowers"),TEXT("shrubs")};
}
void AStarterHUD::NotifyHitBoxClick(FName Name) {
    if(auto* P=Cast<AStarterCharacter>(GetOwningPawn());P&&P->Menu)P->MenuAction(Name);
}
void AStarterHUD::DrawHUD() {
    Super::DrawHUD();auto* P=Cast<AStarterCharacter>(GetOwningPawn());if(!P||!Canvas)return;
    auto& G=P->Garden;const auto& S=G.Current;
    const float Scale=FMath::Min(Canvas->SizeX/1280.f,Canvas->SizeY/720.f);
    const float Left=(Canvas->SizeX-1280*Scale)/2,Top=(Canvas->SizeY-720*Scale)/2;
    const FLinearColor Cream(.92,.91,.82,1),Soft(.65,.74,.65,1),Green(.64,.83,.56,1),Panel(.025,.045,.036,.96);
    auto Rect=[&](float X,float Y,float W,float H,FLinearColor C){DrawRect(C,Left+X*Scale,Top+Y*Scale,W*Scale,H*Scale);};
    auto Text=[&](const FString& T,float X,float Y,float Size=1.f,FLinearColor C=FLinearColor(.92,.91,.82,1)){DrawText(T,C,Left+X*Scale,Top+Y*Scale,GEngine->GetMediumFont(),Size*Scale,false);};
    auto Button=[&](const FString& ID,const FString& T,float X,float Y,float W=230,float H=38,bool Active=false){Rect(X,Y,W,H,Active?FLinearColor(.17,.28,.17,1):FLinearColor(.075,.115,.086,1));Text(T,X+12,Y+9,.86f,Active?Green:Cream);AddHitBox(FVector2D(Left+X*Scale,Top+Y*Scale),FVector2D(W*Scale,H*Scale),FName(*ID),true);};
    if(P->Menu){
        Rect(35,25,1210,670,Panel);Rect(35,25,5,670,Green);
        Text(TEXT("IN SEASON"),63,45,1.5,Green);Text(FString::Printf(TEXT("Day %d  /  %s     %d petals"),S.Day,Seasons[G.Season()],S.Coins),375,55,1,Soft);
        Button(TEXT("close"),TEXT("Return to garden   Tab"),975,43,240);
        const TCHAR* Tabs[]={TEXT("Seeds"),TEXT("Shop"),TEXT("Basket"),TEXT("Guide"),TEXT("Settings"),TEXT("Stored plants")};
        for(int I=0;I<6;++I)Button(FString::Printf(TEXT("tab%d"),I),Tabs[I],63+I*193,100,183,40,P->MenuPage==I);
        if(P->MenuPage==0){
            Text(TEXT("Choose seeds, then click soil or a pot. Seeds are free in this starter garden."),65,159,.92,Soft);
            for(int N=0;N<10;++N){const int K=P->SeedPage*10+N;if(K>=Zend::PlantCount)break;const auto& R=Profiles[K];const float X=65+(N%2)*580,Y=200+(N/2)*76;
                Button(FString::Printf(TEXT("seed%d"),K),PlantTitle(K),X,Y,550,38,K==P->Seed);
                Text(FString::Printf(TEXT("%d days  /  %s  /  %s"),R.Days,PlantLayers[R.Layer],Sites[R.Condition]),X+12,Y+42,.78,Soft);
            }
            Button(TEXT("next"),FString::Printf(TEXT("Next seeds   %d / 3"),P->SeedPage+1),940,591,275);
        } else if(P->MenuPage==1){
            Text(TEXT("Choose an object to preview. Pay when placed; packing refunds the full price."),65,159,.92,Soft);
            Text(TEXT("FURNISH YOUR GARDEN"),65,198,.9,Green);Text(TEXT("TOOL UPGRADES"),675,198,.9,Green);
            for(int I=0;I<ObjectCount;++I)Button(FString::Printf(TEXT("buy%d"),I),FString::Printf(TEXT("%s   /   %d petals"),UTF8_TO_TCHAR(Objects[I].Name),Objects[I].Price),65,235+I*51,550);
            for(int I=0;I<5;++I){const int L=S.Upgrades[I];Button(FString::Printf(TEXT("upgrade%d"),I),FString::Printf(TEXT("%s  %d/2   /   %s"),UTF8_TO_TCHAR(UpgradeNames[I]),L,L>=2?TEXT("Complete"):*FString::Printf(TEXT("%d petals"),45+45*L)),675,235+I*51,540);}
            Text(TEXT("First upgrade: day 3. Second: day 18."),687,505,.85,Soft);
            Text(TEXT("Q / E rotates. Right mouse cancels."),65,566,.92,Soft);
            Text(TEXT("A planted pot keeps its plant when moved or packed."),65,595,.92,Soft);
        } else if(P->MenuPage==2){
            Text(FString::Printf(TEXT("Hazel's request: %d %s   /   Reward: %d petals"),G.OrderCount(),*PlantTitle(G.OrderKind()),G.OrderReward()),65,160,1,Green);
            Button(TEXT("deliver"),TEXT("Deliver basket"),940,155,275);
            Text(TEXT("Gather mature plants with 5. Sell spare items below; the current request stays reserved."),65,207,.9,Soft);
            for(int N=0;N<10;++N){const int K=P->SeedPage*10+N;if(K>=Zend::PlantCount)break;const float X=65+(N%2)*580,Y=249+(N/2)*62;
                Button(FString::Printf(TEXT("sell%d"),K),FString::Printf(TEXT("%s  x%d   /   Sell +%d"),*PlantTitle(K),S.Basket[K],G.SaleValue(K)),X,Y,550,43,S.Basket[K]>0);
            }
            Button(TEXT("next"),FString::Printf(TEXT("Next basket page   %d / 3"),P->SeedPage+1),940,591,275);
        } else if(P->MenuPage==3){
            const TCHAR* Lines[]={TEXT("Move  WASD / arrows     Look  mouse     Sprint  Shift     Jump twice  Space"),TEXT("1 Walk    2 Plant    3 Water    4 Prune    5 Gather    6 Move    7 Remove    8 Rake    9 Hoe"),TEXT("Click to use a tool. Hold to plant, water, gather or work the ground."),TEXT("[ / ] choose seeds, or adjust pruning width with Prune selected. L cycles target layers."),TEXT("6 Move: select your plant or object, then click its new home. Right mouse cancels."),TEXT("Q / E rotate objects. R switches hoe direction. Z undoes the last action or held stroke."),TEXT("G starts the next morning. Water first for faster growth; prune to relieve plant stress."),TEXT("Gathering reduces maturity and allows regrowth. Wild plants can be picked once a day."),TEXT("Three pruning cuts clear plants outside beds; plants in beds recover and remain."),TEXT("Hold Ctrl to kneel. B sits near a bench or chair. F shapes an aimed maple bough."),TEXT("T toggles the torch. H hides tools and the HUD. Escape or Tab opens this book."),TEXT("Begin with two cosmos in the sunny bed. Water, advance mornings, gather and deliver.")};
            for(int I=0;I<12;++I)Text(Lines[I],65,165+I*37,.88,I==11?Green:Cream);
        } else if(P->MenuPage==4){
            Text(TEXT("Make yourself comfortable"),65,164,1.1,Green);
            Button(TEXT("motion"),S.ReducedMotion?TEXT("Growth transitions: instant"):TEXT("Growth transitions: smooth"),65,215,550);
            Text(FString::Printf(TEXT("Mouse sensitivity: %.3f"),S.Sensitivity),65,285,1);
            Button(TEXT("slower"),TEXT("Slower"),65,322,265);Button(TEXT("faster"),TEXT("Faster"),350,322,265);
            Button(TEXT("rain"),S.Rain?TEXT("Weather: rain"):TEXT("Weather: clear"),65,390,265);Button(TEXT("dusk"),S.Dusk?TEXT("Time: dusk"):TEXT("Time: daylight"),350,390,265);
            Text(TEXT("Your starter garden"),675,164,1.1,Green);Button(TEXT("save"),TEXT("Save now"),675,215,540);Button(TEXT("backup"),TEXT("Restore previous save"),675,270,540);
            Text(TEXT("Changes save automatically; leaving also saves."),675,337,.86,Soft);
            Text(TEXT("Restoring retains the replaced file for recovery."),675,373,.86,Soft);
            Text(S.ReducedMotion?TEXT("Plant state is unchanged by this preference."):TEXT("Growth blends over six seconds after each morning."),65,465,.87,Soft);
            if(P->ProtectSave)Text(TEXT("The save is unreadable and protected. Restore a valid backup."),65,540,.98,FLinearColor(1,.65,.45,1));
        } else {
            Text(TEXT("Packing a planted pot stores the living plant here. Choose one to replant it."),65,159,.92,Soft);
            if(S.Stored.empty())Text(TEXT("Your stored plants will appear here."),65,230,1,Green);
            for(int N=0;N<10;++N){const int I=P->SeedPage*10+N;if(I>=int(S.Stored.size()))break;const auto& V=S.Stored[I];Button(FString::Printf(TEXT("stored%d"),I),FString::Printf(TEXT("%s   /   %.0f%% grown"),*PlantTitle(V.Kind),Fraction(V)*100),65+(N%2)*580,210+(N/2)*65,550,43);}
            Button(TEXT("next"),TEXT("Next stored plants"),940,591,275);
        }
        if(P->MessageTime>0)Text(P->Message,65,651,.86,Green);
        return;
    }
    if(P->Quiet)return;
    Rect(22,20,510,70,Panel);Text(TEXT("IN SEASON  /  STARTER GARDEN"),38,31,.96,Green);
    Text(FString::Printf(TEXT("%s  /  Day %d    %d petals    Hazel: %d/%d %s"),Seasons[G.Season()],S.Day,S.Coins,S.Basket[G.OrderKind()],G.OrderCount(),*PlantTitle(G.OrderKind())),38,60,.75);
    Rect(22,564,800,137,Panel);
    FString Selected=Tools[P->Tool];if(P->Tool==1)Selected+=TEXT("  /  ")+PlantTitle(P->Seed);
    if(P->Tool==3)Selected+=FString::Printf(TEXT("  /  %.2f m square"),P->PruneWidth/100);
    if(P->Tool==8)Selected+=P->HoeRaise?TEXT("  /  RAISE"):TEXT("  /  LOWER");
    if(P->BuildKind>=0)Selected=TEXT("PLACE  /  ")+FString(UTF8_TO_TCHAR(Objects[P->BuildKind].Name));
    if(P->MovingPlant||P->MovingProp)Selected=TEXT("MOVE  /  click destination, right mouse cancels");
    if(P->StoredIndex>=0)Selected=TEXT("REPLANT STORED PLANT");
    Text(Selected,38,577,1.04,Green);Text(TEXT("1-9 tools   /   Tab garden book   /   G next morning   /   Z undo"),38,611,.86);
    Text(P->MessageTime>0?P->Message:TEXT("Water, grow, gather. Your garden keeps its own pace."),38,658,.78,Soft);
    const int I=P->Reach?G.Nearest(P->Target.X,P->Target.Y,P->Layer): -1;
    if(I>=0){const auto& F=S.Plants[I];Rect(850,564,407,137,Panel);Text(PlantTitle(F.Kind),867,577,.99,Green);Text(FString::Printf(TEXT("%.0f%% grown  /  %s"),Fraction(F)*100,G.Ready(F)?TEXT("Ready to gather"):TEXT("Growing")),867,612,.84);Text(FString::Printf(TEXT("Water %.1f   Stress %.0f%%   %s"),F.Water,F.Stress*100,PlantLayers[Profiles[F.Kind].Layer]),867,650,.8,Soft);}
    Rect(637,358,6,2,Green);Rect(639,356,2,6,Green);
}
