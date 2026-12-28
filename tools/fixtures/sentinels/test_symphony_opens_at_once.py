"""A project that runs as Symphony opens /turn and /watch before it has any code, or a contract anyone wrote."""
import json
import unittest

import walk

USUAL = """
## Turn

- Card: GitHub issues, owner/repo
- Field record: .ddl/field/ (14 days)
- Delivery: none yet
- Rollback: none yet
- Turn gate: none yet
- Sentinels: tests/sentinels/
- Mandate: **, design.md, design-history.md; 7 days
"""


class SymphonyOpensAtOnceTest(unittest.TestCase):

    def said(self, project, *words, cwd=None):
        """What the gate prints for `words` in the principal's conversation, as one object."""
        code, out, err = project.gate(*words, "--language", "ja", session=walk.SESSION, cwd=cwd)
        self.assertEqual((code, err), (0, ""), out)
        return json.loads(out)

    def notebook(self, project):
        return (project.root / "design.md").read_text(encoding="utf-8")

    def opened(self, project, before):
        """The Turn opened with its one question, as /turn asks it; the conversation's record."""
        out = project.prepare(kind="turn", turn=True, queue=True, decision="Turn を開くか", recommendation="開く")
        self.assertIn("編集範囲はすべてのファイル、design.md、design-history.md", walk.question(out))
        self.assertNotIn("Delivery", walk.question(out))  # there is none yet, so the mandate names none
        record = project.principal_answers(out, walk.labels(out)[0], before=before)
        run = project.lead_run(out["reportId"], record, turn=True)
        self.assertEqual(self.said(project, "turn", "open")["run"], run)
        return record

    def test_a_project_started_as_symphony_has_its_contract_and_opens_both(self):
        """/ddl symphony in a folder with no code and nothing in its notebook: with the repository's name alone the
        notebook holds the usual contract; then /turn opens with its one question, and /watch says what it reads."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.write("design.md", "# App\n")
        project.git("rm", "-q", "-r", "src")
        project.git("remote", "remove", "origin")
        asked = self.said(project, "turn", "contract")
        self.assertEqual(asked["state"], "needs")
        self.assertIn("非公開のリポジトリ", asked["reason"])
        self.assertEqual(self.notebook(project), "# App\n")  # nothing is written before the name is known
        added = self.said(project, "turn", "contract", "--repository", "owner/repo")
        self.assertEqual(added, {"state": "added", "notebook": "design.md", "sections": ["## GitHub", "## Turn"],
                                 "private": True})
        self.assertEqual(self.notebook(project), "# App\n\n## GitHub\n\n- Repository: owner/repo\n" + USUAL)
        self.assertEqual(self.said(project, "turn", "contract")["state"], "there")
        project.git("add", "-A")
        project.git("commit", "-q", "-m", "Start as Symphony")
        code, out, err = project.gate("watch", "open", "--language", "ja", session=walk.SESSION)
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("書き込み先: owner/repoのCard", out)
        project.started(project.transcript(walk.command("turn")))
        self.assertEqual(self.said(project, "turn", "open"), {"state": "ask"})
        self.opened(project, walk.command("turn"))

    def test_a_running_project_without_a_contract_opens_the_turn_with_its_one_question(self):
        """/turn in a Symphony project whose notebook has no `## Turn`: it is no refusal. The usual lines go into the
        notebook, the one question of every Turn opens it, and the lead commits the lines and works without being
        asked again."""
        project = walk.Project()
        self.addCleanup(project.close)
        before = self.notebook(project)
        project.started(project.transcript(walk.command("turn")))
        found = self.said(project, "turn", "open")
        self.assertEqual(found, {"state": "ask", "commit": "design.md", "added": {
            "repository": "owner/repo", "notebook": "design.md", "sections": ["## Turn"]}})
        self.assertEqual(self.notebook(project), before + USUAL)
        record = self.opened(project, walk.command("turn"))
        for command in ("git add design.md && git commit -m 'Add the contract Symphony starts with'",
                        "gh issue create --repo owner/repo --title 'The page is empty' --body 'Seen once' --label Queued"):
            with self.subTest(command=command):
                self.assertEqual(project.hook("pre-tool-use", command, record)[0], "allow")
        project.git("commit", "-q", "-m", "Add the contract Symphony starts with", "design.md")
        self.assertNotIn("commit", self.said(project, "turn", "open"))

    def test_what_the_person_has_not_committed_stays_out_of_the_leads_commit(self):
        """With an edit of the principal's own still uncommitted in the notebook, the lead is told to leave the file and
        what to say; once the principal commits it, nothing is left to say."""
        project = walk.Project()
        self.addCleanup(project.close)
        kept = self.notebook(project)
        project.started(project.transcript(walk.command("turn")))
        project.gh_answer("repo", "owner/moved", {"visibility": "PRIVATE"})
        for mine in (kept.replace("- The principal reads", "- Every morning the principal reads"),
                     kept.replace("owner/repo", "owner/moved"),
                     kept.replace("# App\n", "# App\n\n"), kept + "\n"):  # a blank line of the person's own counts
            project.write("design.md", mine)
            found = self.said(project, "turn", "open")
            self.assertEqual((found["state"], "commit" in found), ("ask", False))
            self.assertIn("まだコミットしていないほかの変更もある", found["uncommitted"])
        staged = kept.replace("- The principal reads", "- At noon the principal reads")
        project.write("design.md", staged)
        project.git("add", "design.md")  # staged, then the file put back: only the index holds it
        project.write("design.md", kept)
        found = self.said(project, "turn", "open")
        self.assertEqual((found["state"], "commit" in found, "uncommitted" in found), ("ask", False, True))
        project.git("commit", "-q", "-m", "Rewrite the morning", "design.md")
        self.assertEqual(self.said(project, "turn", "open"), {"state": "ask"})

    def test_a_conversation_in_a_cards_work_tree_is_told_where_to_type_it(self):
        """The usual contract goes into the main work tree: from a Card's, whose notebook is its branch's, /turn and
        /watch write nothing and name the directory to open a conversation in."""
        project = walk.Project()
        self.addCleanup(project.close)
        tree = project.root / ".ddl" / "trees" / "card-3"
        project.git("worktree", "add", "-q", "-b", "card/3-page", str(tree))
        before = self.notebook(project)
        project.started(project.transcript(walk.command("turn")), cwd=tree)
        refused = self.said(project, "turn", "open", cwd=tree)
        self.assertEqual(refused["state"], "refused")
        self.assertIn("{}で会話を開いて".format(project.root), refused["reason"])
        code, out, err = project.gate("watch", "open", "--language", "ja", session=walk.SESSION, cwd=tree)
        self.assertNotEqual(code, 0, out)
        self.assertIn("{}で会話を開いて".format(project.root), err)
        self.assertEqual((self.notebook(project), (tree / "design.md").read_text(encoding="utf-8")), (before, before))

    def test_a_running_project_without_a_contract_opens_the_watch_with_its_one_question(self):
        project = walk.Project()
        self.addCleanup(project.close)
        project.started(project.transcript(walk.command("watch")))
        code, out, err = project.gate("watch", "open", "--language", "ja", session=walk.SESSION)
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual(out.splitlines()[0], "design.mdにSymphonyの既定の## Turnを追加しました")
        self.assertTrue(self.notebook(project).endswith(USUAL))
        self.assertTrue(project.watch_opened(project.root))

    def test_a_repository_that_is_not_private_is_named_with_what_to_do(self):
        """A repository only the company sees is not private: nothing is written, and the line says how to go on; once
        it is private, or another is named, the same /turn opens."""
        project = walk.Project()
        self.addCleanup(project.close)
        before = self.notebook(project)
        project.gh_answer("repo", "owner/repo", {"visibility": "INTERNAL"})
        project.started(project.transcript(walk.command("turn")))
        found = self.said(project, "turn", "open")
        self.assertEqual(found["state"], "needs")
        self.assertIn("owner/repoは社内公開（INTERNAL）です", found["reason"])
        self.assertIn("選ぶとエージェントが変更し", found["reason"])
        self.assertNotRegex(found["reason"], "gh repo edit|/settings")  # a choice: no command to type, no page to work on
        self.assertEqual(self.notebook(project), before)
        code, out, err = project.gate("watch", "open", "--language", "ja", session=walk.SESSION)
        self.assertNotEqual(code, 0, out)
        self.assertIn("選ぶとエージェントが変更し", err)
        project.gh_answer("repo", "owner/closed", {"visibility": "PRIVATE"})  # the principal names another
        code, out, err = project.gate("turn", "contract", "--repository", "owner/closed", session=walk.SESSION)
        self.assertIn("change owner/repo to owner/closed in the `- Repository:` line", err)
        project.write("design.md", before.replace("owner/repo", "owner/closed"))  # the lead, as told
        found = self.said(project, "turn", "open")
        self.assertEqual((found["state"], "commit" in found), ("ask", False))  # the file holds more than the usual lines
        self.assertEqual(self.notebook(project), before.replace("owner/repo", "owner/closed")
                         + USUAL.replace("owner/repo", "owner/closed"))
        project.write("design.md", before)  # or makes the first one private
        project.gh_answer("repo", "owner/repo", {"visibility": "PRIVATE"})
        self.assertEqual(self.said(project, "turn", "open")["state"], "ask")

    def test_in_a_companys_organization_the_turn_opens_in_the_internal_repository_the_person_chose(self):
        """The organization lets its members make no repository private: /turn says whom to ask and offers the
        repository as it is. The principal chooses that, and the Turn opens by its one question, which names the
        repository as internal; a Card goes there."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.gh_answer("repo", "owner/repo", {"visibility": "INTERNAL"})
        project.gh_answer("api", "orgs/owner", {"members_can_change_repo_visibility": False,
                                                "members_can_create_private_repositories": False})
        before = self.notebook(project)
        project.started(project.transcript(walk.command("turn")))
        found = self.said(project, "turn", "open")
        self.assertEqual(found["state"], "needs")
        self.assertNotIn("gh repo edit", found["reason"])
        for words in ("組織のオーナー", "依頼文の例", "社内公開のまま使うことも選べます", "会社のGitHubのメンバー全員が見られます"):
            self.assertIn(words, found["reason"])
        self.assertEqual(self.notebook(project), before)
        code, out, err = project.gate("turn", "contract", "--repository", "owner/repo", "--internal", session=walk.SESSION)
        self.assertIn("add the line `- Visibility: internal`", err)
        line = "- Repository: owner/repo\n"
        project.write("design.md", before.replace(line, line + "- Visibility: internal\n"))  # the lead, as told
        found = self.said(project, "turn", "open")
        self.assertEqual((found["state"], found["commit"]), ("ask", "design.md"))  # the choice and the usual lines alone
        out = project.prepare(kind="turn", turn=True, queue=True, decision="Turn を開くか", recommendation="開く")
        self.assertIn("GitHub（owner/repo、社内公開）", walk.question(out))
        record = project.principal_answers(out, walk.labels(out)[0], before=walk.command("turn"))
        project.lead_run(out["reportId"], record, turn=True)
        self.assertEqual(project.hook("pre-tool-use", "gh issue create --repo owner/repo --title 'The page is empty' "
                                      "--body 'Seen once' --label Queued", record)[0], "allow")
        self.assertEqual(project.hook("pre-tool-use", "git add design.md && git commit -m 'Add the contract'", record)[0],
                         "allow")

    def test_a_contract_that_stands_beside_an_internal_repository_is_told_before_its_question(self):
        """A project that has its contract already, in a repository its company sees: /turn and /watch say whom to ask and
        what to choose, and ask no question that could open nothing. With the choice, that line alone is the lead's to
        commit."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.started(project.transcript(walk.command("turn")))
        self.said(project, "turn", "open")  # it adds the usual contract
        project.git("commit", "-q", "-m", "Add the contract", "design.md")
        kept = self.notebook(project)
        project.gh_answer("repo", "owner/repo", {"visibility": "INTERNAL"})
        project.gh_answer("api", "orgs/owner", {"members_can_change_repo_visibility": False})
        found = self.said(project, "turn", "open")
        self.assertEqual(found["state"], "needs")
        self.assertIn("社内公開のまま使うことも選べます", found["reason"])
        code, out, err = project.gate("watch", "open", "--language", "ja", session=walk.SESSION)
        self.assertNotEqual(code, 0, out)
        self.assertIn("社内公開のまま使うことも選べます", err)
        line = "- Repository: owner/repo\n"
        chosen = kept.replace(line, line + "- Visibility: internal\n")
        project.write("design.md", chosen)
        self.assertEqual(self.said(project, "turn", "open"), {"state": "ask", "commit": "design.md"})
        project.write("design.md", chosen.replace("- The principal reads", "- Every morning the principal reads"))
        self.assertIn("uncommitted", self.said(project, "turn", "open"))

    def test_sonata_has_no_turn_and_is_told_how_to_move_up(self):
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        before = self.notebook(project)
        refused = self.said(project, "turn", "open")
        self.assertEqual(refused["state"], "refused")
        self.assertIn("/ddl symphony", refused["reason"])
        self.assertEqual(self.notebook(project), before)


if __name__ == "__main__":
    unittest.main()
