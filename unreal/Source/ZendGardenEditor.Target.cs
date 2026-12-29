using UnrealBuildTool;
public class ZendGardenEditorTarget : TargetRules
{
    public ZendGardenEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("ZendGarden");
    }
}
