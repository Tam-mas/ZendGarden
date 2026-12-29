#include "../Source/ZendGarden/PlotFile.h"
#include <cassert>
int main() {
    Zend::Garden g;
    assert(!g.Plant(-95,-83,0));
    assert(!g.Plant(0,182,2));
    assert(!g.Plant(0,0,-1));
    assert(g.Plant(-300,-160,1));
    assert(g.Plant(-300,-110,2,false));
    assert(!g.Plant(-300,-110,2));
    assert(g.Undo() && g.Current.Flowers.empty());
    assert(g.Plant(-300,-160,1) && g.Plant(-300,-110,2));
    assert(g.Water(-300,-140) && !g.Water(-300,-140));
    g.Morning();
    assert(g.Current.Flowers[1].Growth>.63f && !g.Current.Flowers[0].Watered);
    assert(g.Lift(-300,-160) && g.Undo() && g.Current.Flowers.size()==2);
    assert(g.Perch()==0 && g.Prune(0) && g.Perch()==1 && !g.Prune(0));
    assert(g.Prune(1) && g.Prune(2) && g.Prune(3) && g.Perch()==-1);
    assert(g.Undo() && g.Perch()==3);
    for (int i=0;i<11;i++) g.Morning();
    assert(g.Current.Day==13 && g.Current.Season==1);
    for (int i=0;i<40;i++) g.Morning();
    assert(g.History.size()==32 && g.Current.Flowers[0].Growth==1.f);
    assert(!g.Plant(NAN,0,0));
    float along[]={300,300,300,300}, side[]={0,10,45,20};
    assert(g.Aim(along,side,-1)==3);
    g.Current.Cut=0;
    assert(g.Aim(along,side,-1)==0);
    g.Prune(0);
    assert(g.Aim(along,side,-1)==1);
    g.Current.Dusk=true;
    g.Current.Rain=true;
    const auto bytes=Zend::Encode(g.Current);
    Zend::Plot copy;
    assert(Zend::Decode(bytes,copy) && Zend::Encode(copy)==bytes);
    for (const std::string bad : {"", "INSEASON 1 1 0 0 0 16 0", "INSEASON 1 1 0 0 0 0 257",
            "INSEASON 1 1 0 0 0 0 1\n0 0 9 1 1", "INSEASON 1 1 0 0 0 0 1\n-95 -83 1 1 1"})
        assert(!Zend::Decode(bad,copy) && Zend::Encode(copy)==bytes);
    assert(!Zend::Decode(bytes+"junk",copy));
    assert(!Zend::Decode(bytes.substr(0,bytes.size()-3),copy));

    Zend::Garden full;
    for (int x=-900; x<=900; x+=29)
        for (int y=-900; y<=900; y+=29)
            full.Plant(x,y,3,!full.Current.Flowers.size());
    assert(full.Current.Flowers.size()==Zend::Garden::Capacity);
    assert(Zend::Decode(Zend::Encode(full.Current),copy));
    assert(full.Undo() && full.Current.Flowers.empty());
    Zend::Garden sweep;
    assert(sweep.Sweep(-600,-300,-300,-300,4,true));
    assert(sweep.Current.Flowers.size()>=8);
    assert(sweep.Sweep(-300,-300,-200,-300,4,false));
    assert(sweep.History.size()==1 && sweep.Undo() && sweep.Current.Flowers.empty());
    assert(sweep.Sweep(-600,-300,-300,-300,4,true));
    assert(sweep.Sweep(-600,-300,-300,-300,0,true,true));
    for (const auto& flower:sweep.Current.Flowers) assert(flower.Watered);
    assert(sweep.Undo());
    for (const auto& flower:sweep.Current.Flowers) assert(!flower.Watered);
    const auto history=sweep.History.size();
    assert(!sweep.Sweep(NAN,0,0,0,0,true));
    assert(!sweep.Sweep(-5000,0,5000,0,0,true));
    assert(sweep.History.size()==history);
    Zend::Garden sixthSeed;
    assert(sixthSeed.Sweep(-600,-500,-400,-500,5,true));
    for (const auto& f:sixthSeed.Current.Flowers) assert(f.Kind==5 && !f.Watered);
    assert(sixthSeed.Sweep(-600,-500,-400,-500,5,true,true));
    for (const auto& f:sixthSeed.Current.Flowers) assert(f.Watered);
    assert(Zend::BirdDisturbed(false,-95,-83,false));
    assert(Zend::BirdDisturbed(true,-95+220,-83,false));
    assert(!Zend::BirdDisturbed(false,-95+220,-83,false));
    assert(!Zend::BirdDisturbed(true,-95+280,-83,false));
    assert(!Zend::BirdDisturbed(true,-95,-83,true));
    Zend::Garden moving;
    assert(moving.Plant(-400,-300,4) && moving.Water(-400,-300));
    assert(moving.Plant(-300,-300,1));
    const auto original=Zend::Encode(moving.Current);
    const auto historyBeforeMove=moving.History.size();
    assert(!moving.Move(0,-300,-300) && !moving.Move(0,-95,-83));
    assert(!moving.Move(-1,-600,-300) && !moving.Move(2,-600,-300));
    assert(!moving.Move(0,NAN,-300) && !moving.Move(0,-400,-300));
    assert(moving.History.size()==historyBeforeMove && Zend::Encode(moving.Current)==original);
    assert(moving.Move(0,-500,-300));
    assert(moving.Current.Flowers[0].Watered && moving.Current.Flowers[0].Growth==.28f);
    assert(Zend::Decode(Zend::Encode(moving.Current),copy));
    assert(moving.Undo() && Zend::Encode(moving.Current)==original);
    // All catalogue species use the same persisted growth clock, with three authored forms.
    for (int kind=0;kind<Zend::PlantCount;++kind) {
        Zend::Garden stages;
        assert(stages.Plant(-330,-120,kind));
        assert(Zend::GrowthStage(stages.Current.Flowers[0].Growth)==0);
        assert(Zend::PlantBatch(kind,.28f)==kind*3);
        assert(std::abs(Zend::NextGrowth(stages.Current.Flowers[0],false)-.46f)<.0001f);
        for (int stage=1;stage<=2;++stage) {
            assert(stages.Water(-330,-120));
            const auto before=Zend::Encode(stages.Current);
            const float forecast=Zend::NextGrowth(stages.Current.Flowers[0],false);
            stages.Morning();
            const auto after=Zend::Encode(stages.Current);
            assert(stages.Current.Flowers[0].Growth==forecast);
            assert(Zend::GrowthStage(forecast)==stage);
            assert(Zend::PlantBatch(kind,forecast)==kind*3+stage);
            assert(stages.Undo() && Zend::Encode(stages.Current)==before);
            stages.Morning();
            assert(Zend::Encode(stages.Current)==after);
            assert(Zend::Decode(after,copy) && Zend::Encode(copy)==after);
        }
        assert(Zend::NextGrowth(stages.Current.Flowers[0],true)==1.f);
        assert(stages.Move(0,-400,-120) && stages.Current.Flowers[0].Growth==1.f);
        assert(stages.Undo() && stages.Current.Flowers[0].Growth==1.f);
    }
    assert(Zend::GrowthStage(.4999f)==0 && Zend::GrowthStage(.5f)==1);
    assert(Zend::GrowthStage(.8499f)==1 && Zend::GrowthStage(.85f)==2);
    Zend::Garden legacy;
    assert(Zend::Decode("INSEASON 1 1 0 0 0 0 1\n-330 -120 4 .28 0",legacy.Current));
    assert(!legacy.Plant(-600,-120,Zend::PlantCount));
    assert(legacy.Plant(-600,-120,24));
    assert(Zend::Decode(Zend::Encode(legacy.Current),copy) && copy.Flowers.back().Kind==24);
    Zend::GrowthMotion motion;
    motion.Snap(legacy.Current.Flowers);
    legacy.Water(-330,-120); legacy.Morning();
    motion.Begin(legacy.Current.Flowers);
    float previous=motion.Shown[0];
    bool crossed=false;
    for (int frame=0;frame<360;++frame) {
        motion.Advance(1.f/60);
        assert(motion.Shown[0]>=previous && motion.Shown[0]-previous<.003f);
        const auto weights=Zend::GrowthWeights(motion.Shown[0]);
        assert(std::abs(weights[0]+weights[1]+weights[2]-1)<.00001f);
        if (weights[0]>0 && weights[1]>0) crossed=true;
        previous=motion.Shown[0];
    }
    motion.Advance(.01f);
    assert(!motion.Active && crossed && motion.Shown[0]==legacy.Current.Flowers[0].Growth);
    for (int step=0;step<=1000;++step) {
        auto w=Zend::GrowthWeights(step/1000.f);
        for (float v:w) assert(v>=0 && v<=1);
        assert(std::abs(w[0]+w[1]+w[2]-1)<.00001f);
    }
    // Retargeting while growing starts at the displayed form; animation never edits save data.
    motion.Snap(legacy.Current.Flowers);
    legacy.Water(-330,-120);legacy.Morning();motion.Begin(legacy.Current.Flowers);
    const auto savedDuringAnimation=Zend::Encode(legacy.Current);
    motion.Advance(2);
    assert(Zend::Encode(legacy.Current)==savedDuringAnimation);
    const auto midway=motion.Shown;
    legacy.Morning();motion.Begin(legacy.Current.Flowers);
    assert(motion.Shown==midway && motion.From==midway);
    motion.Advance(9);
    assert(!motion.Active && motion.Shown[0]==legacy.Current.Flowers[0].Growth);
    assert(legacy.Undo());motion.Snap(legacy.Current.Flowers);
    assert(!motion.Active && motion.Shown[0]==legacy.Current.Flowers[0].Growth);
    auto beforeMotion=motion.Shown;
    motion.Begin(legacy.Current.Flowers);motion.Advance(NAN);
    assert(motion.Shown==beforeMotion);
    Zend::Garden weather;
    weather.Current.Rain=true;
    assert(weather.Plant(-315.15f,-110.1f,4));
    assert(weather.Current.Flowers[0].Watered);
    weather.Morning();
    assert(weather.Current.Flowers[0].Growth>.63f);
    assert(Zend::Decode(Zend::Encode(weather.Current),copy));
    assert(copy.Flowers[0].X==weather.Current.Flowers[0].X);
    for (int i=0;i<47;i++) weather.Morning();
    assert(weather.Current.Season==0 && weather.Current.Day==49);
}
