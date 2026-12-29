using UnrealBuildTool;
public class ZendGardenTarget : TargetRules
{
    public ZendGardenTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("ZendGarden");
    }
}
