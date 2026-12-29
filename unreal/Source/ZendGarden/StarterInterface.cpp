#include "StarterInterface.h"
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
#include "Widgets/Input/SSearchBox.h"
#include "Widgets/Input/SComboBox.h"
#include "Components/SpotLightComponent.h"
using namespace Zend::Starter;
namespace {FString Title(int K){return UTF8_TO_TCHAR(Zend::PlantNames[K]);} const TCHAR* Seasons[]={TEXT("Spring"),TEXT("Summer"),TEXT("Autumn"),TEXT("Winter")};const TCHAR* Sites[]={TEXT("Any site"),TEXT("Sun"),TEXT("Shade"),TEXT("Waterside")};}
FSlateFontInfo SStarterInterface::Font(int Size) const {static TSharedPtr<const FCompositeFont> Face=MakeShared<FCompositeFont>(FName(TEXT("Regular")),FPaths::ProjectContentDir()/TEXT("Interface/GardenSerif.ttf"),EFontHinting::Default,EFontLoadingPolicy::LazyLoad);return FSlateFontInfo(Face,Size);}
const FSlateBrush* SStarterInterface::Brush(const FString& Key,bool Box) {
    if(auto* Found=Brushes.Find(Key))return Found->Get();
    auto B=MakeShared<FSlateBrush>();auto* T=LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/InSeason/")+Key+TEXT(".")+Key));
    if(T){Textures.Emplace(T);B->SetResourceObject(T);B->ImageSize=FVector2D(T->GetSizeX(),T->GetSizeY());}
    B->DrawAs=Box?ESlateBrushDrawType::Box:ESlateBrushDrawType::Image;B->Margin=FMargin(Key==TEXT("UI_button")?.03125f:.125f);Brushes.Add(Key,B);return &B.Get();
}
TSharedRef<SWidget> SStarterInterface::Text(const FString& T,int Size,bool Dark){return SNew(STextBlock).Text(FText::FromString(T)).Font(Font(Size)).ColorAndOpacity(Dark?FLinearColor(.20,.12,.065):FLinearColor(.98,.91,.76)).AutoWrapText(true);}
TSharedRef<SWidget> SStarterInterface::Photo(const FString& Key,float W,float H){return SNew(SBox).WidthOverride(W).HeightOverride(H)[SNew(SScaleBox).Stretch(EStretch::ScaleToFit)[SNew(SImage).Image(Brush(Key))]];}
FReply SStarterInterface::Act(FString A){
    if(A.StartsWith(TEXT("info"))){const int K=FCString::Atoi(*A.Mid(4));if(K<0||K>=Zend::PlantCount)return FReply::Unhandled();Detail=K;Rebuild();return FReply::Handled();}
    if(A==TEXT("back")){Detail=-1;Rebuild();return FReply::Handled();}
    if(A.StartsWith(TEXT("tool"))){P->SetTool(FCString::Atoi(*A.Mid(4)));if(P->Menu)P->OpenMenu();return FReply::Handled();}
    if(A==TEXT("morning")){P->Garden.Morning();P->Changed(true);P->Tell(TEXT("A new morning. Water your plants to help them grow."));return FReply::Handled();}
    if(A==TEXT("torch")){P->Torch->ToggleVisibility();return FReply::Handled();}
    if(A.StartsWith(TEXT("tab")))Detail=-1;
    P->MenuAction(FName(*A));LastPage=-1;return FReply::Handled();
}
TSharedRef<SWidget> SStarterInterface::Button(const FString& Label,const FString& Action,bool Selected){return SNew(SButton).ButtonStyle(&Buttons).ContentPadding(FMargin(7,7)).ButtonColorAndOpacity(Selected?FLinearColor(1,.80,.42):FLinearColor::White).OnClicked_Lambda([this,Action](){return Act(Action);})[Text(Label,13)];}
void SStarterInterface::Construct(const FArguments& Args){
    P=Args._Player;Buttons.SetNormal(*Brush(TEXT("UI_button"),true));Buttons.SetHovered(*Brush(TEXT("UI_button")));Buttons.SetPressed(*Brush(TEXT("UI_button")));
    Categories.Add(MakeShared<FString>(TEXT("All plants")));Categories.Add(MakeShared<FString>(TEXT("Favourites")));Categories.Add(MakeShared<FString>(TEXT("Recently planted")));
    TSet<FString> Unique;for(auto* C:Zend::PlantCategories)Unique.Add(UTF8_TO_TCHAR(C));TArray<FString> Sorted=Unique.Array();Sorted.Sort();for(auto C:Sorted)Categories.Add(MakeShared<FString>(C));
    auto Root=SNew(SOverlay).Visibility_Lambda([this](){return P->Quiet?EVisibility::Collapsed:EVisibility::SelfHitTestInvisible;});
    Root->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(16,16)[SNew(SBorder).BorderImage(Brush(TEXT("UI_parchment"),true)).Padding(16)[Text(TEXT("Zend Garden · In Season"),19,true)]];
    Root->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(16,16)[SNew(SBorder).BorderImage(Brush(TEXT("UI_parchment"))).Padding(14)[SNew(STextBlock).Font(Font(15)).ColorAndOpacity(FLinearColor(.20,.12,.065)).Text_Lambda([this](){auto& G=P->Garden;return FText::FromString(FString::Printf(TEXT("%s  ·  Day %d     %d petals"),Seasons[G.Season()],G.Current.Day,G.Current.Coins));})]];
    Root->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(16)[SNew(SHorizontalBox)+SHorizontalBox::Slot().AutoWidth()[Button(TEXT("Torch · T"),TEXT("torch"))]+SHorizontalBox::Slot().AutoWidth()[Button(TEXT("Garden · Tab"),TEXT("close"))]];
    Root->AddSlot().HAlign(HAlign_Left).Padding(16,100,16,100)[SNew(SBox).WidthOverride(380).Visibility_Lambda([this](){return P->Menu?EVisibility::Visible:EVisibility::Collapsed;})[SNew(SBorder).BorderImage(Brush(TEXT("UI_wood"),true)).Padding(14)[SAssignNew(Sidebar,SVerticalBox)]]];
    auto Tabs=SNew(SHorizontalBox);const TCHAR* Names[]={TEXT("Seeds"),TEXT("Shop"),TEXT("Orders"),TEXT("Guide")};for(int I=0;I<4;++I)Tabs->AddSlot().FillWidth(1)[Button(Names[I],FString::Printf(TEXT("tab%d"),I))];
    Sidebar->AddSlot().AutoHeight()[SNew(SHorizontalBox)+SHorizontalBox::Slot().FillWidth(1)[Text(TEXT("Your garden"),20)]+SHorizontalBox::Slot().AutoWidth()[Button(TEXT("Settings"),TEXT("tab4"))]+SHorizontalBox::Slot().AutoWidth()[Button(TEXT("×"),TEXT("close"))]];
    Sidebar->AddSlot().AutoHeight().Padding(0,10)[Tabs];Sidebar->AddSlot().FillHeight(1)[SAssignNew(Page,SBox)];
    Root->AddSlot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(16,100,16,0)[SNew(SBox).WidthOverride(300)[SNew(SBorder).BorderImage(Brush(TEXT("UI_wood"))).Padding(16)[SNew(STextBlock).Font(Font(14)).ColorAndOpacity(FLinearColor(.98,.91,.76)).AutoWrapText(true).Text_Lambda([this](){auto& G=P->Garden;FString S=FString::Printf(TEXT("Your garden\n%d / %d plants\n20 collection beds · 3 examples each\n\nHazel's request\n%d / %d %s"),int(G.Current.Plants.size()),Garden::Capacity,G.Current.Basket[G.OrderKind()],G.OrderCount(),*Title(G.OrderKind()));const int I=P->Reach?G.Nearest(P->Target.X,P->Target.Y,P->Layer):-1;if(I>=0){const auto& F=G.Current.Plants[I];S+=FString::Printf(TEXT("\n\n%s\n%.0f%% grown · %s\nWater %.1f · Stress %.0f%%"),*Title(F.Kind),Fraction(F)*100,G.Ready(F)?TEXT("Ready to gather"):TEXT("Growing"),F.Water,F.Stress*100);}return FText::FromString(S);})]]];
    auto Tray=SNew(SHorizontalBox);const TCHAR* Tools[]={TEXT("Walk"),TEXT("Plant"),TEXT("Water"),TEXT("Prune"),TEXT("Gather"),TEXT("Move"),TEXT("Remove"),TEXT("Rake"),TEXT("Hoe")};const TCHAR* Icons[]={TEXT(""),TEXT("trowel"),TEXT("can"),TEXT("shears"),TEXT(""),TEXT(""),TEXT(""),TEXT("rake"),TEXT("trowel")};
    for(int I=0;I<9;++I){auto C=SNew(SVerticalBox);if(FCString::Strlen(Icons[I]))C->AddSlot().AutoHeight().HAlign(HAlign_Center)[Photo(FString(TEXT("UI_"))+Icons[I],40,27)];C->AddSlot().AutoHeight().HAlign(HAlign_Center)[Text(FString::Printf(TEXT("%d %s"),I+1,Tools[I]),12)];Tray->AddSlot().FillWidth(1).Padding(2)[SNew(SButton).ButtonStyle(&Buttons).ButtonColorAndOpacity_Lambda([this,I](){return P->Tool==I?FLinearColor(1,.77,.35):FLinearColor::White;}).OnClicked_Lambda([this,I](){return Act(FString::Printf(TEXT("tool%d"),I));})[C]];}
    Tray->AddSlot().AutoWidth().Padding(4)[Button(TEXT("Next morning\nG"),TEXT("morning"))];
    Root->AddSlot().VAlign(VAlign_Bottom).Padding(16,0,16,12)[SNew(SBorder).BorderImage(Brush(TEXT("UI_wood"))).Padding(8)[Tray]];
    Root->AddSlot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(410,0,320,92)[SNew(STextBlock).Font(Font(14)).ColorAndOpacity(FLinearColor(1,.95,.78)).ShadowOffset(FVector2D(1,1)).AutoWrapText(false).WrapTextAt(680).Justification(ETextJustify::Center).Text_Lambda([this](){return FText::FromString(P->MessageTime>0?P->Message:FString::Printf(TEXT("%s · Tab opens your garden"),*Title(P->Seed)));})];
    ChildSlot[Root];Rebuild();
}
void SStarterInterface::Filter(const FString& T,const FString& C){Query=T;Category=C;RebuildCards();}
TSharedRef<SWidget> SStarterInterface::PlantCard(int K){
    const auto& R=Profiles[K];auto C=SNew(SVerticalBox);C->AddSlot().AutoHeight().HAlign(HAlign_Center)[Photo(FString::Printf(TEXT("UI_Plant%d"),K),144,108)];C->AddSlot().AutoHeight().Padding(3)[Text(Title(K),14)];C->AddSlot().AutoHeight().Padding(3)[Text(FString::Printf(TEXT("%s · %d days\n%.0f cm · %d spaces"),Sites[R.Condition],R.Days,R.Height*100,1<<R.Layer),11)];C->AddSlot().AutoHeight().Padding(3)[Text(TEXT("Ready to plant"),11)];
    return SNew(SVerticalBox)+SVerticalBox::Slot().AutoHeight()[SNew(SButton).ButtonStyle(&Buttons).OnClicked_Lambda([this,K](){return Act(FString::Printf(TEXT("seed%d"),K));})[C]]+SVerticalBox::Slot().AutoHeight()[SNew(SHorizontalBox)+SHorizontalBox::Slot().FillWidth(1)[Button(TEXT("Details"),FString::Printf(TEXT("info%d"),K))]+SHorizontalBox::Slot().AutoWidth()[Button((P->Garden.Current.Favourites&(uint64_t(1)<<K))?TEXT("Saved"):TEXT("Save"),FString::Printf(TEXT("fav%d"),K))]];
}
void SStarterInterface::RebuildCards(){
    if(!Cards.IsValid()||P->MenuPage!=0||Detail>=0)return;Cards->ClearChildren();auto Grid=SNew(SUniformGridPanel).SlotPadding(FMargin(3,5));VisibleCount=0;
    for(int K=0;K<Zend::PlantCount;++K){if(!Query.IsEmpty()&&!Title(K).Contains(Query))continue;
        if(Category==TEXT("Favourites")&&!(P->Garden.Current.Favourites&(uint64_t(1)<<K)))continue;
        if(Category==TEXT("Recently planted")&&std::find(P->Garden.Current.Recent.begin(),P->Garden.Current.Recent.end(),K)==P->Garden.Current.Recent.end())continue;
        if(Category!=TEXT("All plants")&&Category!=TEXT("Favourites")&&Category!=TEXT("Recently planted")&&Category!=UTF8_TO_TCHAR(Zend::PlantCategories[K]))continue;
        Grid->AddSlot(VisibleCount%2,VisibleCount/2)[PlantCard(K)];++VisibleCount;
    }
    Cards->AddSlot()[Grid];if(!VisibleCount)Cards->AddSlot().Padding(8)[Text(TEXT("No matching plants. Try another search or collection."))];
}
void SStarterInterface::Rebuild(){
    LastPage=P->MenuPage;LastDay=P->Garden.Current.Day;LastCoins=P->Garden.Current.Coins;LastFavourites=P->Garden.Current.Favourites;
    auto Body=SNew(SVerticalBox);Page->SetContent(Body);Cards.Reset();
    if(P->MenuPage==0&&Detail<0){
        Body->AddSlot().AutoHeight().Padding(0,3)[SNew(SSearchBox).HintText(FText::FromString(TEXT("Search plants…"))).InitialText(FText::FromString(Query)).OnTextChanged_Lambda([this](const FText& T){Query=T.ToString();RebuildCards();})];
        Body->AddSlot().AutoHeight().Padding(0,5)[SNew(SComboBox<TSharedPtr<FString>>).OptionsSource(&Categories).OnGenerateWidget_Lambda([this](TSharedPtr<FString> C){return Text(*C,14,true);}).OnSelectionChanged_Lambda([this](TSharedPtr<FString> C,ESelectInfo::Type){if(C){Category=*C;RebuildCards();}})[SNew(STextBlock).Font(Font()).Text_Lambda([this](){return FText::FromString(Category);})]];
        Body->AddSlot().AutoHeight().Padding(0,4)[Button(TEXT("Stored living plants"),TEXT("tab5"))];Body->AddSlot().FillHeight(1)[SAssignNew(Cards,SScrollBox)];RebuildCards();return;
    }
    auto Scroll=SNew(SScrollBox);Body->AddSlot().FillHeight(1)[Scroll];auto Add=[&](TSharedRef<SWidget> W){Scroll->AddSlot().Padding(2,6)[W];};auto& G=P->Garden;auto& S=G.Current;
    if(P->MenuPage==0){const int K=Detail;const auto& R=Profiles[K];Add(Button(TEXT("‹ All seeds"),TEXT("back")));Add(Photo(FString::Printf(TEXT("UI_Plant%d"),K),300,220));Add(Text(Title(K),22));Add(Text(FString::Printf(TEXT("%s\n%s · %d growing mornings\nMature height %.0f cm · %d bed spaces\n\nWater before each morning for faster growth. Pruning relieves stress; gathering lets plants regrow.\n\nWildlife: %s"),UTF8_TO_TCHAR(Zend::PlantCategories[K]),Sites[R.Condition],R.Days,R.Height*100,1<<R.Layer,UTF8_TO_TCHAR(Zend::PlantWildlife[K]))));Add(Button(TEXT("Plant this seed"),FString::Printf(TEXT("seed%d"),K)));return;}
    if(P->MenuPage==1){Add(Text(TEXT("Decor & lighting"),20));const TCHAR* Keys[]={TEXT("pot"),TEXT("bench"),TEXT("bath"),TEXT("stone"),TEXT("bench"),TEXT("lantern")};auto Grid=SNew(SUniformGridPanel).SlotPadding(4);for(int I=0;I<ObjectCount;++I)Grid->AddSlot(I%2,I/2)[SNew(SVerticalBox)+SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[Photo(FString(TEXT("UI_"))+Keys[I],140,95)]+SVerticalBox::Slot().AutoHeight()[Button(FString::Printf(TEXT("%s\n%d petals"),UTF8_TO_TCHAR(Objects[I].Name),Objects[I].Price),FString::Printf(TEXT("buy%d"),I))]];Add(Grid);Add(Text(TEXT("Tool upgrades"),20));for(int I=0;I<5;++I)Add(Button(FString::Printf(TEXT("%s · %d/2 · %d petals"),UTF8_TO_TCHAR(UpgradeNames[I]),S.Upgrades[I],45+45*S.Upgrades[I]),FString::Printf(TEXT("upgrade%d"),I)));Add(Text(TEXT("First upgrade: day 3. Second: day 18.\nObjects cost petals when placed. Packing refunds their price.")));}
    else if(P->MenuPage==2){Add(Text(TEXT("Hazel's request"),20));Add(Photo(FString::Printf(TEXT("UI_Plant%d"),G.OrderKind()),300,120));Add(Text(FString::Printf(TEXT("%d %s · %d petals reward"),G.OrderCount(),*Title(G.OrderKind()),G.OrderReward())));Add(Button(TEXT("Deliver basket"),TEXT("deliver")));Add(Text(TEXT("Your basket"),20));bool Any=false;for(int K=0;K<Zend::PlantCount;++K)if(S.Basket[K]){Any=true;Add(Button(FString::Printf(TEXT("%s × %d\nSell spare +%d"),*Title(K),S.Basket[K],G.SaleValue(K)),FString::Printf(TEXT("sell%d"),K)));}if(!Any)Add(Text(TEXT("Gather mature plants with 5. Items for the current request are reserved when selling spares.")));}
    else if(P->MenuPage==3){Add(Text(TEXT("A first visit"),22));Add(Text(TEXT("Plant two cosmos in the sunny bed. Water, advance mornings, gather and deliver to Hazel.\n\nExplore 20 collection beds around the starter garden. Each new variety has three living examples at different growth stages.\n\nWASD / arrows: move\nMouse: look · Shift: sprint\nSpace: jump, then double jump\nCtrl: kneel · B: sit near a seat\n\n1–9 selects a tool. Click or hold to use it.\n[ / ] chooses seeds or pruning width. L changes target layer.\n\n6 moves a plant or object. Q / E rotates an object. Right mouse cancels.\n7 removes plants or packs objects. Stored potted plants remain alive.\n8 rakes paths. 9 shapes the earth practice patch; R lowers or raises.\nZ undoes your last action.\n\nG: next morning · T: torch\nF: prune an aimed maple bough\nH: hide interface · Tab: close menu\n\nThree cuts clear plants outside beds. Bed plants remain and recover. Wild plants can be gathered once per day.")));}
    else if(P->MenuPage==4){Add(Text(TEXT("Garden settings"),22));Add(Button(S.Wind?TEXT("Occasional wind: on"):TEXT("Occasional wind: off"),TEXT("wind")));Add(Button(S.ReducedMotion?TEXT("Reduced motion: on"):TEXT("Reduced motion: off"),TEXT("motion")));Add(Text(TEXT("Reduced motion stops wind and makes growth changes instant.")));Add(Button(S.Rain?TEXT("Weather: rain"):TEXT("Weather: clear"),TEXT("rain")));Add(Button(S.Dusk?TEXT("Time: dusk"):TEXT("Time: daylight"),TEXT("dusk")));Add(Text(FString::Printf(TEXT("Mouse sensitivity: %.2f"),S.Sensitivity)));Add(Button(TEXT("Slower"),TEXT("slower")));Add(Button(TEXT("Faster"),TEXT("faster")));Add(Button(TEXT("Save garden now"),TEXT("save")));Add(Button(TEXT("Restore previous save"),TEXT("backup")));Add(Text(P->ProtectSave?TEXT("Unreadable save protected. Restore a valid backup."):TEXT("Your garden saves automatically. Restoring a backup retains the replaced file.")));}
    else {Add(Text(TEXT("Stored living plants"),22));if(S.Stored.empty())Add(Text(TEXT("Pack a planted pot to keep its living plant here.")));for(int I=0;I<int(S.Stored.size());++I)Add(Button(Title(S.Stored[I].Kind),FString::Printf(TEXT("stored%d"),I)));Add(Button(TEXT("‹ Seeds"),TEXT("tab0")));}
}
void SStarterInterface::Tick(const FGeometry& G,double T,float D){SCompoundWidget::Tick(G,T,D);if(P->Menu&&(LastPage!=P->MenuPage||!WasMenu||LastDay!=P->Garden.Current.Day||LastCoins!=P->Garden.Current.Coins||LastFavourites!=P->Garden.Current.Favourites))Rebuild();WasMenu=P->Menu;}
FReply SStarterInterface::OnPreviewKeyDown(const FGeometry&,const FKeyEvent& E){if(P->Menu&&(E.GetKey()==EKeys::Tab||E.GetKey()==EKeys::Escape)){P->OpenMenu();return FReply::Handled();}return FReply::Unhandled();}
