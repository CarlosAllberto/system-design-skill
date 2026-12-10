"""Testes do sd.py: python3 -I scripts/test_sd.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SD = Path(__file__).resolve().parent / "sd.py"

JS = """// cabeçalho
// mais um comentário
// e outro

const usersRepo = {
  async insert(user) {
    return db.query('insert into users values ($1)', [user]);
  },
};

function createUser(req, res) {
  return usersRepo.insert(req.body);
}
"""


def run(cwd, *args):
    return subprocess.run([sys.executable, "-I", str(SD), *args], cwd=cwd, capture_output=True, text=True)


class SdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "src").mkdir()
        (self.root / "src" / "users.js").write_text(JS, encoding="utf-8")
        (self.root / "package.json").write_text(json.dumps({"dependencies": {"pg": "^8.0.0", "express": "^4"}}))
        (self.root / "package-lock.json").write_text(json.dumps({"packages": {"": {}, "node_modules/pg": {"version": "8.0.0"}}}))
        r = run(self.root, "init")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.map = self.root / ".system-design" / "map.json"
        self.map.write_text(json.dumps({
            "project": {"name": "t"},
            "nodes": [{"id": "api", "label": "API", "type": "service", "tech": "express"}],
            "flows": [{"id": "create-user", "label": "Criar usuário", "steps": [
                # código desceu 3 linhas: insert está na 6, createUser na 11
                {"id": "repo", "label": "Repo", "summary": "s", "file": "src/users.js", "lines": "3-5", "symbol": "usersRepo.insert"},
                {"id": "ctl", "label": "Ctl", "summary": "s", "file": "src/users.js", "lines": "8-10", "symbol": "createUser"},
            ]}],
        }))

    def tearDown(self):
        self.tmp.cleanup()

    def test_check_and_fix(self):
        r = run(self.root, "check")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passo repo: src/users.js linhas 3-5 → 6-8", r.stdout)
        self.assertIn("passo ctl: src/users.js linhas 8-10 → 11-13", r.stdout)
        self.assertIn("possível componente fora do mapa: pg (package.json)", r.stdout)
        self.assertIn("sem varredura de CVEs", r.stdout)
        self.assertNotIn("express (", r.stdout)
        r = run(self.root, "check", "--fix")
        self.assertIn("corrigido: fluxo create-user, passo repo", r.stdout)
        steps = json.loads(self.map.read_text())["flows"][0]["steps"]
        self.assertEqual([s["lines"] for s in steps], ["6-8", "11-13"])
        self.assertTrue((self.root / ".system-design" / "index.html").exists())
        r = run(self.root, "check")
        self.assertNotIn("linhas", r.stdout)

    def test_init_twice_keeps_map(self):
        before = self.map.read_text()
        r = run(self.root, "init")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.map.read_text(), before)
        skill = json.loads((self.root / ".system-design" / "skill.json").read_text())
        self.assertEqual(skill["source"], str(SD))

    def test_warns_loose_recommendation(self):
        m = json.loads(self.map.read_text())
        m["recommendations"] = {"nodes": [
            {"id": "solta", "label": "S", "type": "service"},
            {"id": "plano", "label": "P", "type": "service", "improves": ["api"]},
        ]}
        self.map.write_text(json.dumps(m))
        out = run(self.root, "build")
        out = out.stdout + out.stderr
        self.assertIn("recomendação solta: sem conexão", out)
        self.assertNotIn("recomendação plano: sem conexão", out)

    def test_journey_refs(self):
        m = json.loads(self.map.read_text())
        m["journeys"] = [{"id": "j", "label": "J", "steps": [
            {"id": "a", "label": "A", "type": "user"},
            {"id": "b", "label": "B", "type": "system", "flow": "create-user", "flow_step": "nao-existe", "node": "api"},
            {"id": "c", "label": "C", "type": "outro", "flow": "sumiu"},
        ], "edges": [{"from": "a", "to": "zz"}]}]
        self.map.write_text(json.dumps(m))
        out = run(self.root, "build")
        text = out.stdout + out.stderr
        self.assertIn("flow_step 'nao-existe' não existe no fluxo create-user", text)
        self.assertIn("flow 'sumiu' não é um fluxo de código", text)
        self.assertIn("type 'outro' desconhecido", text)
        self.assertIn("etapa 'zz' não existe", text)
        self.assertNotEqual(out.returncode, 0)

    def test_journey_area_coverage(self):
        for a in ("tasks", "crm", "landing"):
            (self.root / "src" / "features" / a).mkdir(parents=True)
        m = json.loads(self.map.read_text())
        m["journeys"] = [{"id": "j", "label": "J", "areas": ["tasks"], "steps": [{"id": "a", "label": "A", "type": "user"}]}]
        self.map.write_text(json.dumps(m))
        out = run(self.root, "check").stdout
        self.assertIn("área sem jornada (src/features): crm, landing", out)
        m["journey_skip"] = {"crm": "x", "landing": "página de marketing"}
        self.map.write_text(json.dumps(m))
        self.assertNotIn("área sem jornada", run(self.root, "check").stdout)

    def test_demo(self):
        demo = self.root / "demo"
        r = run(self.root, "demo", "--dir", str(demo), "--no-serve")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((demo / ".system-design" / "index.html").exists())
        self.assertFalse((demo / "AGENTS.md").exists())
        r = subprocess.run([sys.executable, "-I", str(demo / ".system-design" / "sd.py"), "check"], cwd=demo, capture_output=True, text=True)
        self.assertNotIn("área sem jornada", r.stdout)
        self.assertNotIn("arquivo não encontrado", r.stdout)
        self.assertNotEqual(run(self.root, "demo", "--dir", str(demo), "--no-serve").returncode, 0)  # pasta não vazia

    def test_version(self):
        self.assertTrue(run(self.root, "version").stdout.startswith("system-design "))


class SkillTest(unittest.TestCase):
    def test_frontmatter_values_are_valid_yaml(self):
        # an unquoted ": " or " #" breaks the YAML and `npx skills add` finds no skill
        head = (SD.parent.parent / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        for line in head.strip().splitlines():
            value = line.split(": ", 1)[1]
            if not value.startswith('"'):
                self.assertNotIn(": ", value)
                self.assertNotIn(" #", value)


if __name__ == "__main__":
    unittest.main()
