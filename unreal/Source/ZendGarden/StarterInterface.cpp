#include "StarterInterface.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "StarterCharacter.h"
#include "InterfaceCatalogue.h"
#include "Engine/Texture2D.h"
#include "Misc/Paths.h"
#include "Fonts/CompositeFont.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SUniformGridPanel.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Input/SComboBox.h"
#include "Components/SpotLightComponent.h"
using namespace Zend::Starter;
namespace {
const FLinearColor Cream(.99f,.944f,.793f),Gold(.98f,.77f,.39f),Pine(.052f,.112f,.091f),Ochre(.29f,.146f,.04f);
FString Title(int K){return UTF8_TO_TCHAR(Titles[K]);} const TCHAR* Seasons[]={TEXT("Spring"),TEXT("Summer"),TEXT("Autumn"),TEXT("Winter")};const TCHAR* Sites[]={TEXT("Any site"),TEXT("Sun"),TEXT("Shade"),TEXT("Waterside")};}
FSlateFontInfo SStarterInterface::Font(int Size) const {static TSharedPtr<const FCompositeFont> Face=MakeShared<FCompositeFont>(FName(TEXT("Regular")),FPaths::ProjectContentDir()/TEXT("Interface/GardenSerif.ttf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);return FSlateFontInfo(Face,Size);}
const FSlateBrush* SStarterInterface::Brush(const FString& Key,bool Box) {
    if(auto* Found=Brushes.Find(Key))return Found->Get();
    auto B=MakeShared<FSlateBrush>();auto* T=LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/InSeason/")+Key+TEXT(".")+Key));
    if(T){Textures.Emplace(T);B->SetResourceObject(T);B->ImageSize=FVector2D(T->GetSizeX(),T->GetSizeY());}
    B->DrawAs=Box?ESlateBrushDrawType::Box:ESlateBrushDrawType::Image;B->Margin=FMargin(Key==TEXT("UI_button")?.03125f:.125f);Brushes.Add(Key,B);return &B.Get();
}
TSharedRef<SWidget> SStarterInterface::Text(const FString& T,int Size,bool Dark){return SNew(STextBlock).Text(FText::FromString(T)).Font(Font(Size)).ColorAndOpacity(Dark?FLinearColor(.031,.067,.049):Cream).AutoWrapText(true);}
TSharedRef<SWidget> SStarterInterface::Photo(const FString& Key,float W,float H){
    // Newly streamed textures can still report a square placeholder size.
    // The workshop contact sheets are always 16:9, so fit those explicitly.
    if(Key.StartsWith(TEXT("Shop")))
        return SNew(SBox).WidthOverride(W).HeightOverride(H)[SNew(SImage).Image(Brush(Key))];
    return SNew(SBox).WidthOverride(W).HeightOverride(H)
        [SNew(SScaleBox).Stretch(EStretch::ScaleToFit)[SNew(SImage).Image(Brush(Key))]];
}
FReply SStarterInterface::Act(FString A){
    if(A.StartsWith(TEXT("route"))){
        const int I=FCString::Atoi(*A.Mid(5));
        if(I>=0&&I<ExhibitCount){Destination=Destination==I?-1:I;Detail=-1;P->OpenMenu();}
        return FReply::Handled();
    }
    if(A==TEXT("quality")){
        P->FilterSpeckles(!P->SpeckleFilter);
        Rebuild();return FReply::Handled();
    }
    if(A==TEXT("layout")){Style=(Style+1)%3;Rebuild();return FReply::Handled();}
    if(A.StartsWith(TEXT("info"))){const int K=FCString::Atoi(*A.Mid(4));if(K<0||K>=VarietyCount)return FReply::Unhandled();Detail=K;Rebuild();return FReply::Handled();}
    if(A==TEXT("back")){Detail=-1;Rebuild();return FReply::Handled();}
    if(A.StartsWith(TEXT("tool"))){P->SetTool(FCString::Atoi(*A.Mid(4)));if(P->Menu)P->OpenMenu();return FReply::Handled();}
    if(A==TEXT("morning")){P->Garden.Morning();P->Changed(true);P->Tell(TEXT("A new morning. Water your plants to help them grow."));return FReply::Handled();}
    if(A==TEXT("torch")){P->Torch->ToggleVisibility();return FReply::Handled();}
    if(A.StartsWith(TEXT("tab"))||A.StartsWith(TEXT("seed")))Detail=-1;
    P->MenuAction(FName(*A));LastPage=-1;return FReply::Handled();
}
TSharedRef<SWidget> SStarterInterface::Button(const FString& Label,const FString& Action,bool Selected){
    return SNew(SButton).ButtonStyle(&Buttons).ContentPadding(FMargin(9,7)).HAlign(HAlign_Center).VAlign(VAlign_Center)
        .ButtonColorAndOpacity_Lambda([this,Action,Selected](){
            return Selected||Action==FString::Printf(TEXT("tab%d"),P->MenuPage)?Ochre:Pine;
        }).OnClicked_Lambda([this,Action](){return Act(Action);})[
            SNew(STextBlock).Text(FText::FromString(Label)).Font(Font(13)).ColorAndOpacity(Cream)
            .AutoWrapText(false).WrapTextAt(Action.StartsWith(TEXT("buy"))?184.f:395.f).Justification(ETextJustify::Center)];
}
void SStarterInterface::Construct(const FArguments& Args){
    P=Args._Player;
    Panel=FSlateRoundedBoxBrush(FLinearColor(.014,.039,.031,.95),14.f,FLinearColor(.52,.39,.18,.9),1.2f);
    Paper=FSlateRoundedBoxBrush(FLinearColor(.88,.807,.634),9.f);
    Buttons.SetNormal(FSlateRoundedBoxBrush(FLinearColor::White,7.f));
    Buttons.SetHovered(FSlateRoundedBoxBrush(FLinearColor(1.5,1.45,1.3),7.f,Gold,1.f));
    Buttons.SetPressed(FSlateRoundedBoxBrush(FLinearColor(.74,.72,.68),7.f,Gold,1.f));
    Categories.Add(MakeShared<FString>(TEXT("All plants")));Categories.Add(MakeShared<FString>(TEXT("Favourites")));Categories.Add(MakeShared<FString>(TEXT("Recently planted")));
    TSet<FString> Unique;for(auto* C:Zend::PlantCategories)Unique.Add(UTF8_TO_TCHAR(C));TArray<FString> Sorted=Unique.Array();Sorted.Sort();for(auto C:Sorted)Categories.Add(MakeShared<FString>(C));
    auto Root=SNew(SOverlay).Visibility_Lambda([this](){return P->Quiet?EVisibility::Collapsed:EVisibility::SelfHitTestInvisible;});
    auto Header=SNew(SHorizontalBox);
    auto Place=SNew(SVerticalBox);
    Place->AddSlot().AutoHeight()[SNew(STextBlock).Font(Font(11)).ColorAndOpacity(Gold).Text(FText::FromString(TEXT("Z E N D   G A R D E N     /     I N   S E A S O N")))];
    Place->AddSlot().AutoHeight()[SNew(STextBlock).Font(Font(19)).ColorAndOpacity(Cream).Text_Lambda([this](){
        const auto At=P->GetActorLocation();
        if(P->Garden.Current.Home){
            for(const auto& O:P->Garden.Current.Props)if(O.Kind==15&&FVector::Dist2D(At,FVector(O.X,O.Y,0))<530)
                return FText::FromString(TEXT("The lily pond"));
            const int Tree=P->Garden.Nearest(At.X,At.Y,3,420);
            if(Tree>=0&&P->Garden.Current.Plants[Tree].Kind==82)return FText::FromString(TEXT("Apple orchard"));
            return FText::FromString(TEXT("Home garden"));
        }
        return FText::FromString(UTF8_TO_TCHAR(District(At.X,At.Y)));
    })];
    Header->AddSlot().AutoWidth().VAlign(VAlign_Center)[Place];
    Header->AddSlot().AutoWidth().Padding(28,0,0,0).VAlign(VAlign_Center)[SNew(STextBlock).Font(Font(13)).ColorAndOpacity(Cream).Text_Lambda([this](){
        auto& G=P->Garden;return FText::FromString(FString::Printf(TEXT("%s   /   Day %d\n%d petals"),Seasons[G.Season()],G.Current.Day,G.Current.Coins));
    })];
    Root->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(20,16)[SNew(SBorder).BorderImage(&Panel).Padding(FMargin(18,9))[Header]];
    auto Commands=SNew(SHorizontalBox);
    Commands->AddSlot().AutoWidth().Padding(2)[Button(TEXT("Torch   T"),TEXT("torch"))];
    Commands->AddSlot().AutoWidth().Padding(2)[Button(TEXT("Garden   Tab"),TEXT("close"))];
    Root->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(20,16)[SNew(SBorder).BorderImage(&Panel).Padding(5)[Commands]];
    Root->AddSlot().HAlign(HAlign_Left).Padding(20,94,0,20)[SNew(SBox).WidthOverride(492).Visibility_Lambda([this](){return P->Menu?EVisibility::Visible:EVisibility::Collapsed;})[
        SNew(SBorder).BorderImage(&Panel).Padding(16)[SAssignNew(Sidebar,SVerticalBox)]]];
    Sidebar->AddSlot().AutoHeight()[
        SNew(SHorizontalBox)+SHorizontalBox::Slot().VAlign(VAlign_Center).FillWidth(1)[Text(TEXT("Garden journal"),21)]
        +SHorizontalBox::Slot().AutoWidth()[Button(TEXT("Settings"),TEXT("tab4"))]
        +SHorizontalBox::Slot().AutoWidth().Padding(4,0,0,0)[Button(TEXT("Close"),TEXT("close"))]];
    auto Tabs=SNew(SHorizontalBox);
    const TCHAR* Names[]={TEXT("Seeds"),TEXT("Shop"),TEXT("Orders"),TEXT("Guide")};
    for(int I=0;I<4;++I)Tabs->AddSlot().FillWidth(1).Padding(2,0)[Button(Names[I],FString::Printf(TEXT("tab%d"),I))];
    Sidebar->AddSlot().AutoHeight().Padding(0,10)[Tabs];
    Sidebar->AddSlot().FillHeight(1)[SAssignNew(Page,SBox)];
    auto Notes=SNew(SVerticalBox);
    Notes->AddSlot().AutoHeight()[SNew(STextBlock).Font(Font(11)).ColorAndOpacity(Gold).Text_Lambda([this](){
        return FText::FromString(!P->Menu&&P->Precision?TEXT("S I N G L E    C U T"):
            P->Garden.Current.Home?TEXT("G A R D E N    N O T E S"):TEXT("H A Z E L ' S    B A S K E T"));
    })];
    Notes->AddSlot().AutoHeight().Padding(0,4,0,0)[SNew(STextBlock).Font(Font(14)).ColorAndOpacity(Cream).AutoWrapText(true).Text_Lambda([this](){
        auto& G=P->Garden;
        FString S=FString::Printf(TEXT("%d / %d   %s"),G.Current.Basket[G.OrderKind()],G.OrderCount(),*Title(G.OrderKind()));
        const auto& W=G.Current.Walk;
        if(G.Current.Home){
            S.Empty();
            const int Flower=G.PlantIndex(W.Flower);
            if(W.Hints&&(!P->Precision||P->Menu)){
                if(!W.Picked&&Flower<0)S=TEXT("A flower for Jun\n\nPress 2 and click the soil by the birdbath. Any flower will do. Tab opens the seed book.");
                else if(!W.Picked){
                    const auto& F=G.Current.Plants[Flower];
                    const FVector D=FVector(F.X,F.Y,0)-P->GetActorLocation();
                    const float Turn=FRotator::NormalizeAxis(D.Rotation().Yaw-P->GetControlRotation().Yaw);
                    S=Title(F.Kind)+TEXT("\n");
                    S+=G.Ready(F)?TEXT("Your first bloom is ready. Press 5 and click to gather it."):
                       F.Water>0?TEXT("Your flower has a good drink. Press G for morning when you’re ready."):
                       TEXT("Press 3 and water the marked flower with a click.");
                    if(D.Size2D()>110)S+=FString::Printf(TEXT("\n\n%s   ·   %.1f m"),FMath::Abs(Turn)<16?TEXT("Ahead"):
                        FMath::Abs(Turn)>155?TEXT("Behind you"):Turn>0?TEXT("To your right"):TEXT("To your left"),D.Size2D()/100.);
                }else if(!W.Shared)S=TEXT("Jun would love a bloom.\nOpen Tab and choose Orders whenever you like.");
                else if(!W.MadeBed)S=TEXT("Make a bed of your own.\nPress 9 and drag on the grass. Try curving around a tree.");
                else if(!W.Filled)S=TEXT("What would grow beside it?\nChoose a seed in Tab and plant it in your new soil.");
                else if(!W.Shaped)S=TEXT("Try the apple tree near the potting bench. Press 4 and aim along a branch to see the cut. Z brings it back.");
                else if(!W.Decorated)S=TEXT("Find a place to rest. Tab opens the shop. Try a seat by the pond, or move the old bench with 6.");
                else if(G.Current.Day>=3&&!G.Current.Upgrades[0])S=TEXT("Water a wider border in one pour. Find tool upgrades in the shop.");
                else if(G.Current.Day%3==0)S=TEXT("Try the shade under the old trees for ferns, or plant irises beside the lily pond.");
                else if(G.Current.Day%3==1)S=TEXT("B lets you sit near a bench. Try a quiet evening with dusk on in Settings.");
                else S=TEXT("Take your time. Hazel has more requests under Orders.");
                if(!P->Menu)S+=TEXT("\n\nJ   Hide hints");
            }
            if(P->Menu)S+=FString::Printf(TEXT("\n\n%d plants   ·   %d petals"),int(G.Current.Plants.size()),G.Current.Coins);
        }
        if(P->Precision&&!P->Menu){
            if(P->MapleFork>=0)S=FString::Printf(TEXT("Maple bough %d\nClick to remove this bough."),P->MapleFork+1);
            else if(!P->AimUID)S=P->NearbyTips.Num()?TEXT("The small rings mark tips. Aim at one to preview your cut."):
                TEXT("Aim at a mature branch. Look for a gold mark before clicking.");
            else S=P->AlongBranch?TEXT("Cut from the cross to the tip."):TEXT("Only the gold branch will go.");
        }
        if(Destination>=0){
            const auto B=Exhibit(Destination);const FVector At=P->GetActorLocation();
            const FVector Offset(B.X-At.X,B.Y-At.Y,0);
            const float Angle=FRotator::NormalizeAxis(Offset.Rotation().Yaw-P->GetControlRotation().Yaw);
            const TCHAR* Turn=FMath::Abs(Angle)<12?TEXT("Ahead"):FMath::Abs(Angle)>150?TEXT("Turn around"):Angle>0?TEXT("Bear right"):TEXT("Bear left");
            S+=FString::Printf(TEXT("\n\n%03d    %s\n%s    /    %.1f m"),Destination+1,*Title(ExhibitKind(Destination)),Offset.Size2D()<340?TEXT("At the bed"):Turn,Offset.Size2D()/100.);
        }
        if(P->Menu&&!G.Current.Home)S+=FString::Printf(TEXT("\n\n%d / %d planted\n%d labelled beds"),int(G.Current.Plants.size()),Garden::Capacity,ExhibitCount);
        const int I=P->Reach&&!P->Menu?(P->AimUID?G.PlantIndex(P->AimUID):G.Nearest(P->Target.X,P->Target.Y,P->Layer)):-1;
        if(I>=0&&P->MapleFork<0){
            const auto& F=G.Current.Plants[I];
            if(P->Tool==3&&P->Precision&&ShootCount(F))
                S+=FString::Printf(TEXT("\n\nBranch %d of %d    ·    Keep %d%%"),P->AimShoot+1,ShootCount(F),P->AimKeep*100/255);
            S+=FString::Printf(TEXT("\n\n%s\n%.0f%% grown   ·   %s\nWater %.1f   ·   Stress %.0f%%"),*Title(F.Kind),Fraction(F)*100,G.Ready(F)?TEXT("Ready"):TEXT("Growing"),F.Water,F.Stress*100);
        }
        return FText::FromString(S);
    })];
    Root->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0,82,20,0)[SNew(SBox).WidthOverride(260)
        .Visibility_Lambda([this](){return (Style==2||(P->Garden.Current.Home&&!P->Garden.Current.Walk.Hints))&&!P->Menu&&Destination<0&&!P->Precision&&(!P->Reach||P->Garden.Nearest(P->Target.X,P->Target.Y,P->Layer)<0)?EVisibility::Collapsed:EVisibility::Visible;})[
        SNew(SBorder).BorderImage(&Panel).Padding(FMargin(16,13))[Notes]]];
    auto Tray=SNew(SHorizontalBox);
    const TCHAR* Tools[]={TEXT("Walk"),TEXT("Plant"),TEXT("Water"),TEXT("Prune"),TEXT("Gather"),TEXT("Move"),TEXT("Pack"),TEXT("Rake"),P->Garden.Current.Home?TEXT("Beds"):TEXT("Hoe")};
    for(int I=0;I<9;++I){
        auto Cell=SNew(SVerticalBox);
        Cell->AddSlot().AutoHeight().HAlign(HAlign_Center)[SNew(STextBlock).Font(Font(11)).ColorAndOpacity(Gold).Text(FText::AsNumber(I+1))];
        Cell->AddSlot().AutoHeight().HAlign(HAlign_Center)[Text(Tools[I],13)];
        Tray->AddSlot().AutoWidth().Padding(2)[SNew(SBox).WidthOverride(79)
            .Visibility_Lambda([this,I](){return Style==2&&P->Tool!=I?EVisibility::Collapsed:EVisibility::Visible;})[
            SNew(SButton).ButtonStyle(&Buttons).ContentPadding(FMargin(3,5)).HAlign(HAlign_Center)
            .ButtonColorAndOpacity_Lambda([this,I](){return P->Tool==I?Ochre:Pine;})
            .OnClicked_Lambda([this,I](){return Act(FString::Printf(TEXT("tool%d"),I));})[Cell]]];
    }
    Tray->AddSlot().AutoWidth().Padding(5,2)[Button(TEXT("Morning   G"),TEXT("morning"))];
    Root->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(12,0,12,16)[SNew(SBox)
        .Visibility_Lambda([this](){return P->Menu?EVisibility::Collapsed:EVisibility::Visible;})[
        SNew(SBorder).BorderImage(&Panel).Padding(5)[Tray]]];
    Root->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,94)[SNew(SBox).MaxDesiredWidth(610)
        .Visibility_Lambda([this](){return P->Menu||(Style!=0&&P->MessageTime<=0&&P->Tool!=3&&P->Tool!=8)?EVisibility::Collapsed:EVisibility::Visible;})[
        SNew(SBorder).BorderImage(&Panel).Padding(FMargin(16,8))[
        SNew(STextBlock).Font(Font(13)).ColorAndOpacity(Cream).WrapTextAt(570).Justification(ETextJustify::Center).Text_Lambda([this](){
            if(P->MapleFork>=0)return FText::FromString(TEXT("Click to trim the marked maple bough    ·    Z undo"));
            if(P->Tool==8&&P->Garden.Current.Home&&P->MessageTime<=0){
                const TCHAR* Surface=P->Finish==GroundPlan::Soil?TEXT("Soil"):P->Finish==GroundPlan::Gravel?TEXT("Gravel"):TEXT("Restore grass");
                return FText::FromString(FString::Printf(TEXT("%s   ·   %.2f m    /    Drag    ·    R surface    ·    [ ] size    ·    Z undo"),Surface,P->BrushRadius*.02));
            }
            return FText::FromString(P->MessageTime>0&&!P->AimUID?P->Message:P->Tool==3?(P->Precision?
                (P->AimUID?(P->AlongBranch?
                    FString::Printf(TEXT("Keep %d%%   ·   Click to cut gold   ·   Z undo"),P->AimKeep*100/255):
                    FString::Printf(TEXT("Click to cut branch %d   ·   Alt to shorten   ·   R area"),P->AimShoot+1)):FString(TEXT("Aim at a mature shoot   ·   R area"))):
                FString::Printf(TEXT("Pruning area  %.0f cm   ·   [ ] width   ·   R single shoot"),P->PruneWidth)):P->Tool==1?FString::Printf(TEXT("Plant    /    %s      [  ]   change seed"),*Title(P->Seed)):TEXT("Tab   Garden journal     ·     H   Hide interface"));
        })]]];
    ChildSlot[SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)[SNew(SBox)
        .WidthOverride_Lambda([this](){return FOptionalSize(FMath::Max(1080.f,float(GetCachedGeometry().GetLocalSize().X)));})
        .HeightOverride_Lambda([this](){return FOptionalSize(FMath::Max(640.f,float(GetCachedGeometry().GetLocalSize().Y)));})[Root]]];
    Rebuild();
}
void SStarterInterface::Filter(const FString& T,const FString& C){
    Query=T;Category=C;Detail=-1;Rebuild();
}
TSharedRef<SWidget> SStarterInterface::PlantCard(int K){
    const auto& R=Profiles[K];auto C=SNew(SVerticalBox);
    C->AddSlot().AutoHeight().HAlign(HAlign_Center)[Photo(FString::Printf(TEXT("UI_Plant%d"),K),178,103)];
    C->AddSlot().AutoHeight().Padding(5,4)[SNew(SBox).HeightOverride(50)[Text(Title(K),14,true)]];
    C->AddSlot().AutoHeight().Padding(5,0,0,5)[Text(FString::Printf(TEXT("%s    /    %d days"),Sites[R.Condition],R.Days),12,true)];
    return SNew(SVerticalBox)
        +SVerticalBox::Slot().AutoHeight()[SNew(SButton).ButtonStyle(&Buttons).ContentPadding(0).OnClicked_Lambda([this,K](){return Act(FString::Printf(TEXT("seed%d"),K));})[
            SNew(SBorder).BorderImage(&Paper).Padding(7)[C]]]
        +SVerticalBox::Slot().AutoHeight().Padding(0,3)[SNew(SHorizontalBox)
            +SHorizontalBox::Slot().FillWidth(1)[Button(TEXT("Details"),FString::Printf(TEXT("info%d"),K))]
            +SHorizontalBox::Slot().AutoWidth().Padding(3,0,0,0)[Button(P->Garden.Current.Favourite(K)?TEXT("Saved"):TEXT("Save"),FString::Printf(TEXT("fav%d"),K),P->Garden.Current.Favourite(K))]];
}
void SStarterInterface::RebuildCards(){
    if(!Cards.IsValid()||P->MenuPage!=0||Detail>=0)return;Cards->ClearChildren();auto Grid=SNew(SUniformGridPanel).SlotPadding(FMargin(3,5));VisibleCount=0;
    for(int K=0;K<VarietyCount;++K){if(!Query.IsEmpty()&&!Title(K).Contains(Query))continue;
        if(Category==TEXT("Favourites")&&!P->Garden.Current.Favourite(K))continue;
        if(Category==TEXT("Recently planted")&&std::find(P->Garden.Current.Recent.begin(),P->Garden.Current.Recent.end(),K)==P->Garden.Current.Recent.end())continue;
        if(Category!=TEXT("All plants")&&Category!=TEXT("Favourites")&&Category!=TEXT("Recently planted")&&Category!=UTF8_TO_TCHAR(Zend::PlantCategories[K]))continue;
        Grid->AddSlot(VisibleCount%2,VisibleCount/2)[PlantCard(K)];++VisibleCount;
    }
    Cards->AddSlot()[Grid];if(!VisibleCount)Cards->AddSlot().Padding(8)[Text(TEXT("No matching plants. Try another search or collection."))];
}
void SStarterInterface::Rebuild(){
    LastPage=P->MenuPage;LastDay=P->Garden.Current.Day;LastCoins=P->Garden.Current.Coins;LastFavourites=P->Garden.Current.Favourites;LastUpper=P->Garden.Current.UpperFavourites;
    LastThird=P->Garden.Current.ThirdFavourites;LastFourth=P->Garden.Current.FourthFavourites;LastFifth=P->Garden.Current.FifthFavourites;
    auto Body=SNew(SVerticalBox);Page->SetContent(Body);Cards.Reset();
    if(P->MenuPage==0&&Detail<0){
        Body->AddSlot().AutoHeight().Padding(0,3)[SNew(SEditableTextBox).Font(Font(14)).ForegroundColor(Cream).FocusedForegroundColor(Cream).Padding(FMargin(10,7)).HintText(FText::FromString(TEXT("Search plants…"))).Text(FText::FromString(Query)).OnTextChanged_Lambda([this](const FText& T){Query=T.ToString();RebuildCards();})];
        Body->AddSlot().AutoHeight().Padding(0,5)[SNew(SComboBox<TSharedPtr<FString>>).ContentPadding(FMargin(10,6)).OptionsSource(&Categories).OnGenerateWidget_Lambda([this](TSharedPtr<FString> C){return Text(*C,14);}).OnSelectionChanged_Lambda([this](TSharedPtr<FString> C,ESelectInfo::Type){if(C){Category=*C;RebuildCards();}})[SNew(STextBlock).Font(Font()).Text_Lambda([this](){return FText::FromString(Category);})]];
        Body->AddSlot().AutoHeight().Padding(0,4)[Button(TEXT("Stored living plants"),TEXT("tab5"))];Body->AddSlot().FillHeight(1)[SAssignNew(Cards,SScrollBox)];RebuildCards();return;
    }
    auto Scroll=SNew(SScrollBox);Body->AddSlot().FillHeight(1)[Scroll];auto Add=[&](TSharedRef<SWidget> W){Scroll->AddSlot().Padding(2,6)[W];};auto& G=P->Garden;auto& S=G.Current;
    if(P->MenuPage==0){const int K=Detail;const auto& R=Profiles[K];Add(Button(TEXT("‹ All seeds"),TEXT("back")));Add(Photo(FString::Printf(TEXT("UI_Plant%d"),K),300,220));Add(Text(Title(K),22));
        for(int I=0;!S.Home&&I<ExhibitCount;++I)if(ExhibitKind(I)==K){const auto B=Exhibit(I);
            Add(Text(FString::Printf(TEXT("Bed %03d    /    %s"),I+1,UTF8_TO_TCHAR(District(B.X,B.Y))),15));
            Add(Button(Destination==I?TEXT("Stop directions"):TEXT("Guide me to this bed"),FString::Printf(TEXT("route%d"),I)));}
        Add(Text(FString::Printf(TEXT("%s\n%s · %d growing mornings\nMature height %.0f cm · %d bed spaces\n\nWater before each morning for faster growth. Pruning relieves stress; gathering lets plants regrow.\n\nWildlife: %s"),UTF8_TO_TCHAR(Zend::PlantCategories[K]),Sites[R.Condition],R.Days,R.Height*100,1<<R.Layer,UTF8_TO_TCHAR(Zend::PlantWildlife[K]))));Add(Button(TEXT("Plant this seed"),FString::Printf(TEXT("seed%d"),K)));return;}
    if(P->MenuPage==1){
        Add(Text(TEXT("Decor & lighting"),20));
        Add(Text(TEXT("Use the terracotta pot for live planting. Other planted displays are decorative."),14));
        auto Grid=SNew(SUniformGridPanel).SlotPadding(4);
        for(int I=0;I<ObjectCount;++I){
            const auto& Item=Objects[I];
            Grid->AddSlot(I%2,I/2)[SNew(SVerticalBox)
                +SVerticalBox::Slot().AutoHeight().Padding(0,0,0,3)
                [SNew(SBorder).BorderImage(&Paper).Padding(5).HAlign(HAlign_Center)
                    [Photo(FString::Printf(TEXT("Shop%02d"),I),192,108)]]
                +SVerticalBox::Slot().AutoHeight()
                [Button(FString::Printf(TEXT("%s\n%d petals"),UTF8_TO_TCHAR(Item.Name),Item.Price),
                        FString::Printf(TEXT("buy%d"),I))]];
        }
        Add(Grid);
        Add(Text(TEXT("Tool upgrades"),20));
        for(int I=0;I<5;++I)
            Add(Button(FString::Printf(TEXT("%s · %d/2 · %d petals"),UTF8_TO_TCHAR(UpgradeNames[I]),S.Upgrades[I],
                45+45*S.Upgrades[I]),FString::Printf(TEXT("upgrade%d"),I)));
        Add(Text(TEXT("First upgrade: day 3. Second: day 18.\nObjects cost petals when placed. Packing refunds their price.")));
    }
    else if(P->MenuPage==2){
        if(G.WelcomeOrder()){
            Add(Text(TEXT("A flower for Jun"),22));
            Add(Text(FString::Printf(TEXT("One %s for the kitchen table. There’s no hurry."),*Title(S.Walk.Kind))));
            Add(Button(TEXT("Share a bloom    +12 petals"),TEXT("share")));
        }
        const int K=G.OrderKind(),Need=G.OrderCount();
        Add(Text(TEXT("Hazel's request"),20));
        Add(Photo(FString::Printf(TEXT("UI_Plant%d"),K),300,120));
        Add(Text(FString::Printf(TEXT("%d / %d   %s   ·   %d petals"),S.Basket[K],Need,*Title(K),G.OrderReward())));
        if(S.Basket[K]>=Need)Add(Button(TEXT("Deliver basket"),TEXT("deliver")));
        else Add(Text(TEXT("Gather the remaining plants with 5 when they’re ready."),13));
        Add(Text(TEXT("Your basket"),20));
        bool Any=false;
        for(int J=0;J<VarietyCount;++J)if(S.Basket[J]){
            Any=true;
            const auto Name=FString::Printf(TEXT("%s × %d"),*Title(J),S.Basket[J]);
            if(S.Basket[J]<=G.Reserved(J))Add(Text(Name+TEXT("    ·    For a neighbour"),14));
            else Add(Button(Name+FString::Printf(TEXT("\nSell spare +%d"),G.SaleValue(J)),FString::Printf(TEXT("sell%d"),J)));
        }
        if(!Any)Add(Text(TEXT("Your harvest will appear here.")));
    }
    else if(P->MenuPage==3){
        Add(Text(TEXT("A first visit"),22));
        if(S.Home){
            Add(Text(TEXT("The garden is yours. Follow Jun’s notes or wander at your own pace. All seeds and tools are available from your first morning.")));
            Add(Button(S.Walk.Hints?TEXT("J    /    Hide garden hints"):TEXT("J    /    Show garden hints"),TEXT("hints")));
            Add(Text(TEXT("A flower for Jun"),19));
            Add(Text(TEXT("Choose a flower under Seeds. Click to plant, then water with 3. Your first watered flower blooms the next morning (G). Gather it with 5 and share it under Orders. Nothing expires.")));
            Add(Text(TEXT("Shape the garden"),19));
            Add(Text(TEXT("9    Drag to make a bed or extend one. R cycles soil, gravel and grass. Use [ ] for a narrower or wider brush. Z undoes a whole stroke. Grass keeps existing plants alive.\n\nYou can plant straight into grass. Soil protects the roots from repeated area cuts. Leave gravel clear for walking. Try waterside plants near the pond and shade plants under the old trees.")));
        }else Add(Text(TEXT("Plant two cosmos in the sunny bed. Water, advance mornings, gather and deliver to Hazel.\n\nFollow the gravel walks to all 307 beds. Cedar Walk and Palm Walk hold beds 226–307. Sunrise Terrace has flowers, grasses and cacti. The Beginning has shrubs, orchard trees and natives. Find fungi and ferns in Fern Hollow, and vegetables beside the pond in Willow Water. Seed details give each bed number.")));
        Add(Text(TEXT("WASD / arrows: move\nMouse: look · Shift: sprint\nSpace: jump, then double jump\nCtrl: kneel · B: sit near a seat\n\n1–9 selects a tool. Click or hold to use it.\n[ / ] chooses seeds or pruning width. L changes target layer.\n4 selects one branch on a mature plant. Click to trim gold, or hold Alt to shorten at the cross. R switches to area pruning. Z undoes a cut.\n\n6 moves a plant or object. Q / E rotates an object. Right mouse cancels.\n7 removes plants or packs objects. Stored potted plants remain alive.\n8 rakes paths. In the collection garden, 9 shapes the practice patch and R changes direction.\nZ undoes your last action.\n\nG: next morning · T: torch\nF: prune an aimed maple bough\nH: hide interface · Tab: close menu\n\nThree cuts clear plants outside beds. Bed plants remain and recover. Wild plants can be gathered once per day.")));}
    else if(P->MenuPage==4){Add(Text(TEXT("Garden settings"),22));
        Add(Button(S.Home?TEXT("Save and visit the collection"):TEXT("Save and go home"),TEXT("garden")));
        Add(Text(TEXT("Home and the labelled collection keep separate saves."),12));
        Add(Button(S.ThirdPerson?TEXT("V    /    Third person"):TEXT("V    /    First person"),TEXT("view")));
        Add(Button(S.Bare?TEXT("N    /    Bare hands"):TEXT("N    /    Gardening gloves"),TEXT("hands")));
        Add(Button(Style==0?TEXT("HUD    /    Field journal"):Style==1?TEXT("HUD    /    Compact"):TEXT("HUD    /    Focus"),TEXT("layout")));
        Add(Text(TEXT("Click to cycle layouts for this session. Compact hides reminders. Focus keeps the active tool."),12));Add(Button(P->SpeckleFilter?TEXT("Dark speckle filter    /    On"):TEXT("Dark speckle filter    /    Off"),TEXT("quality")));
        Add(Text(TEXT("Smooth isolated dark dots in the garden. Text and photos stay sharp."),12));Add(Button(S.Wind?TEXT("Occasional wind: on"):TEXT("Occasional wind: off"),TEXT("wind")));Add(Button(S.ReducedMotion?TEXT("Reduced motion: on"):TEXT("Reduced motion: off"),TEXT("motion")));Add(Text(TEXT("Reduced motion stills the wind and sky, steadies tools and makes growth changes instant.")));Add(Button(S.Rain?TEXT("Weather: rain"):TEXT("Weather: clear"),TEXT("rain")));Add(Button(S.Dusk?TEXT("Time: dusk"):TEXT("Time: daylight"),TEXT("dusk")));Add(Text(FString::Printf(TEXT("Mouse sensitivity: %.2f"),S.Sensitivity)));Add(Button(TEXT("Slower"),TEXT("slower")));Add(Button(TEXT("Faster"),TEXT("faster")));Add(Button(TEXT("Save garden now"),TEXT("save")));Add(Button(TEXT("Restore previous save"),TEXT("backup")));Add(Text(P->ProtectSave?TEXT("Unreadable save protected. Restore a valid backup."):TEXT("Your garden saves automatically. Restoring a backup retains the replaced file.")));}
    else {Add(Text(TEXT("Stored living plants"),22));if(S.Stored.empty())Add(Text(TEXT("Pack a planted pot to keep its living plant here.")));for(int I=0;I<int(S.Stored.size());++I)Add(Button(Title(S.Stored[I].Kind),FString::Printf(TEXT("stored%d"),I)));Add(Button(TEXT("‹ Seeds"),TEXT("tab0")));}
}
void SStarterInterface::Tick(const FGeometry& G,double T,float D){SCompoundWidget::Tick(G,T,D);if(P->Menu&&(LastPage!=P->MenuPage||!WasMenu||LastDay!=P->Garden.Current.Day||LastCoins!=P->Garden.Current.Coins||LastFavourites!=P->Garden.Current.Favourites||LastUpper!=P->Garden.Current.UpperFavourites||LastThird!=P->Garden.Current.ThirdFavourites||LastFourth!=P->Garden.Current.FourthFavourites||LastFifth!=P->Garden.Current.FifthFavourites))Rebuild();WasMenu=P->Menu;}
FReply SStarterInterface::OnPreviewKeyDown(const FGeometry&,const FKeyEvent& E){if(P->Menu&&(E.GetKey()==EKeys::Tab||E.GetKey()==EKeys::Escape)){P->OpenMenu();return FReply::Handled();}return FReply::Unhandled();}
