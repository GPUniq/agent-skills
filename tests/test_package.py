"""Validate the distribution using only the Python standard library."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class Package(unittest.TestCase):
    def test_standalone_skills(self):
        folders = {d.name for d in SKILLS.iterdir() if d.is_dir()}
        index = (ROOT / "README.md").read_text()
        self.assertEqual(folders, set(re.findall(r"\]\(skills/([a-z0-9-]+)\)", index)))
        for name in folders:
            with self.subTest(skill=name):
                folder = SKILLS / name
                self.assertRegex(name, r"^gpuniq-[a-z0-9]+(?:-[a-z0-9]+)*$")
                doc = (folder / "SKILL.md").read_text()
                _, header, body = doc.split("---\n", 2)
                fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
                self.assertEqual(name, fields["name"])
                self.assertTrue(1 <= len(json.loads(fields["description"])) <= 1024)
                self.assertIn("$" + name + " ", (folder / "agents/openai.yaml").read_text())
                self.assertNotIn("higgsfield", doc.lower())
                for path in re.findall(r"\]\(([^)]+)\)", body):
                    if path.startswith("https://"):
                        continue
                    target = (folder / path).resolve()
                    self.assertTrue(target.is_relative_to(folder) and target.is_file(), path)
                for resource in list(folder.glob("references/*")) + list(folder.glob("scripts/*.py")):
                    self.assertIn(resource.relative_to(folder).as_posix(), body)
                if (folder / "LICENSE").exists():
                    self.assertEqual((folder / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_manifests_resolve(self):
        versions = set()
        for client in ("claude", "codex", "cursor"):
            manifest = load(f".{client}-plugin/plugin.json")
            self.assertEqual(manifest["name"], "gpuniq")
            self.assertEqual(manifest["repository"], "https://github.com/GPUniq/agent-skills")
            versions.add(manifest["version"])
            self.assertEqual((ROOT / manifest.get("skills", "skills")).resolve(), SKILLS)
            config = load(manifest.get("mcpServers", ".mcp.json"))
            server, = config["mcpServers"].values()
            self.assertEqual(server["url"], "https://api.gpuniq.com/mcp/account")
            self.assertFalse({"headers", "env", "command", "args"} & server.keys())
            self.assertNotIn("hooks", manifest)
        self.assertEqual(len(versions), 1)
        self.assertIn("agent-skills@v" + versions.pop(), (ROOT / "README.md").read_text())
        for client in (".claude-plugin", ".agents/plugins"):
            entry, = load(f"{client}/marketplace.json")["plugins"]
            source = entry["source"]
            self.assertEqual((ROOT / (source if isinstance(source, str) else source["path"])).resolve(), ROOT)

    def test_oauth(self):
        server = load("openai.mcp.json")["mcpServers"]["gpuniq-account"]
        auth = server["extensions"]["com.openai"]["auth"]
        self.assertEqual(auth["type"], "oauth")
        self.assertEqual(auth["client"], {"mode": "dcr"})
        for key, path in (("authorization", "authorize"), ("token", "token"), ("registration", "register")):
            self.assertEqual(auth[key + "Url"], "https://api.gpuniq.com/v1/oauth/" + path)
