"""Run without an Unreal installation. No fixture is executed."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Tools'))
import engine


class Selection(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()

    def install(self, minor, patch):
        root = self.base/f'UE Test {minor}.{patch}'
        exe = root/'Engine/Binaries/Linux/UnrealEditor'
        exe.parent.mkdir(parents=True)
        exe.touch(mode=0o755)
        script = root/'Engine/Build/BatchFiles/Linux/Build.sh'
        script.parent.mkdir(parents=True)
        script.touch()
        (root/'Engine/Build/Build.version').write_text(json.dumps(
            dict(MajorVersion=5, MinorVersion=minor, PatchVersion=patch)))
        return root

    def test_latest_compatible_patch(self):
        a,b,c = self.install(7,1),self.install(7,10),self.install(8,1)
        self.assertEqual(engine.select('',[c,b,a],(5,7)), b)
        self.assertEqual(engine.select(str(a/'Engine'),[b],(5,7)), a)
        self.assertEqual(engine.select(str(c),[b],(5,7)), c)

    def test_registered_engines_and_invalid_registry(self):
        root = self.install(9,0)
        config = self.base/'Install.ini'
        config.write_text('[Installations]\nUE_5.9='+str(root)+'\n')
        self.assertEqual(engine.registered(config), [root])
        self.assertEqual(engine.select(str(root),engine.registered(config),(5,7)),root)
        with self.assertRaisesRegex(ValueError, '5.9.0'):
            engine.select('',engine.registered(config),(5,7))
        config.write_text('[broken')
        self.assertEqual(engine.registered(config), [])

    def test_no_silent_version_switch(self):
        with self.assertRaisesRegex(ValueError,'Detected installations'):
            engine.select('',[self.install(6,1)],(5,7))

    def test_ignore_incomplete_install(self):
        root = self.install(7,1)
        (root/'Engine/Binaries/Linux/UnrealEditor').chmod(0o600)
        with self.assertRaises(ValueError):
            engine.select('',[root],(5,7))
        with self.assertRaises(ValueError):
            engine.select(str(root),[],(5,7))


if __name__ == '__main__':
    unittest.main()
