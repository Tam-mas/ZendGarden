#pragma once
#include "GardenState.h"
#include "StarterCatalogue.h"
#include "GroveShoots.h"
#include "GardenGround.h"
#include "InterfaceCatalogue.h"
#include <string_view>
#include <string>
namespace Zend::Starter {
inline bool Finite(float V) { return std::isfinite(V); }
inline bool Inside(float X,float Y,float A,float B,float C,float D) { return X>=A && X<=B && Y>=C && Y<=D; }
struct ExhibitBed { float X,Y,Width,Depth; };
inline constexpr int NewSpeciesStart=25,InnerCount=20,ExhibitCount=VarietyCount;
inline constexpr float HalfWidth=5200,HalfDepth=6200;
inline constexpr int GroveStart=225,GroveForm=2*PlantCount;
static_assert(VarietyCount-GroveStart==std::size(GroveKeys));
inline constexpr int ObjectLimit=160;
inline int ExhibitKind(int I) {
    if(I>=PlantCount)return I;
    if(I<InnerCount)return I+NewSpeciesStart;
    // Ten varieties per row and an older companion at each end of the walk.
    const int N=I-InnerCount;
    if(N<66){
        constexpr int Rows[]={45,55,105,65,75,85};
        return N%11==10?N/11:Rows[N/11]+N%11;
    }
    if(N<76)return 115+N-66;
    if(N<87)return 6+N-76;
    if(N<97)return 95+N-87;
    return 17+N-97;
}
inline const char* District(float X,float Y) {
    if(Y < -4400)return "Cedar Walk";
    if(Y > 4400)return "Palm Walk";
    if(Y < -1800)return "Sunrise Terrace";
    if(Y > 1800)return "The Beginning";
    if(X < -2120)return "Fern Hollow";
    if(X > 2120)return "Willow Water";
    return "Home Garden";
}
inline bool AcrossBed(int I){return I<10||I>=InnerCount;}
// Space the 17 tall additions across the two northern rows, away from
// the original orchard. Keep bed numbers and save IDs independent of position.
inline int TerraceSlot(int I){
    static constexpr auto Slots=[](){
        std::array<int,VarietyCount-PlantCount> Table{};
        for(int N=0;N<VarietyCount-PlantCount;++N)Table[N]=N;
        for(int Tree=0;Tree<17;++Tree){
            const int From=50+Tree+(Tree>=15?1:0);
            const int To=Tree<9?Tree*3:26+(Tree-9)*3;
            Table[From]=To;
            Table[To]=From;
        }
        // Four rows, each with nine trees at 9.4 m spacing. Narrower
        // understory beds occupy the spaces in between and the two ends.
        int Tall=0,Low=0;
        for(int K=GroveStart;K<VarietyCount;++K){
            const bool Tree=Profiles[K].Layer==3;
            while(Low%21>=2&&Low%21<=18&&(Low%21)%2==0)++Low;
            const int Cell=Tree?(Tall/9)*21+2+2*(Tall%9):Low++;
            if(Tree)++Tall;
            Table[K-PlantCount]=GroveStart-PlantCount+Cell;
        }
        return Table;
    }();
    return Slots[I-PlantCount];
}
inline int FaceSide(int I){
    if(I>=GroveStart){const int Row=(TerraceSlot(I)-100)/21;return (Row==0||Row==3)?-1:1;}
    if(I>=PlantCount)return TerraceSlot(I)<50?1:-1;
    if(I<InnerCount)return I<5||I>=15?-1:1;
    if(I<86)return I<53?1:-1;
    return (I<107?(I-86)%7:(I-107)%6)<3?1:-1;
}
inline ExhibitBed Exhibit(int I) {
    if(I>=GroveStart){
        const int J=TerraceSlot(I)-100,Row=J/21;
        const bool Tree=Profiles[I].Layer==3;
        return {470.f*(J%21-10),(Row<2?-1.f:1.f)*(4780+Row%2*930),Tree?422.f:316.f,Tree?285.f:196.f};
    }
    if(I>=PlantCount){
        // Leave the cross walks open and give trees more clearance at the sign.
        const int J=TerraceSlot(I), Col=J%25-12;
        const float X=Col==0?0.f:(Col<0?-1.f:1.f)*(std::abs(Col)*318.f+(std::abs(Col)>6?130:0));
        return {X,(J<50?-1:1)*(2540.f+(J/25%2)*700.f),288,Profiles[I].Layer==3?212.f:156.f};
    }
    if(I>=InnerCount){
        const auto& ProfileInfo=Profiles[ExhibitKind(I)];
        const float Width=ProfileInfo.Crown<=38?260.f:ProfileInfo.Crown<=80?410.f:620.f;
        const float Depth=Width==260?180.f:Width==410?260.f:330.f;
        int N=I-InnerCount;
        if(N<66)return {-4000.f+(N%11)*800.f,(N<33?-1:1)*(2190.f+(N%33)/11*700.f),Width,Depth};
        N-=66;
        const bool West=N<21;
        if(!West)N-=21;
        const int Rows=West?7:6;
        const int Slot=N%Rows;
        return {(West?-1:1)*(2550.f+N/Rows*800.f),-1500.f+(Slot+int(!West&&Slot>=3))*500.f,Width,Depth};
    }
    if(I<10)return {-1600.f+(I%5)*800.f,I<5?1250.f:-1250.f,620,330};
    return {I<15?-1630.f:1630.f,-800.f+(I%5)*400.f,310,330};
}
inline ExhibitBed Bed(int I) {
    constexpr ExhibitBed Original[]={{-445,-390,410,260},{-445,-90,410,140},{110,-610,380,180}};
    return I<3?Original[I]:Exhibit(I-3);
}
// Build a conservative grid once. A lawn rebuild makes tens of thousands
// of queries. Include the full 4 m clearance envelope as well as each bed.
struct BedGrid {
    static constexpr int Columns=27,Rows=32;
    std::array<std::vector<int>,Columns*Rows> Cells,Roots;
    std::array<ExhibitBed,ExhibitCount+3> Bounds;
    static int Col(float X){return int(std::clamp((X+HalfWidth)/400.f,0.f,float(Columns-1)));}
    static int Row(float Y){return int(std::clamp((Y+HalfDepth)/400.f,0.f,float(Rows-1)));}
    BedGrid(){
        for(int I=0;I<ExhibitCount+3;++I){
            const auto B=Bounds[I]=Bed(I);
            for(int Y=Row(B.Y-B.Depth/2);Y<=Row(B.Y+B.Depth/2);++Y)
                for(int X=Col(B.X-B.Width/2);X<=Col(B.X+B.Width/2);++X)
                    Roots[Y*Columns+X].push_back(I);
            for(int Y=Row(B.Y-B.Depth/2-400);Y<=Row(B.Y+B.Depth/2+400);++Y)
                for(int X=Col(B.X-B.Width/2-400);X<=Col(B.X+B.Width/2+400);++X)
                    Cells[Y*Columns+X].push_back(I);
        }
    }
};
inline const BedGrid& GardenGrid(){
    static const BedGrid Index;
    return Index;
}
inline int CellAt(float X,float Y){return BedGrid::Row(Y)*BedGrid::Columns+BedGrid::Col(X);}
inline const std::vector<int>& NearbyBeds(float X,float Y){
    static const std::vector<int> Empty;
    if(!Finite(X)||!Finite(Y))return Empty;
    return GardenGrid().Cells[CellAt(X,Y)];
}
inline int BedIndex(float X,float Y) {
    if(!Finite(X)||!Finite(Y))return -1;
    const auto& Index=GardenGrid();
    for(int I:Index.Roots[CellAt(X,Y)]){const auto& B=Index.Bounds[I];if(std::abs(X-B.X)<=B.Width/2&&std::abs(Y-B.Y)<=B.Depth/2)return I;}
    return -1;
}
inline float BoxGap(float X,float Y,float CX,float CY,float RX,float RY) {
    return std::hypot(std::max(0.f,std::abs(X-CX)-RX),std::max(0.f,std::abs(Y-CY)-RY));
}
// Distance from either side of the timber, and from the sign board above it.
struct Clearance { float Rail=10000,Sign=10000; };
inline Clearance BedGap(float X,float Y) {
    Clearance Gap;
    for(int I:NearbyBeds(X,Y)){
        const auto& B=GardenGrid().Bounds[I];const float U=X-B.X,V=Y-B.Y;
        const float A=std::abs(U)-B.Width/2,D=std::abs(V)-B.Depth/2;
        if(A>400||D>400)continue;
        const float Edge=std::max(A,D);
        Gap.Rail=std::min(Gap.Rail,Edge<=0?-Edge:std::max(0.f,Edge-7));
        float Sign;
        if(I<3)Sign=BoxGap(U,V,-B.Width/2-2,0,2,42.5f);
        else if(AcrossBed(I-3))Sign=BoxGap(U,V,0,FaceSide(I-3)*(B.Depth/2+7),110,2);
        else Sign=BoxGap(U,V,(I<18?1:-1)*(B.Width/2+7),0,2,110);
        Gap.Sign=std::min(Gap.Sign,Sign);
    }
    return Gap;
}
inline bool SolidCrop(int K) { return Profiles[K].GodotID==49; } // pumpkin
inline float WindRoom(int K) { return SolidCrop(K)?0.f:20.f; }
// Use the lower crown for placement. A tree can spread over a fence or seat.
inline float Crown(int K) { return Profiles[K].Clearance+WindRoom(K); }
inline int Habitat(float X,float Y) { const int B=BedIndex(X,Y);return B>=3?std::max(1,Profiles[ExhibitKind(B-3)].Condition):B==1?2:B==2?3:1; }
inline int TerrainCell(float X,float Y) {
    if (!Inside(X,Y,450,749.99f,-600,-300.01f)) return -1;
    return int((X-450)/75)+4*int((Y+600)/75);
}
inline constexpr std::array<std::array<float,2>,2> FixedLamps={{{-265,246},{163,78}}};
inline bool StaticClear(float X,float Y,float Margin=0,bool Home=false) {
    for (float DX:{-Margin,0.f,Margin}) for(float DY:{-Margin,0.f,Margin}) {
        const float A=X+DX,B=Y+DY;
        if(Inside(A,B,4800,4900,530,770)||Inside(A,B,4800,4900,1330,1570))return false;
        for(const auto& Lamp:FixedLamps)if(Distance2(A,B,Lamp[0],Lamp[1])<25*25)return false;
        if (std::abs(A)>HalfWidth-45 || std::abs(B)>HalfDepth-45 || !Zend::Open(A,B,HalfDepth-45) || Inside(A,B,-850,-680,-735,-485) || (!Home&&Inside(A,B,-830,-100,550,820))) return false;
    }
    return true;
}
// Decorative borders yield to the playable beds, approach routes and practice fixtures.
inline bool WorkArea(float X,float Y) {
    const int Bed=BedIndex(X,Y);if(Bed>=3)return true;
    return Inside(X,Y,-710,-180,-580,40) || Inside(X,Y,-140,360,-760,-460)
        || Inside(X,Y,390,810,-660,-240) || Inside(X,Y,-900,-650,-780,450)
        || Inside(X,Y,-900,-70,500,870) || Inside(X,Y,-590,-250,330,470)
        || Inside(X,Y,350,850,250,500);
}
struct Plant { int UID=0,Kind=0,Container=0; float X=0,Y=0,Age=0,Water=0,Stress=0,Pruned=0; int Cuts=0,LastGather=0; bool Wild=false; unsigned Trim=0; std::array<uint8_t,28> Stops{}; };
// Each 24-bit word survives the single precision instance buffer exactly.
inline unsigned PackedStops(const Plant& P,int Group){
    unsigned Bits=0;
    for(int J=0;J<3&&3*Group+J<28;++J)Bits|=unsigned(P.Stops[3*Group+J])<<(8*J);
    return Bits;
}
// The terrace accessions retain their parent shoot indices in old saves.
// Depth reshapes the plan view. Rise bows the canes across their span.
// Orchard skin length is measured downwards from the fruit attachment.
struct Habit { float Depth=1, Rise=0, Length=0; };
inline Habit GrowthHabit(int K){
    if(K<PlantCount||K>=GroveStart)return {};
    const int ID=Profiles[K].GodotID;
    // Compact rosettes and fungi have low profiles. Upright spikes,
    // arching grasses and spreading shrubs carry a larger range of habits.
    const float Range=Profiles[K].Layer==0?.055f:Profiles[K].Layer==3?.098f:.17f;
    Habit H{.73f+.026f*((ID*17)%11), Range*((ID*7)%13-6)/6.f,0};
    switch(ID){
        case 84: H={.91f,-.082f,.6f};break;  // peach
        case 85: H={.77f,.071f,1.1f};break;  // plum
        case 86: H={.87f,.025f,-1.1f};break;
        case 87: H={.95f,-.031f,-.55f};break;
        case 88: H={.88f,.052f,-.93f};break;
        case 89: H={.81f,-.08f,-1.62f};break;
        case 90: H={.96f,.086f,-.66f};break;
        case 91: H={.75f,-.063f,1.24f};break;
        case 227: H={.91f,.072f,-2.38f};break;
        case 228: H={.86f,-.071f,-.78f};break;
        case 233: H={.93f,-.056f,1.05f};break;
        case 234: H={.87f,-.088f,1.6f};break;
        case 235: H={.72f,.076f,-1.74f};break;
        case 236: H={.91f,.093f,-1.18f};break;
    }
    return H;
}
inline int PlantForm(const Plant& P) { const int Source=Looks[P.Kind].Parent;return Source+(Source<PlantCount&&SecondCrown[Source]&&P.UID%2==0?PlantCount:0); }
inline int ShootCount(const Plant& P) {
    const int I=PlantForm(P);
    return I<GroveForm?ShootOffset[I+1]-ShootOffset[I]:GroveOffset[I-GroveForm+1]-GroveOffset[I-GroveForm];
}
inline const Shoot& BranchLine(const Plant& P,int J){
    const int I=PlantForm(P);
    return I<GroveForm?Shoots[ShootOffset[I]+J]:GroveAxes[GroveOffset[I-GroveForm]+J];
}
inline unsigned ShootMask(const Plant& P) { return (1u<<ShootCount(P))-1; }
struct Object {
    int UID=0,Kind=0,Price=0;
    float X=0,Y=0,Yaw=0;
    bool operator==(const Object&) const = default;
};
struct Patch { float X=0,Y=0,Radius=65; int Until=1; };
struct Path { float X=0,Y=0,Width=110; };
struct ObjectSpec { const char* Name; const char* Mesh; int Price; float X,Y,Height; bool Container; };
inline constexpr ObjectSpec Objects[]={
    {"Terracotta pot","TerracottaPot",25,25,25,43,true},
    {"Garden chair","CedarChair",45,32,32,97,false},
    {"Birdbath","Bath",40,50,50,100,false},
    {"Slate paving","PaverPanel",3,61,61,6,false},
    {"Garden bench","Bench",45,32,102,100,false},
    {"Garden lantern","Lamp",55,20,20,100,false},
    {"Bee hive","KitHive",50,42,39,98,false},
    {"Bird feeder","KitBirdFeeder",32,47,47,171,false},
    {"Rain barrel","KitRainBarrel",38,46,42,108,false},
    {"Compost bays","KitCompostBays",65,61,170,111,false},
    {"Insect hotel","KitInsectHotel",42,28,58,188,false},
    {"Mulch bin","KitMulchBin",30,44,52,88,false},
    {"Trellis screen","KitTrellisScreen",35,16,127,196,false},
    {"Worm farm","KitWormFarm",25,41,47,89,false},
    {"Stone fountain","KitFountain",75,93,93,104,false},
    {"Lily pond","PondBank",78,192,194,40,false},
#include "ExtraObjects.inl"
};
inline constexpr int ObjectCount=sizeof(Objects)/sizeof(Objects[0]);
inline constexpr const char* UpgradeNames[]={"Watering can","Shears","Trowel","Rake","Gather reach"};
struct Welcome {
    bool Hints=true,Picked=false,Shared=false,MadeBed=false,Filled=false,Shaped=false,Decorated=false;
    int Flower=0,Kind=-1;
};
struct State {
    bool Home=false;
    Welcome Walk;
    GroundPlan Ground;
    int Day=1,Coins=80,NextUID=1,Orders=0,RakePetals=0;
    unsigned Cut=0;
    uint64_t Favourites=0,UpperFavourites=0,ThirdFavourites=0,FourthFavourites=0,FifthFavourites=0;
    bool Arboretum=false,Terraces=false,Bare=false,ThirdPerson=false;
    bool Favourite(unsigned K) const {return K<VarietyCount && ((K<64?Favourites:K<128?UpperFavourites:K<192?ThirdFavourites:K<256?FourthFavourites:FifthFavourites)>>(K%64)&1);}
    void ToggleFavourite(unsigned K){if(K<VarietyCount)(K<64?Favourites:K<128?UpperFavourites:K<192?ThirdFavourites:K<256?FourthFavourites:FifthFavourites)^=uint64_t(1)<<(K%64);}
    bool HomeInstalled=false;
    std::array<int,5> Recent{{-1,-1,-1,-1,-1}};
    bool Wind=true,ExhibitionInstalled=false;
    bool Rain=false,Dusk=false,ReducedMotion=false;
    float Sensitivity=.145f;
    float PlayerX=-750,PlayerY=-150,ViewYaw=0,ViewPitch=-15;
    std::array<int,5> Upgrades{};
    std::array<int,VarietyCount> Basket{};
    std::array<int,16> Terrain{};
    std::vector<Plant> Plants,Stored;
    std::vector<Object> Props;
    std::vector<Patch> Wet;
    std::vector<Path> Paths;
};
inline float Fraction(const Plant& P) { return std::clamp(P.Age/Profiles[P.Kind].Days,0.f,1.f); }
inline float ExtentX(const Object& O) { const float A=O.Yaw*3.14159265f/180; return std::abs(std::cos(A))*Objects[O.Kind].X+std::abs(std::sin(A))*Objects[O.Kind].Y; }
inline float ExtentY(const Object& O) { const float A=O.Yaw*3.14159265f/180; return std::abs(std::sin(A))*Objects[O.Kind].X+std::abs(std::cos(A))*Objects[O.Kind].Y; }
inline bool Covers(const Object& O,float X,float Y,float Pad=0) { return std::abs(X-O.X)<ExtentX(O)+Pad && std::abs(Y-O.Y)<ExtentY(O)+Pad; }
struct Garden {
    State Current;
    std::vector<State> History;
    std::string Error;
    static constexpr int Capacity=1570;
    bool Fail(const char* Why) { Error=Why; return false; }
    void Before(bool First=true) { Error.clear(); if (!First) return; if(History.size()==32)History.erase(History.begin()); History.push_back(Current); }
    bool Undo() { if(History.empty())return Fail("Nothing to undo"); auto& Restore=History.back();
        Restore.Walk.Hints=Current.Walk.Hints;Restore.Bare=Current.Bare;Restore.ThirdPerson=Current.ThirdPerson;
        Current=std::move(Restore);History.pop_back();Error.clear();return true; }
    int Season() const { return ((Current.Day-1)/12)%4; }
    bool ClearSite(float X,float Y,float Margin=0) const {return StaticClear(X,Y,Margin,Current.Home);}
    int FixedBed(float X,float Y) const {return Current.Home?-1:BedIndex(X,Y);}
    bool Cultivated(float X,float Y) const {return FixedBed(X,Y)>=0||Current.Ground.At(X,Y)==GroundPlan::Soil;}
    float Height(float X,float Y) const {
        if(Current.Ground.At(X,Y))return 1.6f;
        if(Current.Home)return 0;
        const int C=TerrainCell(X,Y);return C>=0 ? float(Current.Terrain[C]) : BedIndex(X,Y)>=0 ? 2.f : 0.f; }
    int ObjectIndex(int UID) const { for(int I=0;I<int(Current.Props.size());++I)if(Current.Props[I].UID==UID)return I;return -1; }
    int PlantIndex(int UID) const { for(int I=0;I<int(Current.Plants.size());++I)if(Current.Plants[I].UID==UID)return I;return -1; }
    int ObjectAt(float X,float Y) const { for(int I=int(Current.Props.size())-1;I>=0;--I)if(Covers(Current.Props[I],X,Y,5))return I;return -1; }
    int Nearest(float X,float Y,int Layer=-1,float Radius=46) const {
        int Found=-1;float D=Radius*Radius;
        for(int I=0;I<int(Current.Plants.size());++I) { const auto& P=Current.Plants[I];if(P.Wild && P.Cuts>=3)continue;
            if(Layer>=0 && Profiles[P.Kind].Layer!=Layer)continue;
            const float V=Distance2(X,Y,P.X,P.Y);if(V<D){D=V;Found=I;}}
        return Found;
    }
    bool FixedPath(float X,float Y,float Margin=0) const {
        const float A=std::abs(X),B=std::abs(Y);
        if(!Current.Home){
            for(float Lane:{1800.f,3940.f,5245.f})if(std::abs(B-Lane)<55+Margin&&A<(Lane>4400?5000:4550)+Margin)return true;
            if(std::abs(A-2115)<55+Margin&&B>=3940-Margin&&B<5245+Margin)return true;
            for(float Lane:{2120.f,4550.f,2950.f,3750.f})if(std::abs(A-Lane)<55+Margin&&B<(Lane==2120||Lane==4550?3940:1800)+Margin)return true;
        }
        if((std::abs(std::abs(X)-1200)<48+Margin&&std::abs(Y)<1048+Margin)||(std::abs(std::abs(Y)-1000)<48+Margin&&std::abs(X)<1248+Margin))return true;
        if(std::abs(Y-(127+92*std::sin(X*.0043f+.64f)))<58+Margin)return true;
        for(const auto& P:Current.Paths)if(std::abs(X-P.X)<P.Width/2+Margin && std::abs(Y-P.Y)<P.Width/2+Margin)return true;
        return false;
    }
    bool OnPath(float X,float Y,float Margin=0) const {
        return FixedPath(X,Y,Margin)||Current.Ground.At(X,Y)==GroundPlan::Gravel;
    }
    // Existing plots may predate clearance checks. Keep the saved roots
    // and care state intact, fitting the spread to the available space.
    float Fit(int K,float X,float Y,int Container,int Ignore,const std::vector<Plant>* Solids=nullptr) const {
        const Profile& Spec=Profiles[K];const float Wind=WindRoom(K);
        const auto Gap=Current.Home?Clearance{}:BedGap(X,Y);
        float Limit=std::min((Gap.Rail-Wind*.32f)/Spec.Base,(Gap.Sign-Wind)/Spec.Sign);
        if(Container)Limit=std::min(Limit,20.f/Spec.Base);
        for(const auto& O:Current.Props)if(O.UID!=Container){
            const float D=BoxGap(X,Y,O.X,O.Y,ExtentX(O),ExtentY(O));
            Limit=std::min(Limit,(D-Wind)/Spec.Clearance);
        }
        for(const auto& P:Solids&&!SolidCrop(K)?*Solids:Current.Plants)if(P.UID!=Ignore&&!(P.Wild&&P.Cuts>=3)&&(SolidCrop(K)||SolidCrop(P.Kind))){
            const float Space=std::sqrt(Distance2(X,Y,P.X,P.Y))-Wind-WindRoom(P.Kind);
            Limit=std::min(Limit,Space/(Spec.Clearance+Profiles[P.Kind].Clearance));
        }
        return std::clamp(Limit,.05f,1.f);
    }
    bool CanPlant(int Kind,float X,float Y,int Container=0,int Ignore=0) {
        if(Kind<0 || Kind>=VarietyCount || !Finite(X) || !Finite(Y))return Fail("Choose valid seeds and soil");
        if(Current.Plants.size()>=Capacity && !Ignore)return Fail("The starter garden is full");
        if(Container) {
            const int I=ObjectIndex(Container);
            if(I<0 || !Objects[Current.Props[I].Kind].Container)return Fail("Choose a planting pot");
            if(Profiles[Kind].Layer>1 || Profiles[Kind].Height>.95f || SolidCrop(Kind))return Fail("This pot needs a compact plant under 95 cm");
            for(const auto& P:Current.Plants)if(P.UID!=Ignore && P.Container==Container)return Fail("This pot is occupied");
            const auto& Pot=Current.Props[I];
            if(Fit(Kind,Pot.X,Pot.Y,Container,Ignore)<std::min(1.f,20.f/Profiles[Kind].Base))return Fail("Move the pot clear of signs and other plants first");
            return true;
        }
        if(!ClearSite(X,Y,12) || OnPath(X,Y,12))return Fail("Choose soil away from paths, water and structures");
        if(Fit(Kind,X,Y,0,Ignore)<1.f)return Fail("Leave room to grow beside rails, signs, pumpkins and furniture");
        if(!ClearSite(X,Y,std::min(Crown(Kind),Profiles[Kind].Sign*2.f+WindRoom(Kind))))return Fail("Leave room for the mature plant beside structures");
        int Used=0;const int Bed=FixedBed(X,Y);
        for(const auto& P:Current.Plants)if(P.UID!=Ignore && !P.Container && !(P.Wild && P.Cuts>=3)) {
            if(Profiles[P.Kind].Layer==Profiles[Kind].Layer && Distance2(X,Y,P.X,P.Y)<(Profiles[Kind].Layer==3?115*115:24*24))return Fail("That planting layer is occupied");
            if(Bed>=0 && BedIndex(P.X,P.Y)==Bed)Used+=1<<Profiles[P.Kind].Layer;
        }
        if(Bed>=0 && Used+(1<<Profiles[Kind].Layer)>48)return Fail("This bed has reached its planting capacity");
        return true;
    }
    bool PlantAt(int Kind,float X,float Y,int Container=0,bool First=true) {
        if(!CanPlant(Kind,X,Y,Container))return false;
        if(Container){const auto& O=Current.Props[ObjectIndex(Container)];X=O.X;Y=O.Y;}
        Before(First);Plant P;P.UID=Current.NextUID++;P.Kind=Kind;P.X=X;P.Y=Y;P.Container=Container;
        Current.Plants.push_back(P);
        auto& W=Current.Walk;
        if(W.MadeBed&&!Container&&Cultivated(X,Y))W.Filled=true;
        if(Current.Home&&!W.Shared&&!W.Picked&&!W.Flower&&std::string_view(PlantCategories[Kind])=="Flowers"){
            W.Flower=P.UID;W.Kind=Kind;
        }
        std::array<int,5> Recent{{Kind,-1,-1,-1,-1}};int N=1;for(int K:Current.Recent)if(K>=0&&K!=Kind&&N<5)Recent[N++]=K;Current.Recent=Recent;
        return true;
    }
    bool Water(float X,float Y,bool First=true) {
        if(!Finite(X)||!Finite(Y)||!ClearSite(X,Y))return Fail("Aim at reachable soil or a pot");
        const float Radius=65+Current.Upgrades[0]*125,Amount=2+Current.Upgrades[0]*1.5f;
        bool Changed=false;int PatchIndex=-1;
        for(int I=0;I<int(Current.Wet.size());++I)if(Distance2(X,Y,Current.Wet[I].X,Current.Wet[I].Y)<20*20){PatchIndex=I;break;}
        for(const auto& P:Current.Plants)if(!P.Wild && Distance2(X,Y,P.X,P.Y)<=Radius*Radius && P.Water<Amount)Changed=true;
        if(PatchIndex<0 || Current.Wet[PatchIndex].Until!=Current.Day+1 || Current.Wet[PatchIndex].Radius!=Radius)Changed=true;
        if(!Changed)return false;
        Before(First);
        for(auto& P:Current.Plants)if(!P.Wild && Distance2(X,Y,P.X,P.Y)<=Radius*Radius)P.Water=Amount;
        if(PatchIndex>=0)Current.Wet[PatchIndex]={X,Y,Radius,Current.Day+1};
        else { if(Current.Wet.size()>=256)Current.Wet.erase(Current.Wet.begin()); Current.Wet.push_back({X,Y,Radius,Current.Day+1}); }
        return true;
    }
    int Site(float X,float Y) const {
        if(!Current.Home)return Habitat(X,Y);
        for(const auto& O:Current.Props)if(O.Kind==15&&Covers(O,X,Y,150))return 3;
        return Distance2(X,Y,-35,375)<300*300||Distance2(X,Y,115,-390)<260*260?2:1;
    }
    float Conditions(const Plant& P) const {
        const auto& R=Profiles[P.Kind];if(!(R.Seasons&(1<<Season())))return 0;
        return R.Condition==0 || R.Condition==Site(P.X,P.Y) ? 1.f : .6f;
    }
    bool Boosted(const Plant& P) const { for(const auto& W:Current.Wet)if(W.Until>Current.Day && Distance2(P.X,P.Y,W.X,W.Y)<=W.Radius*W.Radius)return true;return false; }
    void Morning() {
        if(Current.Day>=1000000)return;
        Before();
        for(auto& P:Current.Plants)if(!P.Wild) {
            const float Rate=Conditions(P);
            P.Age=std::min(float(Profiles[P.Kind].Days),P.Age+(P.Water>0?1.f:.4f)*(1-P.Stress*.35f)*Rate*(Boosted(P)?1.2f:1.f));
            if(Current.Home&&Current.Walk.Flower==P.UID&&!Current.Walk.Picked&&P.Water>0)
                P.Age=float(Profiles[P.Kind].Days);
            P.Water=std::max(0.f,P.Water-1);P.Stress=std::min(1.f,P.Stress+.13f);
            P.Pruned=std::max(0.f,P.Pruned-.25f*Rate);P.Cuts=std::max(0,P.Cuts-1);
        }
        ++Current.Day;Current.RakePetals=0;Current.Dusk=false;
        Current.Wet.erase(std::remove_if(Current.Wet.begin(),Current.Wet.end(),[&](const Patch& W){return W.Until<=Current.Day;}),Current.Wet.end());
    }
    bool Ready(const Plant& P) const { return P.Wild ? P.Cuts<3 && P.LastGather!=Current.Day : P.Age>=Profiles[P.Kind].Days; }
    void Collect(Plant& P) {
        if(Current.Home&&P.UID==Current.Walk.Flower&&!Current.Walk.Shared)Current.Walk.Picked=true;
        ++Current.Basket[P.Kind];if(P.Wild)P.LastGather=Current.Day;else P.Age=std::max(.5f,P.Age-1.5f);
    }
    bool Gather(float X,float Y,bool First=true) {
        if(!Finite(X)||!Finite(Y))return false;
        const float Half=(130+80*Current.Upgrades[4])*.5f;bool Any=false;
        for(auto& P:Current.Plants)if(std::abs(P.X-X)<=Half && std::abs(P.Y-Y)<=Half && Ready(P)) {
            if(!Any) { Before(First); }
            Collect(P);Any=true;
        }
        if(!Any)Error="No mature plants in the gathering square";
        return Any;
    }
    bool CanShape(const Plant& P) const {
        return ShootCount(P)>0 && (P.Wild ? P.Cuts<3 : Ready(P));
    }
    bool Snip(int UID,int Index,int Keep=0) {
        const int I=PlantIndex(UID);
        if(I<0)return Fail("Aim at a mature shoot");
        auto& P=Current.Plants[I];
        if(!CanShape(P)||Index<0||Index>=ShootCount(P))return Fail("Choose a mature shoot, leaf or cluster");
        const unsigned Bit=1u<<Index;
        if(P.Trim&Bit)return Fail("This shoot is already cut");
        if(Keep<0||Keep>254||(P.Stops[Index]&&Keep>=P.Stops[Index]))return Fail("Cut below the last snip");
        if(!Keep&&(P.Trim|Bit)==ShootMask(P))return Fail("Leave one growing shoot");
        Before();
        if(Current.Home)Current.Walk.Shaped=true;
        P.Stops[Index]=uint8_t(Keep);
        if(!Keep)P.Trim|=Bit;
        P.Stress=std::max(0.f,P.Stress-.12f);
        return true;
    }
    float PruneMax() const { return 130*std::pow(1.1f,Current.Upgrades[1]); }
    bool Prune(float X,float Y,float Width,bool First=true) {
        if(!Finite(X)||!Finite(Y)||!Finite(Width))return false;
        Width=std::clamp(Width,40.f,PruneMax());bool Any=false;
        for(auto& P:Current.Plants)if(std::abs(P.X-X)<=Width*.5f && std::abs(P.Y-Y)<=Width*.5f && !(P.Wild && P.Cuts>=3)) {
            if(!Any) { Before(First); }
            Any=true;if(Ready(P))Collect(P);
            if(P.Wild)++P.Cuts;
            else {P.Stress=std::max(0.f,P.Stress-(.55f+Current.Upgrades[1]*.25f));P.Pruned=1;
                if(!P.Container && !Cultivated(P.X,P.Y) && !Cultivated(X,Y))++P.Cuts;}
        }
        for(const auto& P:Current.Plants)if(!P.Wild&&P.Cuts>=3)ForgetFlower(P.UID);
        Current.Plants.erase(std::remove_if(Current.Plants.begin(),Current.Plants.end(),[](const Plant& P){return !P.Wild && P.Cuts>=3;}),Current.Plants.end());
        if(!Any) { Error="Aim the pruning square at a plant"; }
        return Any;
    }
    bool MovePlant(int UID,float X,float Y,int Container=0) {
        const int I=PlantIndex(UID);if(I<0 || Current.Plants[I].Wild)return Fail("Choose a plant you planted");
        if(!CanPlant(Current.Plants[I].Kind,X,Y,Container,UID))return false;
        if(Container){const auto& O=Current.Props[ObjectIndex(Container)];X=O.X;Y=O.Y;}
        if(Distance2(X,Y,Current.Plants[I].X,Current.Plants[I].Y)<1 && Container==Current.Plants[I].Container)return false;
        Before();Current.Plants[I].X=X;Current.Plants[I].Y=Y;Current.Plants[I].Container=Container;return true;
    }
    bool Lift(int UID) { const int I=PlantIndex(UID);if(I<0 || Current.Plants[I].Wild)return Fail("Use pruning to clear wild plants");Before();ForgetFlower(UID);Current.Plants.erase(Current.Plants.begin()+I);return true; }
    bool CanObject(int Kind,float X,float Y,float Yaw,int Ignore=0,float PlayerX=99999,float PlayerY=99999) {
        if(Kind<0 || Kind>=ObjectCount || !Finite(X)||!Finite(Y)||!Finite(Yaw)||Yaw<0||Yaw>=360)return Fail("Choose an object and valid position");
        Object O{0,Kind,0,X,Y,Yaw};const float RX=ExtentX(O),RY=ExtentY(O);
        for(float A:{-RX,0.f,RX})for(float B:{-RY,0.f,RY})
            if(!ClearSite(X+A,Y+B,12) || FixedBed(X+A,Y+B)>=0 || (!Current.Home&&TerrainCell(X+A,Y+B)>=0) || (Kind!=3 && OnPath(X+A,Y+B,12)))return Fail("Choose open lawn outside beds, paths and the earth patch");
        for(const auto& P:Current.Plants)if(Ignore && P.Container==Ignore && Fit(P.Kind,X,Y,Ignore,P.UID)<std::min(1.f,20.f/Profiles[P.Kind].Base))return Fail("The plant needs room beside this pot");
        if(Covers(O,PlayerX,PlayerY,42))return Fail("Leave room to stand beside the object");
        for(const auto& Other:Current.Props)if(Other.UID!=Ignore && std::abs(X-Other.X)<RX+ExtentX(Other)+10 && std::abs(Y-Other.Y)<RY+ExtentY(Other)+10)return Fail("Leave space between objects");
        for(const auto& P:Current.Plants)if((!Ignore || P.Container!=Ignore) && !(P.Wild && P.Cuts>=3) && Covers(O,P.X,P.Y,Crown(P.Kind)))return Fail("Move the planting before placing an object here");
        return true;
    }
    bool Buy(int Kind,float X,float Y,float Yaw,float PX=99999,float PY=99999) {
        if(!CanObject(Kind,X,Y,Yaw,0,PX,PY))return false;
        if(Current.Props.size()>=ObjectLimit)return Fail("The starter object limit is 160");
        if(Current.Coins<Objects[Kind].Price)return Fail("Gather or deliver a basket for more petals");
        Before();if(Current.Home)Current.Walk.Decorated=true;Current.Coins-=Objects[Kind].Price;Current.Props.push_back({Current.NextUID++,Kind,Objects[Kind].Price,X,Y,Yaw});return true;
    }
    bool MoveObject(int UID,float X,float Y,float Yaw,float PX=99999,float PY=99999) {
        const int I=ObjectIndex(UID);if(I<0)return false;auto O=Current.Props[I];
        if(!CanObject(O.Kind,X,Y,Yaw,UID,PX,PY))return false;
        if(Distance2(X,Y,O.X,O.Y)<1 && std::abs(Yaw-O.Yaw)<.01f)return false;
        Before();if(Current.Home)Current.Walk.Decorated=true;Current.Props[I].X=X;Current.Props[I].Y=Y;Current.Props[I].Yaw=Yaw;
        for(auto& P:Current.Plants)if(P.Container==UID){P.X=X;P.Y=Y;}
        return true;
    }
    bool Pack(int UID) {
        const int I=ObjectIndex(UID);if(I<0)return false;
        if(Current.Stored.size()+std::count_if(Current.Plants.begin(),Current.Plants.end(),[&](const Plant& P){return P.Container==UID;})>Capacity)return Fail("Stored plant capacity reached");
        Before();Current.Coins+=Current.Props[I].Price;
        for(auto P:Current.Plants)if(P.Container==UID){ForgetFlower(P.UID);P.Container=0;Current.Stored.push_back(P);}
        Current.Plants.erase(std::remove_if(Current.Plants.begin(),Current.Plants.end(),[&](const Plant& P){return P.Container==UID;}),Current.Plants.end());
        Current.Props.erase(Current.Props.begin()+I);return true;
    }
    bool Replant(int I,float X,float Y,int Container=0) {
        if(I<0 || I>=int(Current.Stored.size()))return false;
        auto P=Current.Stored[I];if(!CanPlant(P.Kind,X,Y,Container))return false;
        if(Container){const auto& O=Current.Props[ObjectIndex(Container)];X=O.X;Y=O.Y;}
        Before();P.X=X;P.Y=Y;P.Container=Container;Current.Plants.push_back(P);Current.Stored.erase(Current.Stored.begin()+I);return true;
    }
    void ForgetFlower(int UID){
        auto& W=Current.Walk;
        if(UID==W.Flower){W.Flower=0;if(!W.Picked)W.Kind=-1;}
    }
    bool WelcomeOrder() const {return Current.Home&&Current.Walk.Picked&&!Current.Walk.Shared;}
    bool ShareBloom(){
        if(!WelcomeOrder()||Current.Basket[Current.Walk.Kind]<1)return Fail("Gather a bloom for Jun first");
        Before();--Current.Basket[Current.Walk.Kind];Current.Walk.Shared=true;Current.Coins+=12;
        return true;
    }
    int OrderKind() const { return std::array<int,3>{1,21,20}[Current.Orders%3]; }
    int OrderCount() const { return Current.Orders%3==2?3:2; }
    int OrderReward() const { return std::array<int,3>{24,22,26}[Current.Orders%3]; }
    bool Deliver() {
        const int K=OrderKind();
        if(Current.Basket[K]<OrderCount())return Fail("Grow and gather the requested basket first");
        Before();Current.Basket[K]-=OrderCount();Current.Coins+=OrderReward();++Current.Orders;
        // If both neighbours want cosmos, let the player choose who goes
        // first. Jun can wait for the next bloom, even if the plant moved.
        auto& W=Current.Walk;
        if(WelcomeOrder()&&K==W.Kind&&!Current.Basket[K]){
            W.Picked=false;
            if(!W.Flower)W.Kind=-1;
        }
        return true;
    }
    int SaleValue(int Kind) const { return (7+Profiles[Kind].Layer*5)/2; }
    int Reserved(int K) const {
        return std::max(K==OrderKind()?OrderCount():0,int(WelcomeOrder()&&K==Current.Walk.Kind));
    }
    bool Sell(int Kind) { if(Kind<0||Kind>=VarietyCount||Current.Basket[Kind]<=Reserved(Kind))return Fail("Keep the requested harvest for your neighbour; sell spare produce");Before();--Current.Basket[Kind];Current.Coins+=SaleValue(Kind);return true; }
    bool Upgrade(int Kind) { if(Kind<0||Kind>=5)return false;const int L=Current.Upgrades[Kind];if(L>=2)return Fail("This tool is fully upgraded");if(Current.Day<(L?18:3))return Fail("Upgrades arrive on days 3 and 18");const int Cost=45+45*L;if(Current.Coins<Cost)return Fail("Not enough petals for this upgrade");Before();Current.Coins-=Cost;++Current.Upgrades[Kind];return true; }
    bool FootprintEmpty(float X,float Y,float Half) const {
        for(float A:{-Half,0.f,Half})for(float B:{-Half,0.f,Half})if(!ClearSite(X+A,Y+B,8)||FixedBed(X+A,Y+B)>=0||Current.Ground.At(X+A,Y+B))return false;
        for(const auto& P:Current.Plants)if(!(P.Wild&&P.Cuts>=3)&&std::abs(P.X-X)<Half+15&&std::abs(P.Y-Y)<Half+15)return false;
        for(const auto& O:Current.Props)if(std::abs(O.X-X)<Half+ExtentX(O)&&std::abs(O.Y-Y)<Half+ExtentY(O))return false;
        return true;
    }
    bool Rake(float X,float Y,bool First=true) {
        if(!Finite(X)||!Finite(Y))return false;
        X=std::round(X/100)*100;Y=std::round(Y/100)*100;
        const float Width=110+40*Current.Upgrades[3];if(!FootprintEmpty(X,Y,Width/2) || (!Current.Home&&TerrainCell(X,Y)>=0))return Fail("Rake open lawn, clear of beds, plants, objects and the earth patch");
        int I=-1;for(int J=0;J<int(Current.Paths.size());++J)if(Current.Paths[J].X==X&&Current.Paths[J].Y==Y)I=J;
        if(I>=0&&Current.Paths[I].Width>=Width)return false;
        if(I<0&&Current.Paths.size()>=64)return Fail("Path limit reached");
        Before(First);if(I<0){Current.Paths.push_back({X,Y,Width});const int Earn=std::min(1+Current.Upgrades[3],4-Current.RakePetals);Current.Coins+=Earn;Current.RakePetals+=Earn;}else Current.Paths[I].Width=Width;return true;
    }
    bool Hoe(float X,float Y,bool Raise,bool First=true) {
        if(!Finite(X)||!Finite(Y))return false;
        const int C=TerrainCell(X,Y);if(C<0)return Fail("Try the marked earth practice patch");
        const float CX=487.5f+(C%4)*75,CY=-562.5f+(C/4)*75;
        if(!FootprintEmpty(CX,CY,37.5f))return Fail("Move plants and objects before shaping their ground");
        const int H=std::clamp(Current.Terrain[C]+(Raise?10:-10),0,50);if(H==Current.Terrain[C])return false;
        for(int I:{C-1,C+1,C-4,C+4})if(I>=0&&I<16&&(I/4==C/4 || I%4==C%4)&&std::abs(Current.Terrain[I]-H)>20)return Fail("Shape neighbouring squares to keep a gentle step");
        Before(First);Current.Terrain[C]=H;return true;
    }
    bool CutBranch(int I) { if(I<0||I>3 || Current.Cut&(1u<<I))return false;Before();if(Current.Home)Current.Walk.Shaped=true;Current.Cut|=1u<<I;return true; }
    bool Paintable(float X,float Y,int Finish) const {
        if(!ClearSite(X,Y,10)||FixedBed(X,Y)>=0||FixedPath(X,Y,6))return false;
        if(!Current.Home&&(TerrainCell(X,Y)>=0||BedGap(X,Y).Rail<12))return false;
        if(Finish==GroundPlan::Meadow)return true;
        for(const auto& O:Current.Props)if(Covers(O,X,Y,5))return false;
        if(Finish==GroundPlan::Gravel&&Nearest(X,Y,-1,22)>=0)return false;
        return true;
    }
    // Paint a capsule between pointer samples. Clip individual cells at
    // obstacles so a border can follow the curve of a path or pond.
    bool Paint(float X,float Y,float ToX,float ToY,float Radius,int Finish,bool First=true){
        using Plan=GroundPlan;
        if(!Finite(X)||!Finite(Y)||!Finite(ToX)||!Finite(ToY)||!Finite(Radius)||
           std::max(std::abs(X),std::abs(ToX))>HalfWidth||std::max(std::abs(Y),std::abs(ToY))>HalfDepth||
           Radius<25||Radius>150||Finish<0||Finish>Plan::Gravel)return false;
        bool Any=false;
        const float DX=ToX-X,DY=ToY-Y,D2=DX*DX+DY*DY;
        for(int J=Plan::Cell(std::min(Y,ToY)-Radius);J<=Plan::Cell(std::max(Y,ToY)+Radius);++J)
        for(int I=Plan::Cell(std::min(X,ToX)-Radius);I<=Plan::Cell(std::max(X,ToX)+Radius);++I){
            const float A=Plan::Centre(I),B=Plan::Centre(J);
            const float T=std::clamp(((A-X)*DX+(B-Y)*DY)/std::max(.001f,D2),0.f,1.f);
            if(Distance2(A,B,X+DX*T,Y+DY*T)>Radius*Radius||Current.Ground.Get(I,J)==Finish||!Paintable(A,B,Finish))continue;
            if(!Any){Before(First);Any=true;}
            Current.Ground.Set(I,J,Finish);
        }
        if(Any&&Finish==Plan::Soil&&Current.Home)Current.Walk.MadeBed=true;
        if(!Any)Error="Try open grass or the edge of a bed";
        return Any;
    }
    void InstallExhibition() {
        if(Current.Home)return;
        if(Current.Arboretum)return;
        const int Start=Current.Terraces?GroveStart:Current.HomeInstalled?PlantCount:Current.ExhibitionInstalled?InnerCount:0;
        if(Current.Plants.size()+(ExhibitCount-Start)*3>Capacity || (!Current.HomeInstalled&&Current.Props.size()+28>ObjectLimit))return;
        for(int I=Start;I<ExhibitCount;++I){
            const auto B=Exhibit(I);
            for(int J=0;J<3;++J){
                Plant P;P.UID=Current.NextUID++;P.Kind=ExhibitKind(I);
                P.X=B.X+(J-1)*(I>=InnerCount?B.Width*.295f:I<10?155.f:70.f);
                P.Y=B.Y+(I>=InnerCount?B.Depth*(J==1?.06f:-.10f)*FaceSide(I):J==1?60.f:-45.f);
                P.Age=Profiles[P.Kind].Days*std::array<float,3>{.40f,.72f,1.f}[J];P.Water=2;
                Current.Plants.push_back(P);
            }
        }
        Current.Arboretum=Current.Terraces=true;
        if(Current.HomeInstalled)return;
        // Gifts can be moved or packed. Only bought items refund petals.
        auto Gift=[this](int Kind,float X,float Y,float Yaw=0){
            Current.Props.push_back({Current.NextUID++,Kind,0,X,Y,Yaw});
        };
        Gift(15,3350,0);Gift(4,2550,-100);Gift(7,4150,-100);Gift(5,2670,-195);Gift(5,4050,-195);
        Gift(14,-4850,0);Gift(10,-4850,800);Gift(6,-4850,-800);Gift(12,-4950,-1500);
        Gift(9,4850,-1200);Gift(8,4850,-750);Gift(11,4850,-460);Gift(13,4850,-200);
        for(int Side:{-1,1}){
            Gift(2,0,Side*4170);Gift(4,-650,Side*4170,90);Gift(1,530,Side*4170,180);
            Gift(6,-3700,Side*4170);Gift(7,3800,Side*4170);Gift(5,-380,Side*4170);Gift(5,380,Side*4170);
        }
        Current.ExhibitionInstalled=true;Current.HomeInstalled=true;
    }
    void New(bool WithExhibition=true) {
        Current=State{};History.clear();
        for(auto R:std::array<std::array<int,3>,3>{{{0,-520,400},{3,-420,400},{20,-320,400}}}){
            Plant P;P.UID=Current.NextUID++;P.Kind=R[0];P.X=float(R[1]);P.Y=float(R[2]);P.Age=float(Profiles[P.Kind].Days);P.Wild=true;Current.Plants.push_back(P);
        }
        Current.Props.push_back({Current.NextUID++,0,0,-700,-410,0});
        if(WithExhibition)InstallExhibition();
    }
    void StartHome(){
        New(false);Current.Home=true;
        Current.PlayerX=-765;Current.PlayerY=-192;Current.ViewYaw=0;Current.ViewPitch=-23;
        auto Gift=[&](int Kind,float X,float Y,float Yaw=0){
            Current.Props.push_back({Current.NextUID++,Kind,0,X,Y,Yaw});
        };
        Gift(15,1570,665);Gift(4,1327,780,0);Gift(5,1320,580);Gift(7,-647,375);
        Gift(10,-945,-550);Gift(8,-918,-708);
        auto Drift=[&](float X,float Y,float U,float V,float R){Paint(X,Y,U,V,R,GroundPlan::Soil,false);};
        Drift(-566,-356,-436,-329,90);Drift(-436,-329,-335,-217,96);
        Drift(-335,-217,-345,-92,80);Drift(-347,-86,-470,-33,63);
        Drift(-553,385,-312,412,88);Drift(-315,413,-246,535,74);
        Drift(1370,390,1630,353,72);Drift(1630,353,1770,398,58);
        Drift(-240,-698,-38,-758,92);
        auto Grow=[&](int Kind,float X,float Y,float Age=1.f){
            Plant P;P.Kind=Kind;P.UID=Current.NextUID++;P.X=X;P.Y=Y;
            P.Age=Age*Profiles[Kind].Days;P.Water=1;Current.Plants.push_back(P);
        };
        Grow(4,-573,-374);Grow(4,-506,-319,.84f);Grow(5,-462,-355);
        Grow(1,-389,-300,.8f);Grow(8,-429,-272);Grow(18,-508,-373);
        Grow(0,-355,-115);Grow(0,-402,-63,.76f);Grow(13,-446,-28);
        Grow(7,-331,-75);Grow(18,-477,-45);Grow(14,-310,-181,.8f);
        Grow(10,-290,423);Grow(15,-270,523);Grow(26,-444,481,.8f);
        Grow(12,1405,372);Grow(12,1480,327,.78f);Grow(29,1600,362);Grow(17,1750,378);
        Grow(82,-202,-700);Grow(20,-105,-770);Grow(20,-49,-743,.63f);
        Grow(77,-961,245);Grow(75,508,-790);Grow(79,1950,1255);Grow(76,-1042,868);
        Grow(78,1434,-470);Grow(76,-1640,-830);Grow(83,-1213,-1370);
        Current.Walk=Welcome{};Error.clear();
    }
};
}
