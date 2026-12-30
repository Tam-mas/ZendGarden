#include "../Source/ZendGarden/StarterFile.h"
#include <cassert>
#include <iostream>
#include "../Source/ZendGarden/GardenWind.h"
using namespace Zend::Starter;
void Mature(Garden& G,int UID) {
    for(int Day=0;Day<60 && !G.Ready(G.Current.Plants[G.PlantIndex(UID)]);++Day) {
        const auto P=G.Current.Plants[G.PlantIndex(UID)];G.Water(P.X,P.Y);G.Morning();
    }
    assert(G.Ready(G.Current.Plants[G.PlantIndex(UID)]));
}
void TestHome() {
    Garden G;G.StartHome();
    State Saved;
    assert(G.Current.Home&&!G.Current.ExhibitionInstalled&&G.History.empty());
    assert(G.Current.Plants.size()>16&&G.Current.Plants.size()<50);
    assert(Decode(Encode(G.Current),Saved)&&Encode(Saved)==Encode(G.Current));
    for(const auto& P:G.Current.Plants)assert(G.ClearSite(P.X,P.Y)&&!G.FixedPath(P.X,P.Y));
    for(const auto& O:G.Current.Props)assert(G.CanObject(O.Kind,O.X,O.Y,O.Yaw,O.UID));
    assert(!G.OnPath(2120,470)&&G.Paintable(2120,470,GroundPlan::Soil));
    assert(G.ClearSite(-510,675)&&!StaticClear(-510,675));
    G.InstallExhibition();assert(!G.Current.Arboretum);
    assert(G.Site(1430,370)==3);
    assert(G.Cultivated(-380,-192)&&G.CanPlant(1,-380,-192));
    // No locks. Plant a crop before choosing a flower. Replacing the
    // suggested flower and taking a break must both leave Jun reachable.
    assert(G.PlantAt(20,625,-700)&&!G.Current.Walk.Flower);
    const int Crop=G.Current.Plants.back().UID;
    assert(G.PlantAt(1,-380,-192)&&G.Lift(G.Current.Walk.Flower));
    assert(!G.Current.Walk.Flower&&G.PlantAt(5,-380,-192));
    const int Bloom=G.Current.Walk.Flower;
    assert(Bloom&&G.Current.Walk.Kind==5);
    G.Morning();assert(!G.Ready(G.Current.Plants.back()));
    assert(G.Water(-380,-192)&&Decode(Encode(G.Current),Saved));
    G.Current=Saved;G.Morning();
    assert(G.Ready(G.Current.Plants.back())&&!G.Ready(G.Current.Plants[G.PlantIndex(Crop)]));
    assert(!G.ShareBloom()&&G.Gather(-380,-192)&&G.WelcomeOrder());
    assert(G.Lift(Bloom)&&G.WelcomeOrder()&&!G.Sell(5));
    assert(G.ShareBloom()&&G.Current.Coins==92&&!G.ShareBloom()&&G.Current.Orders==0);
    G.Current.Walk.Hints=false;
    assert(G.Undo()&&!G.Current.Walk.Hints&&G.WelcomeOrder()&&G.ShareBloom());
    assert(Decode(Encode(G.Current),Saved)&&Saved.Walk.Shared&&!Saved.Walk.Hints);
    const auto Original=G.Current.Ground;
    assert(!G.Paint(NAN,2,3,4,70,GroundPlan::Soil));
    assert(!G.Paint(-95,-83,-95,-83,25,GroundPlan::Soil));
    assert(G.Paint(590,-480,725,-480,60,GroundPlan::Soil));
    assert(G.Paint(725,-480,890,-365,60,GroundPlan::Soil,false));
    assert(G.Cultivated(801,-415)&&G.Cultivated(600,-480)&&G.Current.Walk.MadeBed);
    assert(G.Undo()&&G.Current.Ground==Original&&!G.Current.Walk.MadeBed);
    assert(G.Paint(620,-480,930,-480,75,GroundPlan::Soil));
    assert(G.PlantAt(1,800,-480)&&G.Current.Walk.Filled);
    const int Root=G.Current.Plants.back().UID;
    for(int I=0;I<3;++I)assert(G.Prune(800,-480,40));
    assert(G.PlantIndex(Root)>=0);
    assert(G.Paint(620,-480,930,-480,50,GroundPlan::Gravel));
    assert(G.OnPath(670,-480)&&!G.CanPlant(1,670,-480)&&G.Cultivated(800,-480));
    assert(Decode(Encode(G.Current),Saved)&&Saved.Ground==G.Current.Ground);
    assert(G.Paint(620,-480,930,-480,100,GroundPlan::Meadow));
    assert(G.PlantIndex(Root)>=0&&G.Current.Ground==Original);
    auto Damaged=Encode(G.Current);Damaged[Damaged.size()-2]='8';
    assert(!Decode(Damaged,Saved)&&Saved.Walk.Shared);
    Garden Choice;Choice.StartHome();
    assert(Choice.PlantAt(1,-380,-192)&&Choice.Water(-380,-192));
    Choice.Morning();
    assert(Choice.Gather(-380,-192)&&Choice.WelcomeOrder());
    Choice.Current.Basket[1]=2;
    assert(Choice.Deliver()&&!Choice.WelcomeOrder()&&!Choice.ShareBloom());
    assert(Choice.Undo()&&Choice.ShareBloom()&&Choice.Current.Basket[1]==1);
    G.Current.Walk.Flower=98765;assert(!Decode(Encode(G.Current),Saved));
}
int main() {
    TestHome();
    assert(Profiles[0].GodotID==2 && Profiles[0].Days==3 && Profiles[1].Days==4 && Profiles[21].Days==9);
    Garden Trim;Trim.New(false);
    assert(Trim.PlantAt(1,-500,-400));
    const int UID=Trim.Current.Plants.back().UID;
    assert(!Trim.Snip(UID,1));
    Mature(Trim,UID);
    const auto Intact=Encode(Trim.Current);
    assert(Trim.Snip(UID,0)&&!Trim.Snip(UID,0)&&Trim.Snip(UID,2));
    assert(!Trim.Snip(UID,7)&&!Trim.Snip(UID,-1));
    assert(Trim.Current.Plants.back().Trim==5&&Trim.Current.Basket[1]==0&&Trim.Ready(Trim.Current.Plants.back()));
    State Reload;assert(Decode(Encode(Trim.Current),Reload)&&Reload.Plants.back().Trim==5);
    Reload.Plants.back().Trim=128;
    assert(!Decode(Encode(Reload),Reload));
    assert(Trim.Undo()&&Trim.Current.Plants.back().Trim==1&&Trim.Undo()&&Intact==Encode(Trim.Current));
    for(int I=0;I<6;++I)assert(Trim.Snip(UID,I));
    assert(!Trim.Snip(UID,6));
    // Preserve even the upper 14-bit word and the alternate crown mapping.
    Garden Top; Top.New(false);
    Plant Tree;
    Tree.Kind=83;Tree.Age=Profiles[Tree.Kind].Days;Tree.UID=Top.Current.NextUID++;
    Tree.X=-500;Tree.Y=-400;
    Top.Current.Plants.push_back(Tree);
    assert(ShootCount(Tree)==27&&Top.Snip(Tree.UID,26));
    assert(Decode(Encode(Top.Current),Reload)&&Reload.Plants.back().Trim==(1u<<26));
    Top.Morning();
    assert(Top.Current.Plants.back().Trim==(1u<<26));
    assert(Top.Gather(-500,-400)&&Top.Current.Plants.back().Trim==(1u<<26));
    for(int K=0;K<VarietyCount;++K){
        for(int Id:{501,502}){
            Tree.Kind=K;Tree.UID=Id;
            assert(ShootCount(Tree)<=28);
            assert(ShootCount(Tree)>=2);
            Garden Shape;Shape.New(false);
            auto& P=Shape.Current.Plants.back();
            P.UID=Id;P.Kind=K;P.Age=Profiles[K].Days;P.Wild=false;
            Shape.Current.NextUID=Id+1;
            const auto Original=Encode(Shape.Current);
            for(int Index=0;Index<ShootCount(Tree);++Index){
                // A partial cut still refers to the same shoot after reload.
                if(K>=GroveStart&&Profiles[K].Layer==3){
                    assert(Shape.Snip(Id,Index,137));
                    assert(Decode(Encode(Shape.Current),Reload));
                    assert(Reload.Plants.back().Stops[Index]==137&&!Reload.Plants.back().Trim);
                    assert(Shape.Undo()&&Encode(Shape.Current)==Original);
                }
                assert(Shape.Snip(Id,Index));
                assert(!Shape.Snip(Id,Index));
                assert(Shape.Current.Basket[K]==0&&Shape.Ready(Shape.Current.Plants.back()));
                assert(Decode(Encode(Shape.Current),Reload));
                assert(Reload.Plants.back().Trim==(1u<<Index));
                assert(Shape.Undo()&&Encode(Shape.Current)==Original);
            }
        }
    }
    Garden Twig;Twig.New(false);
    assert(Twig.Snip(2,0,195)&&Twig.Snip(2,1,95)&&Twig.Snip(2,0,83));
    assert(!Twig.Snip(2,0,84)&&!Twig.Snip(2,1,255)&&!Twig.Snip(2,0,-3));
    Twig.Current.Bare=Twig.Current.ThirdPerson=true;
    for(int Slot:{125,128,191,192,224,225,255,256,306})Twig.Current.ToggleFavourite(Slot);
    assert(Decode(Encode(Twig.Current),Reload)&&Reload.Bare&&Reload.ThirdPerson);
    for(int Slot:{125,128,191,192,224,225,255,256,306})assert(Reload.Favourite(Slot));
    assert(Reload.Plants[1].Stops[0]==83&&Reload.Plants[1].Stops[1]==95);
    assert(Twig.Undo()&&Twig.Current.Plants[1].Stops[0]==195);
    Plant Packed;
    for(unsigned I=0;I<28;++I)Packed.Stops[I]=uint8_t(254-I);
    for(int I=0;I<28;++I){
        const float Upload=float(PackedStops(Packed,I/3));
        assert(((unsigned(Upload)>>(8*(I%3)))&255)==Packed.Stops[I]);
    }
    auto BadStop=Reload;
    BadStop.Plants[1].Stops[0]=255;
    assert(!Decode(Encode(BadStop),Reload));
    BadStop.Plants[1].Stops[0]=10;BadStop.Plants[1].Trim=1;
    assert(!Decode(Encode(BadStop),Reload));
    Garden WildTrim;WildTrim.New(false);
    assert(WildTrim.Snip(2,1)&&Decode(Encode(WildTrim.Current),Reload));
    assert(Reload.Plants[1].Trim==2&&Reload.Plants[1].Cuts==0);
    Garden G;G.New(false);const auto Fresh=Encode(G.Current);State Copy;assert(Decode(Fresh,Copy)&&Encode(Copy)==Fresh);
    assert(G.Current.Coins==80 && G.Current.Plants.size()==3);
    // Same-layer occupancy and cross-layer underplanting, no planting on structures or paths.
    assert(G.PlantAt(1,-500,-400));const int Cosmos=G.Current.Plants.back().UID;
    assert(!G.PlantAt(0,-500,-400));assert(G.PlantAt(20,-500,-400));
    assert(!G.PlantAt(1,-265,246));assert(!G.CanObject(0,163,78,0));
    assert(!G.PlantAt(1,-95,-83));assert(!G.PlantAt(1,NAN,0));assert(!G.PlantAt(VarietyCount,-500,-350));
    assert(G.PlantAt(1,-420,-400));const int Second=G.Current.Plants.back().UID;
    assert(G.Water(-460,-400));const auto Watered=Encode(G.Current);G.Morning();
    assert(std::abs(G.Current.Plants[G.PlantIndex(Cosmos)].Age-1.2f)<.0001);
    assert(G.Current.Plants[G.PlantIndex(Cosmos)].Water==1 && G.Current.Wet.empty());
    assert(G.Undo() && Encode(G.Current)==Watered);G.Morning();
    Mature(G,Cosmos);Mature(G,Second);
    const auto Before=Encode(G.Current);assert(G.Gather(-460,-400));assert(G.Current.Basket[1]==2);
    assert(G.Current.Plants[G.PlantIndex(Cosmos)].Age==2.5f);
    assert(!G.Gather(-460,-400));assert(G.Deliver()&&G.Current.Coins==104 && G.Current.Basket[1]==0 && G.Current.Orders==1);
    assert(!G.Deliver());assert(G.Undo()&&G.Current.Basket[1]==2);assert(G.Undo()&&Encode(G.Current)==Before);
    // Water reserves, stress and matching habitat affect the original rate; no real-time clock.
    Garden Dry;assert(Dry.PlantAt(0,-500,-400));Dry.Morning();assert(std::abs(Dry.Current.Plants[0].Age-.4f)<.0001);
    Garden Shade;assert(Shade.PlantAt(1,-500,-100));Shade.Water(-500,-100);Shade.Morning();assert(std::abs(Shade.Current.Plants[0].Age-.72f)<.0001);
    Shade.Current.Day=37;const float Rest=Shade.Current.Plants[0].Age;Shade.Morning();assert(Shade.Current.Plants[0].Age==Rest); // cosmos rests in winter
    // Pruning harvests, removes stress, recovers, and only three-cuts outside-bed plants.
    auto& P=G.Current.Plants[G.PlantIndex(Cosmos)];P.Stress=.8f;assert(G.Prune(-500,-400,40));
    assert(G.Current.Basket[1]==1 && std::abs(P.Stress-.25f)<.0001 && P.Pruned==1);
    assert(G.Prune(-500,-400,40)&&G.Prune(-500,-400,40));assert(G.PlantIndex(Cosmos)>=0);
    G.Morning();assert(P.Pruned<1 && P.Cuts==0);
    assert(G.PlantAt(0,-600,-650));const int Outside=G.Current.Plants.back().UID;
    for(int I=0;I<3;++I){assert(G.Prune(-600,-650,40));}
    assert(G.PlantIndex(Outside)<0);assert(G.Undo()&&G.PlantIndex(Outside)>=0);
    // Wild collection once each day, with persistent clearing.
    Garden Wild;Wild.New(false);assert(Wild.Gather(-520,400));assert(!Wild.Gather(-520,400));Wild.Morning();assert(Wild.Gather(-520,400));
    for(int I=0;I<3;++I){assert(Wild.Prune(-520,400,40));}
    Wild.Morning();assert(!Wild.Gather(-520,400));
    // Object transactions and moving/packing a live container never lose the plant.
    Garden Shop;Shop.New(false);const int Pot=Shop.Current.Props[0].UID;
    assert(Shop.PlantAt(20,-700,-410,Pot));const auto StoredUID=Shop.Current.Plants.back().UID;
    assert(!Shop.PlantAt(0,-700,-410,Pot));assert(!Shop.PlantAt(23,-700,-410,Pot));
    Shop.Water(-700,-410);Shop.Morning();const auto Age=Shop.Current.Plants.back().Age;
    assert(Shop.MoveObject(Pot,-700,-300,90));assert(Shop.Current.Plants.back().X==-700 && Shop.Current.Plants.back().Y==-300);
    assert(Shop.Pack(Pot) && Shop.Current.Stored.size()==1 && Shop.Current.Coins==80);
    assert(Shop.Replant(0,-500,-400));assert(Shop.Current.Stored.empty() && Shop.Current.Plants.back().UID==StoredUID && Shop.Current.Plants.back().Age==Age);
    assert(Shop.Buy(1,500,400,90));const int Chair=Shop.Current.Props.back().UID;assert(Shop.Current.Coins==35);
    const auto AfterBuy=Encode(Shop.Current);assert(!Shop.Buy(2,500,400,0));assert(!Shop.Buy(2,700,400,0));assert(Encode(Shop.Current)==AfterBuy);
    assert(!Shop.MoveObject(Chair,600,400,0,600,400));assert(Shop.MoveObject(Chair,650,400,45));assert(Shop.Pack(Chair)&&Shop.Current.Coins==80);
    assert(!Shop.Buy(1,700,400,360));
    assert(Shop.PlantAt(0,700,400));assert(!Shop.Buy(1,700,400,0));
    State Duplicate=Shop.Current;Duplicate.Plants.push_back(Duplicate.Plants[0]);assert(!Decode(Encode(Duplicate),Copy));
    // A held stroke has one undo even when many spots change.
    Garden Sweep;assert(Sweep.PlantAt(1,-500,-400,0,true));assert(Sweep.PlantAt(1,-450,-400,0,false));
    assert(Sweep.History.size()==1 && Sweep.Undo() && Sweep.Current.Plants.empty());
    Garden Market;Market.New(false);Market.Current.Basket[1]=3;
    assert(Market.Sell(1) && Market.Current.Coins==86 && Market.Current.Basket[1]==2);
    assert(!Market.Sell(1) && Market.Deliver());
    // Raking checks its full footprint, caps income, and protects occupied ground.
    Garden Ground;assert(!Ground.Rake(-500,-400));assert(Ground.Rake(400,-100));assert(!Ground.Rake(400,-100));
    assert(Ground.PlantAt(0,600,-450));assert(!Ground.Hoe(600,-450,true));assert(Ground.Lift(Ground.Current.Plants[0].UID));
    assert(Ground.Hoe(490,-560,true));assert(Ground.Height(490,-560)==10);assert(Ground.Hoe(490,-560,true));assert(!Ground.Hoe(490,-560,true));
    assert(Ground.Hoe(565,-560,true));assert(Ground.Hoe(490,-485,true));assert(Ground.Hoe(490,-560,true));assert(Ground.Height(490,-560)==30);
    assert(Ground.Undo() && Ground.Height(490,-560)==20);
    assert(!Ground.Upgrade(0));Ground.Current.Day=3;assert(Ground.Upgrade(0));assert(Ground.Current.Coins==36);
    assert(!Ground.Upgrade(0));Ground.Current.Day=18;Ground.Current.Coins=200;assert(Ground.Upgrade(0));assert(!Ground.Upgrade(0));
    // Lossless save, settings and protected malformed input; capped undo snapshots.
    G.Current.ReducedMotion=true;G.Current.Sensitivity=.2f;const auto Full=Encode(G.Current);assert(Decode(Full,Copy)&&Encode(Copy)==Full);
    for(const auto& Bad:{std::string(""),Full+"junk",Full.substr(0,Full.size()/2),std::string("ZENDSTARTER 2")})assert(!Decode(Bad,Copy)&&Encode(Copy)==Full);
    State Broken=G.Current;Broken.Plants[0].Kind=VarietyCount;assert(!Decode(Encode(Broken),Copy));Broken=G.Current;Broken.Plants[0].Water=NAN;assert(!Decode(Encode(Broken),Copy));
    Broken=Shop.Current;Broken.Plants.back().Container=99999;assert(!Decode(Encode(Broken),Copy));
    // Invalid pose, duplicate pockets, impossible terrain and parser mutation coverage.
    Broken=G.Current;Broken.PlayerX=10000;assert(!Decode(Encode(Broken),Copy));
    Broken=G.Current;Broken.Terrain[0]=50;assert(!Decode(Encode(Broken),Copy));
    Garden Pocket;Pocket.New(false);assert(Pocket.PlantAt(20,-700,-410,Pocket.Current.Props[0].UID));
    Broken=Pocket.Current;auto Twin=Broken.Plants.back();Twin.UID=Broken.NextUID++;Broken.Plants.push_back(Twin);assert(!Decode(Encode(Broken),Copy));
    for(size_t I=0;I<Full.size();++I){auto Mutated=Full;Mutated[I]=char((I*31)%128);State Out;if(Decode(Mutated,Out)){State Again;assert(Decode(Encode(Out),Again)&&Encode(Again)==Encode(Out));}}
    for(int I=0;I<40;++I){G.Morning();}
    assert(G.History.size()==32);
    // The collection is made of normal living plants, with three stable stages per species.
    assert(!StaticClear(600,-960)&&!StaticClear(NAN,0)&&StaticClear(2001,0)&&StaticClear(0,1601)&&!StaticClear(5200,0)&&StaticClear(0,4400)&&!StaticClear(0,6200)&&StaticClear(-1800,0));
    for(int Y=-6200;Y<=6200;Y+=53)for(int X=-5200;X<=5200;X+=68){
        int First=-1;
        for(int N=0;N<ExhibitCount+3;++N){
            const auto B=Bed(N);
            const float U=std::abs(X-B.X)-B.Width/2,V=std::abs(Y-B.Y)-B.Depth/2;
            if(U<=0&&V<=0&&First<0)First=N;
            if(U<=400&&V<=400){
                const auto& Near=NearbyBeds(X,Y);
                assert(std::find(Near.begin(),Near.end(),N)!=Near.end());
            }
        }
        assert(BedIndex(X,Y)==First);
    }
    assert(BedIndex(NAN,0)==-1&&BedIndex(0,INFINITY)==-1);
    for(int K=0;K<VarietyCount;++K){
        const auto H=GrowthHabit(K);
        assert(H.Depth>0&&H.Depth<=1&&std::isfinite(H.Rise)&&std::abs(H.Length)<3);
        if(K>=GroveStart){
            assert(Looks[K].Parent==GroveForm+K-GroveStart);
            assert(Profiles[K].GodotID>=0);
        }
    }
    Garden Collection;Collection.New();assert(Collection.Current.Plants.size()==924);
    const auto CollectionSave=Encode(Collection.Current);Collection.InstallExhibition();assert(Encode(Collection.Current)==CollectionSave);
    assert(Decode(CollectionSave,Copy)&&Encode(Copy)==CollectionSave);
    for(int I=0;I<ExhibitCount;++I){const auto B=Exhibit(I);assert(StaticClear(B.X,B.Y));
        int Count=0;for(const auto& P:Collection.Current.Plants)if(!P.Wild&&P.Kind==ExhibitKind(I)){++Count;assert(BedIndex(P.X,P.Y)==I+3);assert(Habitat(P.X,P.Y)==std::max(1,Profiles[P.Kind].Condition));}
        assert(Count==3);const auto P=Collection.Current.Plants[3+I*3+2];assert(Collection.Ready(P));assert(Collection.Water(P.X,P.Y));assert(Collection.Gather(P.X,P.Y));assert(Collection.Current.Basket[P.Kind]>0);assert(Collection.Prune(P.X,P.Y,30));
    }
    Collection.Current.Favourites=(uint64_t(1)<<44)|1;Collection.Current.Wind=false;Collection.Current.Recent={44,25,0,-1,-1};
    assert(Decode(Encode(Collection.Current),Copy)&&Copy.Favourites==Collection.Current.Favourites&&!Copy.Wind&&Copy.Recent==Collection.Current.Recent);
    auto Invalid=Collection.Current;Invalid.Recent={1,1,-1,-1,-1};assert(!Decode(Encode(Invalid),Copy));Invalid=Collection.Current;Invalid.FifthFavourites=uint64_t(1)<<51;assert(!Decode(Encode(Invalid),Copy));
    // Every category can be planted, grown, collected and saved outside the old boundary.
    for(int K=0;K<VarietyCount;++K){
        Garden Patch;
        assert(Patch.PlantAt(K,4880,2700));
        auto& First=Patch.Current.Plants[0];
        assert(Patch.Nearest(4880,2700,Profiles[K].Layer)==0);
        if(Profiles[K].Layer==3)assert(!Patch.CanPlant(K,4880,2790));
        First.Age=Profiles[K].Days;
        assert(Patch.Gather(4880,2700)&&Patch.Current.Basket[K]==1);
        assert(Decode(Encode(Patch.Current),Copy)&&Copy.Basket[K]==1);
    }
    for(int I=0;I<ExhibitCount;++I){
        const auto B=Exhibit(I);
        assert(StaticClear(B.X,B.Y)&&BedIndex(B.X,B.Y)==3+I);
        for(const auto& O:Collection.Current.Props){
            assert(std::abs(B.X-O.X)>B.Width/2+ExtentX(O)||std::abs(B.Y-O.Y)>B.Depth/2+ExtentY(O));
        }
    }
    std::set<int> Slots;
    for(int I=Zend::PlantCount;I<VarietyCount;++I){
        assert(Slots.insert(TerraceSlot(I)).second);
        if(Profiles[I].Layer!=3)continue;
        auto A=Exhibit(I);
        for(int J=Zend::PlantCount;J<I;++J)if(Profiles[J].Layer==3){
            const auto B=Exhibit(J);
            assert(std::hypot(B.X-A.X,B.Y-A.Y)>700);
        }
    }
    std::set<int> Unique;
    for(int I=0;I<ExhibitCount;++I)assert(Unique.insert(ExhibitKind(I)).second);
    Collection.Current.ToggleFavourite(64);Collection.Current.ToggleFavourite(124);
    Collection.Current.Basket[124]=17;Collection.Current.PlayerX=4700;
    assert(Decode(Encode(Collection.Current),Copy)&&Copy.Favourite(64)&&Copy.Favourite(124)&&Copy.Basket[124]==17&&Copy.PlayerX==4700);
    for(int K=0;K<ObjectCount;++K){
        Garden Demo;Demo.Current.Coins=500;
        assert(Demo.Buy(K,4890,2800,90));
        assert(Decode(Encode(Demo.Current),Copy)&&Copy.Props[0].Kind==K&&Copy.Props[0].Yaw==90);
        assert(Demo.MoveObject(Demo.Current.Props[0].UID,4890,3200,0));
        assert(Demo.Pack(Demo.Current.Props[0].UID)&&Demo.Current.Coins==500);
    }
    // A genuine v2 basket ends after slot 44, even when all slots are empty.
    std::string V2="ZENDSTARTER 2 12 55 2 0 0 0 0 0 0 .12 1000 1500 0 0 4 1 1 2 -1 -1 -1 -1\n";
    for(int I=0;I<66;++I)V2+=(I==49?"2 ":"0 ");
    V2+="1 0 0 0 0\n1 1 0 500 100 2 0 0 0 0 0 0\n";
    assert(Decode(V2,Copy)&&Copy.Favourite(2)&&Copy.Basket[44]==2);
    Garden Upgraded;Upgraded.Current=Copy;Upgraded.InstallExhibition();Upgraded.InstallExhibition();
    assert(Upgraded.Current.Plants.size()==862&&Upgraded.Current.Plants[0].UID==1&&Upgraded.Current.Props.size()==27);
    assert(Decode(Encode(Upgraded.Current),Copy)&&Copy.Day==12);
    // A real version-one fixture has exactly 25 basket entries and no interface extension.
    Garden Legacy;Legacy.New(false);std::istringstream Lines(Encode(Legacy.Current));std::string Line,Old;
    std::getline(Lines,Line);
    for(int I=0;I<7;++I)Line.resize(Line.rfind(' '));
    std::string Third=Line+"\n";
    Third[12]='3';
    std::istringstream Words(Line);std::string Word;int N=0;while(Words>>Word){if(N==1)Word="1";if(N<16)Old+=Word+" ";++N;}Old+="\n";
    std::getline(Lines,Line);Old+=Line+"\n";Third+=Line+"\n";
    std::getline(Lines,Line);Third+=Line.substr(0,250)+"\n";std::istringstream Basket(Line);for(int I=0;I<25;++I){Basket>>Word;Old+=Word+" ";}Old+="\n";
    int Row=0;
    while(std::getline(Lines,Line)){
        if(Row>=2&&Row<5)Line.resize(Line.rfind(' ',Line.size()-3)); // no shoot mask before v4
        Old+=Line+"\n";Third+=Line+"\n";++Row;
    }
    assert(Decode(Third,Copy)&&Encode(Copy)==Encode(Legacy.Current));
    assert(Decode(Old,Copy)&&Copy.Plants.size()==3&&!Copy.ExhibitionInstalled&&Copy.Wind);Legacy.Current=Copy;Legacy.InstallExhibition();assert(Legacy.Current.Plants.size()==924&&Legacy.Current.Props.size()==28);
    // Simulate opening a populated v4 garden with a previous whole cut.
    std::istringstream ThirdFormat(Third);
    std::string V4;
    int LineNumber=0;
    while(std::getline(ThirdFormat,Line)){
        if(!LineNumber)Line[12]='4';
        if(LineNumber>=5&&LineNumber<=7)Line+=LineNumber==5?" 1":" 0";
        V4+=Line+"\n";++LineNumber;
    }
    assert(Decode(V4,Copy)&&Copy.Plants.front().Trim==1);
    Copy.HomeInstalled=true;Copy.ExhibitionInstalled=true;
    Garden Prior;Prior.Current=Copy;Prior.InstallExhibition();Prior.InstallExhibition();
    assert(Prior.Current.Plants.size()==549&&Prior.Current.Props.size()==Copy.Props.size()&&Prior.Current.Plants.front().Trim==1);
    assert(Decode(Encode(Prior.Current),Copy)&&Copy.Terraces);
    std::string V5="ZENDSTARTER 5 6 71 2 0 0 0 0 0 0 .12 0 0 0 0 0 1 1 -1 -1 -1 -1 -1 0 1 0 4294967296 1 1 0\n";
    for(int I=0;I<246;++I)V5+=I==229?"7 ":"0 ";
    V5+="1 0 0 0 0\n1 224 0 500 100 2 0 0 0 0 0 0 0 1 57 0\n";
    assert(Decode(V5,Copy)&&Copy.Favourite(224)&&Copy.Basket[224]==7&&!Copy.Arboretum);
    Prior.Current=Copy;Prior.InstallExhibition();Prior.InstallExhibition();
    assert(Prior.Current.Plants.size()==247&&Prior.Current.Plants.front().Stops[0]==57);
    assert(Decode(Encode(Prior.Current),Copy)&&Copy.Arboretum&&Copy.Favourite(224)&&!Copy.Favourite(256));
    Garden Room;
    assert(!Room.CanPlant(1,-620,-390)); // sun sign
    assert(!Room.CanPlant(0,-495,-517)); // rail
    assert(Room.PlantAt(36,-445,-390));
    assert(!Room.CanPlant(1,-365,-390)); // even across planting layers
    assert(Room.PlantAt(1,-445,-90));
    assert(!Room.MovePlant(Room.Current.Plants.back().UID,-365,-390));
    Garden Seats;assert(Seats.Buy(1,500,400,45));
    assert(!Seats.CanPlant(1,578,400));
    assert(Seats.PlantAt(1,690,400));
    assert(!Seats.MoveObject(Seats.Current.Props[0].UID,615,400,45));
    for(const auto& P:Collection.Current.Plants){
        const float Fit=Collection.Fit(P.Kind,P.X,P.Y,P.Container,P.UID);
        const auto Gap=BedGap(P.X,P.Y);
        assert(Fit*Profiles[P.Kind].Sign+WindRoom(P.Kind)<=Gap.Sign+.001f);
        assert(Fit*Profiles[P.Kind].Base+WindRoom(P.Kind)*.32f<=Gap.Rail+.001f);
    }
    // A crown can overhang a low object. Mature trunk clearance must survive
    // a round trip without squeezing any specimen in the original layout.
    Garden Grove;Grove.New();
    int TreeForms=0;
    for(const auto& P:Grove.Current.Plants){
        const auto& Spec=Profiles[P.Kind];
        assert(Spec.Clearance>0 && Spec.Clearance<=Spec.Crown);
        if(Spec.Layer!=3 && P.Kind!=89)continue;
        if(P.Kind>=Zend::PlantCount){
            assert(Spec.Height>(Spec.GodotID==263?1.35f:2.f) && Spec.Height<16 && Grove.Fit(P.Kind,P.X,P.Y,P.Container,P.UID)>.55f);
            continue;
        }
        assert(Grove.Fit(P.Kind,P.X,P.Y,P.Container,P.UID)==1.f);
        assert(Spec.Height>4 && Spec.Height<12 && Spec.Base<50);
        ++TreeForms;
    }
    assert(TreeForms==39);
    const int Pond=Grove.ObjectAt(3350,0);
    assert(Pond>=0 && Grove.Current.Props[Pond].Kind==15);
    assert(Decode(Encode(Grove.Current),Copy));
    assert(Copy.Props[Pond].Kind==15 && Copy.Props[Pond].X==3350 && Copy.Props[Pond].Y==0);
    for(float T=0;T<87;T+=.1f){const float W=Zend::Gust(T);assert(W>=-.19f&&W<=1);assert(std::abs(W-Zend::Gust(T+29))<.0001f);}
    assert(Zend::Gust(3)==0&&Zend::Gust(19)==0&&Zend::Gust(11)>.87&&Zend::Gust(14)<0&&Zend::Gust(NAN)==0);
    assert(std::abs(Zend::Gust(12.4f,1000,0)-Zend::Gust(11))<.121f);
    std::cout<<"Starter model: care, gathering, pruning, economy, placement, containers, terrain, undo and persistence passed.\n";
}
