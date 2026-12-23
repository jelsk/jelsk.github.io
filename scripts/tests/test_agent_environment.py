"""Use synthetic files in disposable repositories. No publication or external URLs."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_publication import check_index, check_site, inspect
from validate_agents import check_agents
from validate_content import check_repositories, inventory
from validate_links import check_links


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)

    def write(self, name, text):
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path


class AgentTests(Workspace):
    def setUp(self):
        super().setUp()
        self.write("AGENTS.md", "| 요청 | [demo](.agents/skills/demo/SKILL.md) |\n"
                   "[review](.codex/agents/review.toml)")
        self.write("CLAUDE.md", "@AGENTS.md")
        self.skill = self.write(".agents/skills/demo/SKILL.md",
                                "---\nname: demo\ndescription: sample\n---\n# Instructions")
        self.ui = self.write(".agents/skills/demo/agents/openai.yaml",
                             "interface:\n  display_name: demo\n  short_description: test\n"
                             "  default_prompt: '$demo review'")
        self.agent = self.write(".codex/agents/review.toml",
                                'name="review"\ndescription="test"\nsandbox_mode="read-only"\n'
                                'developer_instructions="Inspect .agents/skills/demo/SKILL.md"')
        self.assertEqual(check_agents(), [])

    def test_absent_skill(self):
        self.skill.unlink()
        self.assertTrue(any("SKILL.md" in e for e in check_agents()))

    def test_broken_toml_and_yaml(self):
        self.agent.write_text("name=[")
        self.ui.write_text("invalid: [")
        errors = "\n".join(check_agents())
        self.assertIn("review.toml", errors)
        self.assertIn("openai.yaml", errors)

    def test_wrong_invocation_and_writable_reviewer(self):
        self.ui.write_text(self.ui.read_text().replace("$demo", "$demo-other"))
        self.agent.write_text(self.agent.read_text().replace("read-only", "workspace-write"))
        errors = "\n".join(check_agents())
        self.assertIn("default_prompt", errors)
        self.assertIn("read-only", errors)

    def test_template_references(self):
        path = self.write(".agents/templates/test.md", "[Skill](../skills/demo/SKILL.md)")
        self.assertFalse(check_agents())
        path.write_text("[missing](missing.md)")
        self.assertTrue(any("missing.md" in e for e in check_agents()))


class ContentTests(Workspace):
    def setUp(self):
        super().setUp()
        self.post = self.write("_posts/2025-03-02-sample.md",
                               "---\ntitle: Sample\ndescription: Intro\ndate: 2025-03-02 12:00:00 +0900\n"
                               "---\n## Text\n")
        self.assertEqual(inventory()[1], [])

    def test_keeps_url_after_title_change(self):
        self.post.write_text(self.post.read_text().replace("Sample", "New headline"))
        self.assertEqual(inventory()[0][0].url, "/blog/sample.html")

    def test_collision_with_explicit_permalink(self):
        self.write("_posts/2025-03-02-new.md", self.post.read_text().replace(
            "title: Sample", "title: New\npermalink: /blog/sample.html"))
        errors = "\n".join(inventory()[1])
        for name in ("sample.md", "new.md", "/blog/sample.html"):
            self.assertIn(name, errors)

    def test_date_mismatch_and_future(self):
        self.post.write_text(self.post.read_text().replace("03-02", "03-09"))
        self.assertIn("date disagree", inventory()[1][0])
        self.post.write_text(self.post.read_text().replace("2025-03-09", "2099-03-02"))
        self.post.rename("_posts/2099-03-02-sample.md")
        docs, errors = inventory()
        self.assertFalse(errors)
        self.assertFalse(docs[0].published)

    def test_placeholders_and_missing_title(self):
        self.post.write_text(self.post.read_text() + "⟦result⟧")
        self.assertIn("unfilled template", inventory()[1][0])
        self.post.write_text(self.post.read_text().replace("title: Sample", ""))
        self.assertIn("title", inventory()[1][0])

    def test_real_prose_and_example_code_are_not_template_markers(self):
        self.post.write_text(self.post.read_text() + "문서 제목과 글 유형을 확인함\n~~~\nOWNER/REPO\n~~~\n")
        self.assertEqual(inventory()[1], [])
        self.post.write_text(self.post.read_text().replace("Sample", "문서 제목"))
        self.assertIn("unfilled template", inventory()[1][0])

    def test_detail_and_tab_are_in_inventory(self):
        detail = self.write("projects/detail.md", "---\ntitle: A\ndescription: Intro\nlayout: post\n"
                            "section: /projects/\nperiod: test\n---\n## Details\n")
        self.write("_tabs/home.md", "---\ntitle: Home\nicon: home\norder: 1\npermalink: /\n---\nHi")
        docs, errors = inventory()
        self.assertFalse(errors)
        self.assertEqual({doc.url for doc in docs}, {"/", "/blog/sample.html", "/projects/detail.html"})
        detail.write_text(detail.read_text().replace("title: A", 'title: ""'))
        self.assertIn("title", inventory()[1][0])

    def test_branch_and_rendered_repo_link(self):
        self.write(".agents/memory/project-history.md",
                   "| Sample | [code](https://github.com/org/model/tree/demo) | `/blog/sample.html` |")
        config = self.write("_data/repositories.yml",
                            "/blog/sample.html:\n  path: org/model/tree/demo\n  label: org/model · demo")
        page = self.write("_site/blog/sample.html", '<p class="repo-line">'
                          '<a href="https://github.com/org/model/tree/demo">code</a></p>')
        docs, _ = inventory()
        self.assertEqual(check_repositories(docs), [])
        self.assertEqual(check_links(Path("_site"))[1], [])
        config.write_text(config.read_text().replace("tree/demo", "tree/other"))
        self.assertTrue(check_repositories(docs))
        page.write_text(page.read_text().replace("tree/demo", "tree/other") + '<img src="/lost.png">')
        errors = "\n".join(check_links(Path("_site"))[1])
        self.assertIn("org/model/tree/demo", errors)
        self.assertIn("lost.png", errors)


class PublicationTests(Workspace):
    def test_env_variants(self):
        for name in (".env", "nested/.env.local", ".env.production", "backup.env"):
            self.assertTrue(inspect(Path(name), b""))
        self.assertFalse(inspect(Path(".env.example"), b"EXAMPLE="))

    def test_sensitive_generated_files_redact_values(self):
        self.write("_site/index.html", "ok")
        self.assertFalse(check_site(Path("_site")))
        for name in ("test.html", "assets/search.json", "feed.xml"):
            self.write("_site/" + name, "/Users" + "/synthetic-user/example")
        errors = check_site(Path("_site"))
        self.assertEqual(len(errors), 3)
        self.assertNotIn("synthetic-user", str(errors))

    def test_reads_staged_version_and_checks_reviewed_bytes(self):
        subprocess.run(["git", "init", "-q"], check=True)
        note = self.write("note.txt", "/home" + "/synthetic-user/draft")
        media = self.write("demo.svg", "<svg/>")
        subprocess.run(["git", "add", "note.txt", "demo.svg"], check=True)
        note.write_text("clean")
        self.assertEqual(len(check_index(True, set())), 2)
        subprocess.run(["git", "add", "note.txt"], check=True)
        self.assertFalse(check_index(True, {media}))
        media.write_text("changed")
        self.assertIn("differs", check_index(True, {media})[0])


if __name__ == "__main__":
    unittest.main()
