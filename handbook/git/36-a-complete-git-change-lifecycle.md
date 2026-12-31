# Chapter 36: A Complete Git Change Lifecycle

A Git command is meaningful only in the state where it runs. This exercise follows one change from local work through a simulated review, integration, and rollback. It uses a temporary bare repository as `origin` and two disposable clones. No GitHub account, hosted PR, or change to this handbook is involved.

The central idea is:

> At every transition, inspect the working state, the proposed diff, the commit graph, and the recovery path.

## 1. Map the participants and boundaries

The exercise has three repositories:

```text
temporary directory/
├── remote.git/   bare shared repository; no working tree
├── author/       feature branch and conflict resolution
└── reviewer/     second clone, base change, integration, rollback
```

The bare repository stands in for a remote, but it does not provide pull requests, branch protection, or CI. The reviewer clone stands in for another developer and the integration operator. All commands below use a POSIX-compatible shell (Git Bash on Windows, or a typical macOS/Linux shell). Run them from a scratch location, **not** inside this handbook or any other live repository. The shell variable `lab_dir` points to the temporary directory created by `mktemp -d`; save its printed path if you want to inspect the result later.

## 2. Create a shared starting point

```bash
lab_dir=$(mktemp -d) || exit 1
printf 'Lab: %s\n' "$lab_dir"
cd -- "$lab_dir" || exit 1
git init --bare remote.git
git --git-dir=remote.git symbolic-ref HEAD refs/heads/main
git init -b main author
git -C author config user.name "Lab Author"
git -C author config user.email "author@example.invalid"
git -C author config commit.gpgSign false
git -C author config rerere.enabled false
printf 'mode=base\n' > author/config.txt
git -C author add config.txt
git -C author commit -m "Add baseline configuration"
git -C author remote add origin ../remote.git
git -C author push -u origin main
git clone remote.git reviewer
git -C reviewer config user.name "Lab Reviewer"
git -C reviewer config user.email "reviewer@example.invalid"
git -C reviewer config commit.gpgSign false
```

The bare repository stores refs and objects, not checked-out files. `main` exists in both clones after the push and clone. The `.invalid` email domain is deliberately non-deliverable lab identity. Inspect the baseline before proceeding:

```bash
git -C author status --short --branch
git -C reviewer log --oneline --decorate -n 3
git -C reviewer remote -v
```

## 3. Author a focused change

The author makes a feature branch and one coherent commit:

```bash
git -C author switch -c feature/safe-mode
printf 'mode=feature\n' > author/config.txt
git -C author diff
git -C author add config.txt
git -C author diff --staged
git -C author commit -m "Set feature mode"
git -C author push -u origin feature/safe-mode
```

The first diff compares working tree with index; the staged diff shows the proposed commit. The push publishes the branch to the *local lab remote*, making its commits shared with the reviewer clone. In a hosted project this is where a draft PR and checks could be opened; this lab does not create one.

## 4. Let the base advance independently

The reviewer changes the same line on `main` and publishes it:

```bash
printf 'mode=reviewer\n' > reviewer/config.txt
git -C reviewer add config.txt
git -C reviewer commit -m "Set reviewer mode on main"
git -C reviewer push origin main
git -C author fetch origin
git -C author log --oneline --graph --decorate --all -n 8
```

The two branch tips now diverge from the baseline. Fetch updates `author`'s `origin/main` but does not alter the author's feature working tree. The graph should show two children of the baseline commit.

## 5. Resolve a deliberate conflict

The author integrates the updated base into the feature branch:

```bash
git -C author merge origin/main
```

This command is **expected to stop with a conflict** in `config.txt`. Do not interpret its nonzero exit as a failed lab. Inspect before resolving:

```bash
git -C author status --short
git -C author ls-files -u
git -C author show :1:config.txt
git -C author show :2:config.txt
git -C author show :3:config.txt
```

Stage 1 is the shared baseline, stage 2 is the checked-out feature side, and stage 3 is the incoming `origin/main` side for this merge. The engineer decides that `mode=integrated` is the intended combined behavior. This is a *product decision*, not a value Git can infer:

