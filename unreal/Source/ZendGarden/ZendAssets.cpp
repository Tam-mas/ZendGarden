#include "ZendAssets.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#if WITH_EDITOR
#include "AssetRegistry/AssetRegistryModule.h"
#include "MeshDescription.h"
#include "Shoots.h"
#include "PlantCatalogue.h"
#include "StaticMeshAttributes.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "UObject/Package.h"
#endif

UStaticMesh* UZendAssets::ImportGardenMesh(const FString& Key, UMaterialInterface* Surface)
{
#if WITH_EDITOR
    if (!Surface || Key.IsEmpty()) return nullptr;
    for (TCHAR Letter : Key) if (!FChar::IsAlnum(Letter)) return nullptr;
    const FString File = FPaths::ProjectDir() / TEXT("Authoring/SourceArt") / (Key + TEXT(".zmesh"));
    TArray<uint8> Encoded, Raw;
    if (!FFileHelper::LoadFileToArray(Encoded,*File) || Encoded.Num()<5) return nullptr;
    int32 Size;
    FMemory::Memcpy(&Size,Encoded.GetData(),4);
    if (Size<8 || Size>128*1024*1024) return nullptr;
    Raw.SetNumUninitialized(Size);
    if (!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Size,Encoded.GetData()+4,Encoded.Num()-4)) return nullptr;
    int32 N, Count;
    FMemory::Memcpy(&N,Raw.GetData(),4);
    FMemory::Memcpy(&Count,Raw.GetData()+4,4);
    if (N<=0 || Count<=0 || Count%3 || Size!=8+44LL*N+4LL*Count) return nullptr;
    const float* V=reinterpret_cast<const float*>(Raw.GetData()+8);
    const uint32* Index=reinterpret_cast<const uint32*>(V+11*N);
    FMeshDescription Desc;
    FStaticMeshAttributes A(Desc);
    A.Register();
    auto P=A.GetVertexPositions();
    auto UV=A.GetVertexInstanceUVs();
    auto Normal=A.GetVertexInstanceNormals();
    auto Color=A.GetVertexInstanceColors();
    // Optional per-vertex shoot membership is separate from texture mapping.
    const FString Groups=FPaths::ProjectDir()/TEXT("Authoring/Shoots")/(Key+TEXT(".shoot"));
    TArray<uint8> Tags;
    if (FPaths::FileExists(Groups))
    {
        Tags.SetNumUninitialized(N);
        if (!FFileHelper::LoadFileToArray(Encoded,*Groups) ||
            !FCompression::UncompressMemory(NAME_Zlib,Tags.GetData(),N,Encoded.GetData(),Encoded.Num())) return nullptr;
    }
    // Bake the coordinate along each independently removable shoot once.
    // This keeps pruning independent of wind, world rotation and plant scale.
    TArray<float> Along;
    if (!Tags.IsEmpty())
    {
        using namespace Zend::Starter;
        FString Form=Key;
        for (const TCHAR* Layer:{TEXT("PeelFar"),TEXT("Peel"),TEXT("Floret"),TEXT("Stem"),TEXT("Leaf")})
            if (Form.RemoveFromEnd(Layer)) break;
        const int Forms=(UE_ARRAY_COUNT(ShootOffset)-1)/2;
        const bool Alternate=Form.RemoveFromEnd(TEXT("Crown"));
        int Kind=0;
        while (Kind<Forms && Form!=UTF8_TO_TCHAR(Zend::PlantKeys[Kind])) ++Kind;
        if (Kind==Forms) return nullptr;
        Kind+=Alternate?Forms:0;
        Along.SetNumZeroed(N);
        for (int I=0; I<N; ++I) if (Tags[I])
        {
            const int Slot=ShootOffset[Kind]+Tags[I]-1;
            if (Slot>=ShootOffset[Kind+1]) return nullptr;
            const Shoot& ShootLine=Shoots[Slot];
            auto Point=[](const float* A0){ return FVector3f(A0[0],A0[1],A0[2]); };
            const FVector3f Base=Point(ShootLine.Base), Axis=Point(ShootLine.Tip)-Base;
            const float* B=V+I*11;
            const FVector3f Local=FVector3f(B[1],B[0],B[2])*100.f;
            Along[I]=FVector3f::DotProduct(Local-Base,Axis)/FMath::Max(.00001f,Axis.SizeSquared());
        }
    }
    UV.SetNumChannels(Tags.IsEmpty()?1:2);
    const FPolygonGroupID Group=Desc.CreatePolygonGroup();
    A.GetPolygonGroupMaterialSlotNames()[Group]=FName(TEXT("Garden"));
    Desc.ReserveNewVertices(N);
    Desc.ReserveNewVertexInstances(Count);
    Desc.ReserveNewTriangles(Count/3);
    for (int32 I=0; I<N; ++I)
    {
        const float* B=V+I*11;
        P[Desc.CreateVertex()]=FVector3f(B[1],B[0],B[2])*100.f;
    }
    // Mirroring right/forward also changes the winding from CCW to Unreal's clockwise.
    for (int32 J=0; J<Count; J+=3)
    {
        TArray<FVertexInstanceID,TInlineAllocator<3>> Corners;
        for (int32 K=0; K<3; K++)
        {
            const uint32 I=Index[J+K];
            if (I>=uint32(N)) return nullptr;
            const float* B=V+11*I;
            FVertexInstanceID C=Desc.CreateVertexInstance(FVertexID(int32(I)));
            Normal[C]=FVector3f(B[4],B[3],B[5]).GetSafeNormal();
            UV.Set(C,0,FVector2f(B[6],B[7]));
            if (!Tags.IsEmpty()) UV.Set(C,1,FVector2f(Tags[I],Along[I]));
            Color[C]=FVector4f(B[8],B[9],B[10],FMath::Clamp(B[2]*2.5f,0.f,1.f));
            Corners.Add(C);
        }
        Desc.CreateTriangle(Group,Corners);
    }
    const FString PackageName=TEXT("/Game/InSeason/SM_")+Key;
    UPackage* Package=CreatePackage(*PackageName);
    Package->FullyLoad();
    const FName AssetName(*(TEXT("SM_")+Key));
    UStaticMesh* Mesh=FindObject<UStaticMesh>(Package,*AssetName.ToString());
    const bool Fresh=!Mesh;
    if (Fresh) Mesh=NewObject<UStaticMesh>(Package,AssetName,RF_Public|RF_Standalone);
    Mesh->SetNumSourceModels(1);
    FMeshBuildSettings& Settings=Mesh->GetSourceModel(0).BuildSettings;
    Settings.bRecomputeNormals=false;
    Settings.bRecomputeTangents=true;
    Settings.bGenerateLightmapUVs=false;
    Settings.bRemoveDegenerates=true;
    Settings.bUseFullPrecisionUVs=true;
    Settings.DistanceFieldResolutionScale=Key.Contains(TEXT("Leaf")) || Key.StartsWith(TEXT("Meadow")) || Key.StartsWith(TEXT("Distant")) || Key.StartsWith(TEXT("Valley")) ? 0.f : .5f;
    Mesh->GetStaticMaterials().Reset();
    Mesh->GetStaticMaterials().Emplace(Surface,FName(TEXT("Garden")),FName(TEXT("Garden")));
    Mesh->CreateMeshDescription(0,MoveTemp(Desc));
    Mesh->CommitMeshDescription(0);
    Mesh->Build(false);
    if (Fresh) FAssetRegistryModule::AssetCreated(Mesh);
    Mesh->MarkPackageDirty();
    return Mesh;
#else
    return nullptr;
#endif
}
