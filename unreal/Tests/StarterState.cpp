#include "../Source/ZendGarden/StarterFile.h"
#include <cassert>
#include <iostream>
using namespace Zend::Starter;
void Mature(Garden& G,int UID) {
    for(int Day=0;Day<60 && !G.Ready(G.Current.Plants[G.PlantIndex(UID)]);++Day) {
        const auto P=G.Current.Plants[G.PlantIndex(UID)];G.Water(P.X,P.Y);G.Morning();
    }
    assert(G.Ready(G.Current.Plants[G.PlantIndex(UID)]));
}
int main() {
    assert(Profiles[0].GodotID==2 && Profiles[0].Days==3 && Profiles[1].Days==4 && Profiles[21].Days==9);
    Garden G;G.New();const auto Fresh=Encode(G.Current);State Copy;assert(Decode(Fresh,Copy)&&Encode(Copy)==Fresh);
    assert(G.Current.Coins==80 && G.Current.Plants.size()==3);
    // Same-layer occupancy and cross-layer underplanting, no planting on structures or paths.
    assert(G.PlantAt(1,-500,-400));const int Cosmos=G.Current.Plants.back().UID;
    assert(!G.PlantAt(0,-500,-400));assert(G.PlantAt(20,-500,-400));
    assert(!G.PlantAt(1,-265,246));assert(!G.CanObject(0,163,78,0));
    assert(!G.PlantAt(1,-95,-83));assert(!G.PlantAt(1,NAN,0));assert(!G.PlantAt(25,-500,-350));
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
    Garden Wild;Wild.New();assert(Wild.Gather(-520,400));assert(!Wild.Gather(-520,400));Wild.Morning();assert(Wild.Gather(-520,400));
    for(int I=0;I<3;++I){assert(Wild.Prune(-520,400,40));}
    Wild.Morning();assert(!Wild.Gather(-520,400));
    // Object transactions and moving/packing a live container never lose the plant.
    Garden Shop;Shop.New();const int Pot=Shop.Current.Props[0].UID;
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
    Garden Market;Market.New();Market.Current.Basket[1]=3;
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
    State Broken=G.Current;Broken.Plants[0].Kind=25;assert(!Decode(Encode(Broken),Copy));Broken=G.Current;Broken.Plants[0].Water=NAN;assert(!Decode(Encode(Broken),Copy));
    Broken=Shop.Current;Broken.Plants.back().Container=99999;assert(!Decode(Encode(Broken),Copy));
    // Invalid pose, duplicate pockets, impossible terrain and parser mutation coverage.
    Broken=G.Current;Broken.PlayerX=10000;assert(!Decode(Encode(Broken),Copy));
    Broken=G.Current;Broken.Terrain[0]=50;assert(!Decode(Encode(Broken),Copy));
    Garden Pocket;Pocket.New();assert(Pocket.PlantAt(20,-700,-410,Pocket.Current.Props[0].UID));
    Broken=Pocket.Current;auto Twin=Broken.Plants.back();Twin.UID=Broken.NextUID++;Broken.Plants.push_back(Twin);assert(!Decode(Encode(Broken),Copy));
    for(size_t I=0;I<Full.size();++I){auto Mutated=Full;Mutated[I]=char((I*31)%128);State Out;if(Decode(Mutated,Out)){State Again;assert(Decode(Encode(Out),Again)&&Encode(Again)==Encode(Out));}}
    for(int I=0;I<40;++I){G.Morning();}
    assert(G.History.size()==32);
    std::cout<<"Starter model: care, gathering, pruning, economy, placement, containers, terrain, undo and persistence passed.\n";
}
