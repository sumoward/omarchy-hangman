import os
import subprocess
import tempfile
import unittest
from pathlib import Path


LAUNCHER = Path(__file__).resolve().parents[1] / "scripts" / "launch.sh"


class TestLauncher(unittest.TestCase):
    def test_launcher_forwards_arguments_without_reinterpreting_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            python = directory / "python3"
            python.write_text("#!/bin/bash\nprintf '%s\\0' \"$@\"\n", encoding="utf-8")
            python.chmod(0o755)
            terminal = directory / "test terminal"
            terminal.write_text(
                '#!/bin/bash\n[[ "$1" == -e ]] || exit 2\nshift\nexec "$@"\n',
                encoding="utf-8",
            )
            terminal.chmod(0o755)
            env = {
                **os.environ,
                "PATH": f"{directory}{os.pathsep}{os.environ['PATH']}",
                "TERMINAL": str(terminal),
            }
            for args, suffix in (
                ([], b"\n"),
                (["--category", "two words", "", "quote's", "écho"], b"\n"),
                (["--demo", "--category", "animals", "--seed", "10"], b""),
                (["-h"], b""),
                (["--help"], b""),
            ):
                with self.subTest(args=args):
                    result = subprocess.run(
                        [str(LAUNCHER), *args], cwd=directory, env=env,
                        input=b"\n", capture_output=True, check=False,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    expected = b"".join(os.fsencode(arg) + b"\0" for arg in ["-m", "omarchy_hangman", *args])
                    self.assertEqual(result.stdout, expected + suffix)
