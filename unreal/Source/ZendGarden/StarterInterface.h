#pragma once
#include "Widgets/SCompoundWidget.h"
#include "UObject/StrongObjectPtr.h"
class AStarterCharacter;class UTexture2D;class SVerticalBox;class SScrollBox;class SBox;
// Live journal and three levels of field HUD detail.
class SStarterInterface : public SCompoundWidget {
public:
    SLATE_BEGIN_ARGS(SStarterInterface) {} SLATE_ARGUMENT(AStarterCharacter*,Player) SLATE_END_ARGS()
    void Construct(const FArguments& Args);
    virtual void Tick(const FGeometry&,double,float) override;
    virtual FReply OnPreviewKeyDown(const FGeometry&,const FKeyEvent&) override;
    void Filter(const FString& Text,const FString& Category=TEXT("All plants"));
    FReply Activate(const FString& A){return Act(A);}
    int VisiblePlants() const {return VisibleCount;}
private:
    AStarterCharacter* P=nullptr;
    TMap<FString,TSharedPtr<FSlateBrush>> Brushes;
    TArray<TStrongObjectPtr<UTexture2D>> Textures;
    TArray<TSharedPtr<FString>> Categories;
    TSharedPtr<SVerticalBox> Sidebar;
    TSharedPtr<SBox> Page;
    TSharedPtr<SScrollBox> Cards;
    FString Query,Category=TEXT("All plants");
    int LastPage=-1,VisibleCount=0,Detail=-1,LastDay=-1,LastCoins=-1;
    uint64 LastFavourites=0,LastUpper=0,LastThird=0,LastFourth=0,LastFifth=0;
    int Style=0,Destination=-1;
    FSlateBrush Panel,Paper;
    bool WasMenu=false;
    FButtonStyle Buttons;
    const FSlateBrush* Brush(const FString&,bool Box=false);
    FSlateFontInfo Font(int Size=14) const;
    TSharedRef<SWidget> Text(const FString&,int Size=14,bool Dark=false);
    TSharedRef<SWidget> Button(const FString&,const FString&,bool Selected=false);
    TSharedRef<SWidget> Photo(const FString&,float W,float H);
    FReply Act(FString);
    void Rebuild();void RebuildCards();
    TSharedRef<SWidget> PlantCard(int);
};