```bash
printf 'mode=integrated\n' > author/config.txt
git -C author add config.txt
git -C author diff --cached --check
git -C author commit -m "Merge main and reconcile mode"
git -C author grep -n '^mode=integrated$' -- config.txt
git -C author push origin feature/safe-mode
```

Inspect the merge commit's two parents with `git -C author rev-list --parents -n 1 HEAD`. If the chosen integrated value were wrong, the conflict would still be textually resolved; a test or review must catch the semantic mistake.

## 6. Review the candidate, then integrate

The reviewer fetches the updated branch and inspects what it proposes relative to the current base:

```bash
git -C reviewer fetch origin
candidate=$(git -C reviewer rev-parse origin/feature/safe-mode)
git -C reviewer log --oneline --graph --decorate --all -n 10
git -C reviewer diff --stat "main...${candidate}"
git -C reviewer diff "main...${candidate}"
git -C reviewer show "${candidate}:config.txt"
```

The proposed final diff should change `mode=reviewer` to `mode=integrated`. In a real PR, reviewers would also consider tests, requirements, and deployment effects. Here the reviewer chooses a squash integration to put one logical feature commit on `main`:

```bash
git -C reviewer status --short
git -C reviewer merge --squash "$candidate"
git -C reviewer diff --staged
git -C reviewer commit -m "Integrate safe mode feature"
git -C reviewer diff --exit-code "$candidate" HEAD -- || exit 1
git -C reviewer grep -n '^mode=integrated$' HEAD -- config.txt || exit 1
published=$(git -C reviewer rev-parse HEAD)
git -C reviewer push origin main
```

The squash commit has one parent. The empty tree diff confirms that the committed snapshot matches the reviewed candidate in this fixture. The candidate already contained the reviewer's base commit, so the resulting tree can match exactly. The feature branch's merge commit remains on its own line of ancestry. Keep the `published` ID for the rollback.

## 7. Practice a visible rollback

Assume post-integration validation finds that the feature behavior is unsafe. Since the new squash commit is already published to the lab's `main`, correct it with a new revert commit rather than resetting `main`:

```bash
git -C reviewer log --oneline -n 3
git -C reviewer revert --no-edit "$published"
git -C reviewer grep -n '^mode=reviewer$' HEAD -- config.txt || exit 1
git -C reviewer log --oneline --graph --decorate -n 5
git -C reviewer push origin main
```

The revert is straightforward here because the squash integration produced a single-parent commit. Reverting the feature branch's merge commit would require choosing a mainline parent and would have different future merge consequences. The rollback is a deliberate lab scenario, not a step every successful change should take.

## 8. Verify the final state

```bash
git -C author fetch origin
git -C reviewer status --short --branch
git -C author status --short --branch
git -C reviewer log --oneline --graph --decorate --all -n 12
git -C reviewer diff origin/main main
git --git-dir=remote.git rev-parse refs/heads/main
git -C reviewer rev-parse HEAD
git -C author show HEAD:config.txt
git -C author show origin/main:config.txt
```

The two IDs should match, and the reviewer clone should be clean and aligned with `origin/main`. The final commands print `mode=integrated` for the author feature branch and `mode=reviewer` for its fetched view of the rolled-back main. To clean up, leave the lab directory and remove the temporary directory identified by the printed `Lab:` path.

## 9. What this lab did not prove

This exercise tested command mechanics and graph reasoning. It did not create a hosted PR, enforce branch protection, run CI, verify application behavior, or publish a production release. A local bare remote can simulate exchange of Git objects and refs but not the surrounding governance. The same restraint applies to rollback: a successful Git revert says the inverse patch applied, not that the service is healthy.

## Core Computer Science Concept

The lifecycle is a series of **state transitions with observable invariants**. Before each write, inspect the current state; after it, verify the intended ref, index, tree, and external effect. The commit graph is immutable evidence, while refs and working trees are mutable views of that evidence.

## Engineering Connections

- Review and CI should validate the candidate that will actually be integrated.
- A conflict resolution is a new behavior choice requiring tests.
- A published rollback preserves an audit trail and coordinates cleanly with other clones.
- Disposable environments make risky learning repeatable without risking production repositories.

## From the Field

