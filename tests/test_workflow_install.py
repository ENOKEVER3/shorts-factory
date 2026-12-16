"""Execute the real workflow install shell with fake package commands."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class GraphicsInstallTests(unittest.TestCase):
    def run_install(self, update_failures=0, install_failures=0):
        workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/shorts.yml").read_text()
        section = workflow.split("      - name: Install free off-screen NASA globe graphics\n", 1)[1]
        block = section.split("\n      - name:", 1)[0]
        self.assertTrue(block.startswith("        run: |\n"))
        script = "\n".join(line[10:] for line in block.splitlines()[1:] if line.strip())
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            commands = {
                "timeout": '#!/bin/bash\nshift\nexec "$@"\n',
                "sudo": '#!/bin/bash\nexec "$@"\n',
                "sleep": '#!/bin/bash\necho "$*" >> "$TEST_DIR/sleeps"\n',
                "apt-get": '''#!/bin/bash
echo "$*" >> "$TEST_DIR/commands"
case " $* " in
  *" update "*) kind=update; failures=$UPDATE_FAILURES ;;
  *" install "*) kind=install; failures=$INSTALL_FAILURES ;;
  *) exit 99 ;;
esac
count=0
if [ -f "$TEST_DIR/$kind" ]; then count=$(cat "$TEST_DIR/$kind"); fi
count=$((count+1))
echo "$count" > "$TEST_DIR/$kind"
if [ "$count" -le "$failures" ]; then exit 100; fi
''',
            }
            for name, text in commands.items():
                target = directory / name
                target.write_text(text)
                target.chmod(0o755)
            env = dict(os.environ, PATH=f"{tmp}:{os.environ['PATH']}", TEST_DIR=tmp,
                       UPDATE_FAILURES=str(update_failures), INSTALL_FAILURES=str(install_failures))
            result = subprocess.run(["bash", "-e", "-o", "pipefail", "-c", script],
                                    env=env, capture_output=True, text=True, timeout=10)
            def lines(name):
                path = directory / name
                return path.read_text().splitlines() if path.exists() else []
            return result, lines("commands"), lines("sleeps")

    def test_success_stops_immediately_without_sleep(self):
        result, commands, sleeps = self.run_install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(commands, ["-o APT::Update::Error-Mode=any update -qq",
                                    "install -y -qq libegl1 libgl1 libgl1-mesa-dri"])
        self.assertEqual(sleeps, [])

    def test_temporary_mirror_failures_recover_on_third_attempt(self):
        result, commands, sleeps = self.run_install(update_failures=2)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sum("update" in command for command in commands), 3)
        self.assertEqual(sum("install" in command for command in commands), 1)
        self.assertEqual(sleeps, ["20", "20"])

    def test_temporary_install_failure_retries_both_commands(self):
        result, commands, sleeps = self.run_install(install_failures=1)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sum("update" in command for command in commands), 2)
        self.assertEqual(sum("install" in command for command in commands), 2)
        self.assertEqual(sleeps, ["20"])

    def test_persistent_mirror_failure_stops_with_error(self):
        result, commands, sleeps = self.run_install(update_failures=9)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(commands), 3)
        self.assertFalse(any("install" in command for command in commands))
        self.assertEqual(sleeps, ["20", "20"])
        self.assertIn("::error::", result.stdout)

    def test_persistent_install_failure_stops_with_error(self):
        result, commands, sleeps = self.run_install(install_failures=9)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(sum("install" in command for command in commands), 3)
        self.assertEqual(sleeps, ["20", "20"])
        self.assertIn("::error::", result.stdout)