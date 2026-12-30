#pragma once
#include "StarterState.h"
#include <iomanip>
#include <limits>
#include <locale>
#include <sstream>
#include <set>
namespace Zend::Starter {
inline std::string Encode(const State& P) {
    std::ostringstream S;S.imbue(std::locale::classic());S<<std::setprecision(std::numeric_limits<float>::max_digits10);
    const bool Extended=P.Home||!P.Ground.Tiles.empty();
    S<<(Extended?"ZENDSTARTER 7 ":"ZENDSTARTER 6 ")<<P.Day<<' '<<P.Coins<<' '<<P.NextUID<<' '<<P.Orders<<' '<<P.RakePetals<<' '<<P.Cut<<' '<<P.Rain<<' '<<P.Dusk<<' '<<P.ReducedMotion<<' '<<P.Sensitivity<<' '<<P.PlayerX<<' '<<P.PlayerY<<' '<<P.ViewYaw<<' '<<P.ViewPitch<<' '<<P.Favourites<<' '<<P.Wind<<' '<<P.ExhibitionInstalled;for(int K:P.Recent)S<<' '<<K;S<<' '<<P.UpperFavourites<<' '<<P.HomeInstalled<<' '<<P.ThirdFavourites<<' '<<P.FourthFavourites<<' '<<P.Terraces<<' '<<P.Bare<<' '<<P.ThirdPerson<<' '<<P.FifthFavourites<<' '<<P.Arboretum<<'\n';
    for(const auto& Values:{std::vector<int>(P.Upgrades.begin(),P.Upgrades.end()),std::vector<int>(P.Basket.begin(),P.Basket.end()),std::vector<int>(P.Terrain.begin(),P.Terrain.end())}) { for(auto V:Values)S<<V<<' '; S<<'\n'; }
    S<<P.Plants.size()<<' '<<P.Stored.size()<<' '<<P.Props.size()<<' '<<P.Wet.size()<<' '<<P.Paths.size()<<'\n';
    for(const auto* List:{&P.Plants,&P.Stored})for(const auto& F:*List){S<<F.UID<<' '<<F.Kind<<' '<<F.Container<<' '<<F.X<<' '<<F.Y<<' '<<F.Age<<' '<<F.Water<<' '<<F.Stress<<' '<<F.Pruned<<' '<<F.Cuts<<' '<<F.LastGather<<' '<<F.Wild<<' '<<F.Trim;
        for(int J=0;J<28;++J)if(F.Stops[J])S<<' '<<J+1<<' '<<int(F.Stops[J]);
        S<<" 0\n";
    }
    for(const auto& O:P.Props)S<<O.UID<<' '<<O.Kind<<' '<<O.Price<<' '<<O.X<<' '<<O.Y<<' '<<O.Yaw<<'\n';
    for(const auto& W:P.Wet)S<<W.X<<' '<<W.Y<<' '<<W.Radius<<' '<<W.Until<<'\n';
    for(const auto& R:P.Paths)S<<R.X<<' '<<R.Y<<' '<<R.Width<<'\n';
    if(Extended){
        const auto& W=P.Walk;
        S<<P.Home<<' '<<W.Hints<<' '<<W.Flower<<' '<<W.Kind<<' '<<W.Picked<<' '<<W.Shared<<' '
         <<W.MadeBed<<' '<<W.Filled<<' '<<W.Shaped<<' '<<W.Decorated<<' '<<P.Ground.Tiles.size()<<'\n';
        for(const auto& [Key,Tile]:P.Ground.Tiles){
            S<<Key<<' ';
            for(auto V:Tile)S<<char('0'+V);
            S<<'\n';
        }
    }
    return S.str();
}
inline bool Decode(const std::string& Bytes,State& Dest) {
    if(Bytes.size()>2*1024*1024)return false;
    std::istringstream S(Bytes);S.imbue(std::locale::classic());State P;
    std::string Magic;int Version;
    if(!(S>>Magic>>Version>>P.Day>>P.Coins>>P.NextUID>>P.Orders>>P.RakePetals>>P.Cut>>P.Rain>>P.Dusk>>P.ReducedMotion>>P.Sensitivity>>P.PlayerX>>P.PlayerY>>P.ViewYaw>>P.ViewPitch)
        ||Magic!="ZENDSTARTER"||(Version<1||Version>7)||P.Day<1||P.Day>1000000||P.Coins<0||P.Coins>100000000||P.NextUID<1||P.NextUID>100000000||P.Orders<0||P.Orders>1000000||P.RakePetals<0||P.RakePetals>4||P.Cut>15||!Finite(P.Sensitivity)||P.Sensitivity<.03f||P.Sensitivity>.4f)return false;
    if(!Finite(P.PlayerX)||!Finite(P.PlayerY)||std::abs(P.PlayerX)>HalfWidth||std::abs(P.PlayerY)>HalfDepth||!Finite(P.ViewYaw)||std::abs(P.ViewYaw)>180||!Finite(P.ViewPitch)||std::abs(P.ViewPitch)>85)return false;
    const int Count=Version==1?25:Version==2?45:Version<5?PlantCount:Version==5?GroveStart:VarietyCount;
    if(Version>=2){
        if(!(S>>P.Favourites>>P.Wind>>P.ExhibitionInstalled)||(Version==2 && P.Favourites>=(uint64_t(1)<<45)))return false;
        std::set<int> Recent;for(int& K:P.Recent)if(!(S>>K)||K< -1||K>=Count||(K>=0&&!Recent.insert(K).second))return false;
    }
    static_assert(PlantCount>64 && PlantCount<128);
    if(Version>=3 && (!(S>>P.UpperFavourites>>P.HomeInstalled) || (Version<5&&P.UpperFavourites>>(PlantCount-64)) || (P.HomeInstalled&&!P.ExhibitionInstalled)))return false;
    static_assert(VarietyCount>256 && VarietyCount<320);
    if(Version>=5 && (!(S>>P.ThirdFavourites>>P.FourthFavourites>>P.Terraces>>P.Bare>>P.ThirdPerson)
        || (Version==5&&P.FourthFavourites>>(GroveStart-192)) || (P.Terraces&&!P.HomeInstalled)))return false;
    if(Version>=6 && (!(S>>P.FifthFavourites>>P.Arboretum) || (P.FifthFavourites>>(VarietyCount-256))
        || (P.Arboretum&&!P.Terraces)))return false;
    for(auto& V:P.Upgrades)if(!(S>>V)||V<0||V>2)return false;
    for(int I=0;I<Count;++I)if(!(S>>P.Basket[I])||P.Basket[I]<0||P.Basket[I]>1000000)return false;
    for(auto& V:P.Terrain)if(!(S>>V)||V<0||V>50||V%10)return false;
    int N,M,O,W,R;if(!(S>>N>>M>>O>>W>>R)||N<0||N>Garden::Capacity||M<0||M>Garden::Capacity||O<0||O>ObjectLimit||W<0||W>256||R<0||R>64)return false;
    std::set<int> IDs;
    auto Position=[](float X,float Y){return Finite(X)&&Finite(Y)&&std::abs(X)<=HalfWidth-45&&std::abs(Y)<=HalfDepth-45;};
    for(int L=0;L<2;++L)for(int I=0;I<(L?M:N);++I) {
        Plant F;if(!(S>>F.UID>>F.Kind>>F.Container>>F.X>>F.Y>>F.Age>>F.Water>>F.Stress>>F.Pruned>>F.Cuts>>F.LastGather>>F.Wild)
            ||F.UID<1||F.UID>=P.NextUID||!IDs.insert(F.UID).second||F.Kind<0||F.Kind>=Count||F.Container<0||!Position(F.X,F.Y)
            ||!Finite(F.Age)||F.Age<0||F.Age>Profiles[F.Kind].Days||!Finite(F.Water)||F.Water<0||F.Water>5
            ||!Finite(F.Stress)||F.Stress<0||F.Stress>1||!Finite(F.Pruned)||F.Pruned<0||F.Pruned>1||F.Cuts<0||F.Cuts>3
            ||F.LastGather<0||F.LastGather>P.Day||(L&&(F.Container||F.Wild))||(!F.Wild&&F.Cuts>=3))return false;
        if(Version>=4 && (!(S>>F.Trim) || (F.Trim&~ShootMask(F)) ||
            (F.Trim && F.Trim==ShootMask(F))))return false;
        if(Version>=5)for(;;){
            int Slot,Stop;
            if(!(S>>Slot)||Slot<0||Slot>ShootCount(F))return false;
            if(!Slot)break;
            if(!(S>>Stop)||Stop<=0||Stop>=255||F.Stops[Slot-1]||(F.Trim&(1u<<(Slot-1))))return false;
            F.Stops[Slot-1]=uint8_t(Stop);
        }
        (L?P.Stored:P.Plants).push_back(F);
    }
    for(int I=0;I<O;++I) {
        Object F;if(!(S>>F.UID>>F.Kind>>F.Price>>F.X>>F.Y>>F.Yaw)||F.UID<1||F.UID>=P.NextUID||!IDs.insert(F.UID).second||F.Kind<0||F.Kind>=ObjectCount||!Position(F.X,F.Y)||!Finite(F.Yaw)||F.Yaw<0||F.Yaw>=360||F.Price<0||F.Price>Objects[F.Kind].Price)return false;
        P.Props.push_back(F);
    }
    for(int I=0;I<W;++I){Patch F;if(!(S>>F.X>>F.Y>>F.Radius>>F.Until)||!Position(F.X,F.Y)||!Finite(F.Radius)||F.Radius<65||F.Radius>315||F.Until!=P.Day+1)return false;P.Wet.push_back(F);}
    for(int I=0;I<R;++I){Path F;if(!(S>>F.X>>F.Y>>F.Width)||!Position(F.X,F.Y)||!Finite(F.Width)||F.Width<110||F.Width>190)return false;P.Paths.push_back(F);}
    // Referential integrity prevents planted pockets from detaching or duplicating on load.
    std::set<int> Occupied;
    for(const auto& F:P.Plants)if(F.Container){
        const auto It=std::find_if(P.Props.begin(),P.Props.end(),[&](const Object& V){return V.UID==F.Container;});
        if(It==P.Props.end()||!Objects[It->Kind].Container||!Occupied.insert(F.Container).second||Distance2(F.X,F.Y,It->X,It->Y)>.01f||Profiles[F.Kind].Layer>1||Profiles[F.Kind].Height>.95f)return false;
    }
    for(int C=0;C<16;++C)for(int I:{C+1,C+4})if(I<16&&(I/4==C/4||I%4==C%4)&&std::abs(P.Terrain[C]-P.Terrain[I])>20)return false;
    if(Version>=7){
        auto& Walk=P.Walk;
        int Tiles;
        if(!(S>>P.Home>>Walk.Hints>>Walk.Flower>>Walk.Kind>>Walk.Picked>>Walk.Shared
              >>Walk.MadeBed>>Walk.Filled>>Walk.Shaped>>Walk.Decorated>>Tiles)||Tiles<0||Tiles>GroundPlan::Across*GroundPlan::Across||
            Walk.Kind< -1||Walk.Kind>=Count||Walk.Flower<0||(Walk.Shared&&!Walk.Picked)||
            (P.Home&&P.ExhibitionInstalled))return false;
        if(Walk.Flower||Walk.Picked){
            if(!P.Home||Walk.Kind<0||std::string_view(PlantCategories[Walk.Kind])!="Flowers")return false;
            if(Walk.Flower&&std::none_of(P.Plants.begin(),P.Plants.end(),[&](const Plant& F){
                return F.UID==Walk.Flower&&F.Kind==Walk.Kind&&!F.Wild;
            }))return false;
            if(Walk.Picked&&!Walk.Shared&&P.Basket[Walk.Kind]<1)return false;
        }else if(Walk.Kind!=-1)return false;
        for(int I=0;I<Tiles;++I){
            int Key;std::string Data;
            if(!(S>>Key>>Data)||Key<0||Key>=GroundPlan::Across*GroundPlan::Across||
                P.Ground.Tiles.contains(Key)||Data.size()!=GroundPlan::Side*GroundPlan::Side||
                Data.find_first_not_of("012")!=std::string::npos||Data.find_first_not_of('0')==std::string::npos)return false;
            auto& Tile=P.Ground.Tiles[Key];
            for(size_t J=0;J<Data.size();++J)Tile[J]=uint8_t(Data[J]-'0');
        }
    }
    S>>std::ws;if(!S.eof())return false;Dest=std::move(P);return true;
}
}
