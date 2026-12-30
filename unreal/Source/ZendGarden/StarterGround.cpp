#include "StarterCharacter.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

void AStarterCharacter::SyncBeds(){
    using Plan=Zend::Starter::GroundPlan;
    const auto& Ground=Garden.Current.Ground;
    if(MountedGround==Ground)return;
    for(const auto& O:Garden.Current.Props){
        if(bool(MountedGround.At(O.X,O.Y))!=bool(Ground.At(O.X,O.Y)))PropsReady=false;
    }
    // Corners sample adjoining tiles. Refresh both sides of a changed seam.
    TSet<int> ChangedKeys;
    auto Mark=[&](int Key){
        for(int DY=-1;DY<=1;++DY)for(int DX=-1;DX<=1;++DX)
            ChangedKeys.Add(Key+DX+DY*Plan::Across);
    };
    for(const auto& [Key,Tile]:MountedGround.Tiles)if(!Ground.Tiles.contains(Key)){
        BedTiles.FindChecked(Key)->DestroyComponent();BedTiles.Remove(Key);Mark(Key);
    }
    for(const auto& [Key,Tile]:Ground.Tiles){
        auto Previous=MountedGround.Tiles.find(Key);
        if(Previous==MountedGround.Tiles.end()||Tile!=Previous->second)Mark(Key);
    }
    for(int Key:ChangedKeys){
        if(!Ground.Tiles.contains(Key))continue;
        auto& Mesh=BedTiles.FindOrAdd(Key);
        if(!Mesh){
            Mesh=NewObject<UProceduralMeshComponent>(WorldActor);
            WorldActor->AddInstanceComponent(Mesh);
            Mesh->SetupAttachment(WorldActor->GetRootComponent());
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetCastShadow(false);
            Mesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_Loam.M_Loam")));
            Mesh->SetMaterial(1,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/InSeason/M_Gravel.M_Gravel")));
            Mesh->RegisterComponent();
        }
        const int X=(Key%Plan::Across)*Plan::Side,Y=(Key/Plan::Across)*Plan::Side;
        TArray<FVector> Points,Normals;
        TArray<FVector2D> UV;
        TArray<FColor> Colours;
        TArray<FProcMeshTangent> Tangents;
        TArray<int32> Faces[2];
        // Smooth along the outline, including where soil meets gravel.
        // Carry a margin for every averaging pass so adjacent tiles agree
        // exactly. Keep three-way junctions and diagonal contacts fixed.
        constexpr int Passes=4,GridStride=Plan::Side+1+2*Passes;
        struct Corner { int Edges[4],Count=0;bool Interior=false; };
        TArray<Corner> Links;
        Links.SetNum(GridStride*GridStride);
        TArray<FVector2f> Offset[2];
        for(auto& Row:Offset)Row.Init(FVector2f::ZeroVector,GridStride*GridStride);
        auto Index=[&](int I,int J){return (J-Y+Passes)*GridStride+(I-X+Passes);};
        for(int J=Y-Passes+1;J<Y+Plan::Side+Passes;++J)
        for(int I=X-Passes+1;I<X+Plan::Side+Passes;++I){
            auto& Link=Links[Index(I,J)];
            const int A=Ground.Get(I-1,J-1),B=Ground.Get(I,J-1),C=Ground.Get(I,J),D=Ground.Get(I-1,J);
            Link.Interior=A&&B&&C&&D;
            if(A!=B)Link.Edges[Link.Count++]=-GridStride;
            if(B!=C)Link.Edges[Link.Count++]=1;
            if(C!=D)Link.Edges[Link.Count++]=GridStride;
            if(D!=A)Link.Edges[Link.Count++]=-1;
        }
        for(int Pass=0;Pass<Passes;++Pass){
            const auto& In=Offset[Pass%2];
            auto& Out=Offset[1-Pass%2];
            for(int K=0;K<Links.Num();++K){
                const auto& Link=Links[K];
                if(Link.Count!=2)continue;
                FVector2f Delta=In[K]*.5f;
                for(int N=0;N<2;++N){
                    const int D=Link.Edges[N];
                    Delta+=(In[K+D]+FVector2f(D%GridStride,D/GridStride))*.25f;
                }
                Out[K]=FVector2f(FMath::Clamp(Delta.X,-.46f,.46f),FMath::Clamp(Delta.Y,-.46f,.46f));
            }
        }
        for(int J=Y;J<=Y+Plan::Side;++J)for(int I=X;I<=X+Plan::Side;++I){
            const int K=Index(I,J);
            const auto Shift=Offset[Passes%2][K];
            const float U=(I-Plan::Origin+Shift.X)*Plan::Step,V=(J-Plan::Origin+Shift.Y)*Plan::Step;
            const bool Interior=Links[K].Interior;
            Points.Emplace(U,V,Interior?1.6:.35);
            Normals.Add(FVector::UpVector);UV.Emplace(U*.008,V*.008);
            Colours.Add(Interior?FColor::White:FColor(211,199,175));Tangents.Emplace(1,0,0);
            const int Material=Ground.Get(I,J);
            if(Material&&I<X+Plan::Side&&J<Y+Plan::Side){
                const int A=Points.Num()-1,B=A+Plan::Side+1;
                Faces[Material-1].Append({A,B,B+1,A,B+1,A+1});
            }
        }
        for(int M=0;M<2;++M){
            if(Faces[M].Num())Mesh->CreateMeshSection(M,Points,Faces[M],Normals,UV,Colours,Tangents,false);
            else Mesh->ClearMeshSection(M);
        }
    }
    MountedGround=Ground;
}
