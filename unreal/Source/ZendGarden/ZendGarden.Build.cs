using UnrealBuildTool;
public class ZendGarden : ModuleRules
{
    public ZendGarden(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {"Core", "CoreUObject", "Engine", "InputCore", "Json", "Slate", "SlateCore", "ProceduralMeshComponent"});
        if (Target.bBuildEditor)
            PrivateDependencyModuleNames.AddRange(new[] {"UnrealEd", "AssetRegistry", "MeshDescription", "StaticMeshDescription"});
    }
}
