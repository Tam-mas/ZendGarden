#include "../Source/ZendGarden/GardenState.h"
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
}