A team approves a feature branch, resolves a late merge conflict, and immediately merges without reviewing the resolution. The conflict was syntactically settled but changed a default flag. The incident is not explained by Git “getting the merge wrong”; the team's review boundary ended before the final tree existed. Review and test the post-conflict candidate, then publish that exact state.

## Engineering Review

### What problem does this solve?

It joins the individual Git concepts into one inspectable path from proposed change to shared integration and recovery.

### Why was it designed this way?

Git records immutable snapshots and mutable refs, while collaboration requires explicit decisions at branch, review, merge, and rollback boundaries.

### When should I use it?

Use this lab to rehearse a workflow safely; adapt its checks and integration method to the policy of a real repository.

### When should I avoid it?

Do not run its setup or deliberate conflict on a live project, and do not mistake the local bare remote for hosted review or CI.

### How does this make me a better engineer?

It builds the habit of predicting and verifying state transitions instead of memorizing isolated commands.

### How does this reduce waste?

It catches mistakes at the smallest boundary and gives a known recovery path before a change affects others.

## Handbook Principle #36

> Treat every Git operation as a state transition: predict it, inspect it, verify it, and know how to recover.

## Practical Observation

Run the lab once as written in a disposable directory. Then draw the commit graph just before the conflict, after the feature merge, after the squash integration, and after the revert. At each point, name the value in `config.txt` for the author feature, reviewer `main`, and bare remote `main`. If any answer surprises you, use `git show`, `git status`, and `git log --graph` to locate the transition you misunderstood.

### Practice: test the files the reviewer will receive

Suppose your change has a passing check after a fix, but the fix was never staged. Predict what a reviewer would see from the staged files. Run this in Python 3.11 or later with Git on `PATH`. The script uses a disposable repository and exports the stage into new directories.

```python
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CHECK = """
from pathlib import Path

count = Path("count.txt").read_text(encoding="utf-8").strip()
if count != "4":
    raise SystemExit(f"expected count 4, got {count}")
"""


def test(directory):
    return subprocess.run(
        [sys.executable, "check_report.py"], cwd=directory,
        text=True, capture_output=True, timeout=5,
    )


with TemporaryDirectory() as directory:
    root = Path(directory)
    repo = root / "repo"
    repo.mkdir()
    count_file = repo / "count.txt"

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(repo), *args], text=True, timeout=10,
        ).strip()

    def export_index(name):
        target = root / name
        target.mkdir()
        git("checkout-index", "--all", f"--prefix={target.as_posix()}/")
        return target

    git("init", "--quiet")
    (repo / "check_report.py").write_text(CHECK, encoding="utf-8")
    count_file.write_text("3", encoding="utf-8")
    git("add", "--", "check_report.py", "count.txt")

    count_file.write_text("4", encoding="utf-8")
    bad_tree = git("write-tree")
    assert test(repo).returncode == 0
    first = test(export_index("first-candidate"))
    assert first.returncode == 1 and first.stderr.strip() == "expected count 4, got 3"

    git("add", "--", "count.txt")
    good_tree = git("write-tree")
    assert bad_tree != good_tree and test(export_index("second-candidate")).returncode == 0
    print("worktree passed, first candidate failed, second candidate passed")
```

[Git's checkout-index manual](https://git-scm.com/docs/git-checkout-index) shows why the trailing slash in `--prefix` matters when exporting to a directory. [Git write-tree](https://git-scm.com/docs/git-write-tree) records a tree from the index. For this fixture, the tree ID identifies which candidate the check inspected, even when the local files differ. For a project whose check needs history, submodules, or generated dependencies, use the [CI lifecycle](../automation/77-a-complete-ci-cd-automation-lifecycle.md) to test a clean checkout of the exact proposed commit with those inputs present.

## Looking Ahead

Part III established a model for recording, sharing, integrating, and recovering changes. Later parts apply the same discipline to filesystems, operating systems, networks, and software delivery: identify state and ownership, observe the boundary, then change one thing with a way back.

## References

- [Git merge](https://git-scm.com/docs/git-merge)
- [Git fetch](https://git-scm.com/docs/git-fetch)
- [Git revert](https://git-scm.com/docs/git-revert)
- [GitHub: Pull request merges](https://docs.github.com/en/pull-requests/reference/pull-request-merges)
