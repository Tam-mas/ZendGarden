"""Run in the UE5 editor after Import Into Level. Leave the level unsaved for review."""
import unreal as ue

actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
level = actors.get_all_level_actors()


def named(label):
    matches = [a for a in level if a.get_actor_label() == label]
    if len(matches) != 1:
        raise RuntimeError(f"Expected one {label} actor. Import the GLB into an empty level keeping the hierarchy.")
    return matches[0]


court = named("Paving")
_, extent = court.get_actor_bounds(False)
if abs(extent.x-1000) > 10 or abs(extent.y-1000) > 10:
    raise RuntimeError("Check import units. The garden must be 2000 cm wide and deep.")
for i in range(6):
    named(f"Limb{i}")
    named(f"Leaves{i}")


def add(kind, label, location, rotation):
    label = "InSeason_" + label
    if any(a.get_actor_label() == label for a in level):
        return named(label)
    actor = actors.spawn_actor_from_class(kind, ue.Vector(*location), rotation)
    actor.set_actor_label(label)
    return actor


# The glTF forward vector -Z maps to +X with the default Interchange conversion.
view = ue.Rotator(pitch=-2.58, yaw=0, roll=0)
camera = add(ue.CameraActor, "Bench", (-697, 0, 123), view)
camera.get_component_by_class(ue.CameraComponent).set_field_of_view(86.78)
sun = add(ue.DirectionalLight, "Sun", (0,0,800), ue.Rotator(pitch=-17,yaw=-149,roll=0))
sun.get_component_by_class(ue.DirectionalLightComponent).set_editor_property("atmosphere_sun_light", True)
add(ue.SkyAtmosphere, "Sky", (0,0,0), ue.Rotator())
add(ue.SkyLight, "Skylight", (0,0,300), ue.Rotator())
add(ue.ExponentialHeightFog, "Mist", (0,0,0), ue.Rotator())
ue.get_editor_subsystem(ue.UnrealEditorSubsystem).set_level_viewport_camera_info(camera.get_actor_location(), view)
ue.log("Check the bench framing and save the comparison level when satisfied.")
