#pragma once
#include <array>
#include <cmath>
#include <cstdint>
#include <map>

namespace Zend::Starter {
// A 4 m tile only exists where someone has worked the soil. Tile keys are
// stable across strokes, undo and reload. Grid offsets keep indices positive.
struct GroundPlan {
    enum Finish { Meadow, Soil, Gravel };
    static constexpr int Side=32, Across=32, Origin=Side*Across/2;
    static constexpr float Step=12.5f;
    using Tile=std::array<uint8_t,Side*Side>;
    std::map<int,Tile> Tiles;
    bool operator==(const GroundPlan&) const = default;
    static int Cell(float X){return int(std::floor(X/Step))+Origin;}
    static float Centre(int I){return (I-Origin+.5f)*Step;}
    static int Key(int I,int J){return I/Side+Across*(J/Side);}
    static int Offset(int I,int J){return I%Side+Side*(J%Side);}
    int Get(int I,int J) const {
        if(I<0||J<0||I>=Side*Across||J>=Side*Across)return Meadow;
        auto It=Tiles.find(Key(I,J));
        return It==Tiles.end()?0:It->second[Offset(I,J)];
    }
    int At(float X,float Y) const {return Get(Cell(X),Cell(Y));}
    void Set(int I,int J,int Value){
        auto& T=Tiles[Key(I,J)];
        T[Offset(I,J)]=uint8_t(Value);
        if(!Value&&T==Tile{})Tiles.erase(Key(I,J));
    }
};
}
