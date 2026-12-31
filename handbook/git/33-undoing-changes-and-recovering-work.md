# Chapter 33: Undoing Changes and Recovering Work

“Undo my Git change” is incomplete. The right operation depends on *which state changed*, *what must be preserved*, and *whether anyone else has seen the commit*. A useful recovery procedure begins with observation, not a destructive command.

The central idea is:

> Name the state you want to change before choosing an undo command; recoverability shrinks as you discard uncommitted data.

## 1. Diagnose before touching state

Recall the three local states from [Chapter 25](25-the-working-tree-index-and-head.md): the working tree, index, and `HEAD`. Add one more dimension: the remote or another person's clone may already reference the commit. Start with read-only evidence:

```bash
git status --short
git diff
git diff --staged
git log --oneline --decorate -n 8
```

Check whether the change is tracked, staged, committed, or published. Decide whether you need the file contents, the commit, or an inverse change. Use a separate copy to preserve uncommitted file contents. Create a safety branch at a verified commit when you need to retain that point in history.

## 2. A state-based decision table

| Situation | Typical action | What remains |
| --- | --- | --- |
| Unstaged tracked edit to discard | `git restore -- path` | Index and `HEAD` unchanged; working-tree edit lost |
| Staged change to unstage, but keep | `git restore --staged -- path` | Working-tree content kept; index reset for that path |
| Local last commit to uncommit, keep staged | `git reset --soft HEAD^` | Content stays in index and working tree |
| Local last commit to uncommit, keep edits unstaged | `git reset HEAD^` | Working-tree content kept; index matches new `HEAD` |
| Published commit whose effect must be reversed | `git revert <commit>` | Existing history kept; a new inverse commit is added |

These are typical cases, not commands to run in sequence. `HEAD^` requires a parent and is inappropriate for a root commit. Check the graph and affected paths before using it. A merge commit needs special treatment for revert; see the command's documentation and decide which parent is the mainline.

## 3. Restore a tracked working-tree path

By default, `git restore -- path/to/file` writes the index version into that working-tree path. Any unstaged tracked edits to that path are discarded. It does not unstage changes already in the index. To unstage while retaining current working-tree content:

```bash
git restore --staged -- path/to/file
git diff -- path/to/file
```

To explicitly restore a tracked path from `HEAD` into both the index and working tree, Git supports `git restore --source=HEAD --staged --worktree -- path/to/file`. That is a double discard; inspect both diffs and consider a backup before using it. `restore` does not recover an untracked file deleted by the operating system, because Git never recorded that file.

## 4. Reset moves a ref; its mode controls the other states

The commit-moving form of `git reset` changes the current branch tip. Its modes decide what happens to index and working tree:

| Mode | Branch tip | Index | Working tree |
| --- | --- | --- | --- |
| `--soft` | Moves | Preserved | Preserved |
| `--mixed` (default) | Moves | Reset to target | Preserved |
| `--hard` | Moves | Reset to target | Reset to target |

`--soft` and default mixed reset are useful for fixing unpublished commits while retaining the content. `--hard` can destroy tracked uncommitted changes; it can also overwrite untracked paths that obstruct checkout. It is not a generic “make Git happy” button. This handbook uses it only as a concept, not as a routine recovery exercise.

The path form, such as `git reset HEAD -- path/to/file`, changes the index entry for a path rather than moving the current branch. That overloading is one reason `git restore --staged` communicates intent more clearly for unstaging.

Before moving a local branch tip, record it if recovery may matter:

```bash
git branch safety/before-reset
git log --oneline --decorate -n 5
```

Do this only after confirming a branch name is free and the current `HEAD` is the commit you want to retain. Do not reset a shared branch to erase published commits; other clones still contain them and later synchronization becomes harder.

## 5. Revert shared history visibly

`git revert <commit>` applies the inverse effect of a commit and creates a *new* commit. It leaves the original commit in ancestry. That makes revert appropriate for a bad change on a shared branch: people and automation can see both the original and the correction.

```bash
git status --short
git revert <commit-id>
git log --oneline -n 3
```

Revert can conflict when later commits depend on or modify the same content. Review the resulting diff and run tests. Reverting a merge needs a deliberate `-m <parent-number>` choice; it has future merge consequences, so it is not equivalent to reverting an ordinary single-parent commit. A revert is not a substitute for diagnosing whether the original change should be fixed rather than entirely backed out.

## 6. Reflogs are local breadcrumbs, not backups

Branch refs and `HEAD` reflogs record recent local ref movements. After a mistaken local reset or rebase, inspect them:

```bash
git reflog -n 12
git show <candidate-commit-id>
git branch recovery/found-work <candidate-commit-id>
```

The last command creates a reference to a verified candidate without changing the working tree. Then compare its tree or cherry-pick a wanted commit onto the correct branch. `HEAD@{1}` can be convenient, but its meaning changes after each ref movement; verify an explicit object ID before acting.

Reflogs are local to a repository and have expiration policies. Unreachable objects may later be pruned. Another clone's reflog is not synchronized with yours. A committed change is often recoverable for a time after a ref move, but that is not a retention guarantee. A discarded uncommitted edit that was never written to Git's object database usually cannot be restored by reflog. Git is not a backup system for untracked files or secrets.

## 7. A recovery sequence under pressure

1. Stop making further writes to the affected repository.
2. Capture `git status`, the current branch and commit ID, and relevant diffs.
3. Identify the state that contained the desired content: working tree, index, commit, another ref, or remote.
4. Prefer a non-destructive recovery target, such as a new branch at a verified commit.
5. Make one scoped change, inspect the result, and test before sharing it.

If the only copy was an untracked file deleted outside Git, look to editor history, filesystem backup, or a teammate's copy. Do not promise a Git-only recovery path that never existed.

## Common Misconceptions

- “`restore` always gets the last commit.” Without `--staged`, its default source is the index.
- “`reset` always deletes work.” Its mode matters; `--hard` is the especially destructive mode.
- “A revert removes the bad commit.” It adds a new commit that reverses its effect.
- “Reflog is shared and permanent.” It is local and subject to expiration.

## Core Computer Science Concept

Recovery depends on **reachability and durability**. A commit object may survive after a branch stops naming it, while an unwritten working-tree edit may have no Git object to find. A reflog is a temporary index of ref movements, not a second durable copy of every file state.

## Engineering Connections

- Incident response benefits from preserving evidence before attempting repair.
- Shared reversals provide an audit trail for release and deployment systems.
- Backups, editor history, and remote clones cover different failure modes than Git's object database.
- A small, explicit rollback is easier to review than an unexplained branch rewind.

## From the Field

A production fix is reverted on `main` after an outage. Someone suggests resetting `main` to the previous commit instead. That would rewrite the branch everyone already fetched and hide the corrective event from the timeline. A revert keeps both the failure and its response visible, while tests and incident notes explain why the inverse change is safe.

## Engineering Review

### What problem does this solve?

It provides state-specific ways to undo a mistake or recover a reachable commit without guessing at a destructive command.

### Why was it designed this way?

Git separates working-tree files, index entries, immutable commits, and movable refs, so each recovery tool targets a different layer.

### When should I use it?

Use `restore` for a scoped file state, reset for unpublished ref adjustments, revert for shared corrections, and reflog to locate recent local ref tips.

### When should I avoid it?

Avoid discarding tracked edits without inspection, rewriting published history, and treating reflog as guaranteed backup storage.

### How does this make me a better engineer?

It turns recovery into diagnosis, evidence preservation, and controlled change rather than panic-driven commands.

### How does this reduce waste?

Precise recovery preserves good work and avoids forcing teammates to repair rewritten shared history.

## Handbook Principle #33

> Recover by locating the last durable copy and changing the narrowest state necessary.

## Practical Observation

Run this in Bash or Git Bash. Use the disposable repository to compare recovery with a visible reversal.

```bash
lab=$(mktemp -d)
cd -- "$lab" || exit 1
git init -q -b main
git config --local user.name 'Handbook Lab'
git config --local user.email handbook@example.invalid
git config --local commit.gpgSign false
git config --local core.logAllRefUpdates true
printf '%s\n' 'mode=stable' > config.txt
git add -- config.txt
git commit -qm 'Set stable mode'

printf '%s\n' 'mode=trial' > config.txt
git add -- config.txt
git restore --staged -- config.txt
git status --short

git add -- config.txt
git commit -qm 'Enable trial mode'
git reset --soft 'HEAD^'
git status --short
git reflog show -n 3 --format='%H %gs' main
```

In the first status, `M` appears in the second status column because the change is unstaged. In the second status, `M` appears in the first column because the soft reset moved the branch back and kept the trial version staged. The reflog lists the previous branch tip with the subject `Enable trial mode`.

```bash
candidate=$(git rev-parse 'main@{1}')
git show --format=oneline "$candidate" -- config.txt
git branch recovery/trial "$candidate"
git status --short

git switch -c published-demo recovery/trial
git revert --no-edit "$candidate"
git log --oneline --graph --decorate --all
git diff --exit-code main published-demo -- config.txt
```

In this fixture, `main@{1}` is the entry you just inspected. In a real recovery, use the verified full ID from the reflog. Creating the recovery branch keeps the staged change in place. The example uses a second local branch to model shared history. Its revert restores the same configuration as `main` and keeps the trial commit visible in ancestry, while `recovery/trial` still identifies the trial version.

### Practice: separate a source revert from data recovery

A new reader honors an explicit zero retry limit. During the rollout the writer stores zero in a state file outside Git. Revert the reader change and test what the older code does with the persisted data. The exercise uses Python 3.11+ and Git in temporary directories.

```python
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

READER = """
import json
import sys
from pathlib import Path

settings = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
selected = settings.get("retry_limit")
print({expression})
"""

with TemporaryDirectory() as directory:
    root = Path(directory)
    repo = root / "repo"
    repo.mkdir()
    hooks = root / "empty-hooks"
    hooks.mkdir()
    state = root / "runtime-settings.json"

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(repo), "-c", "user.name=Fixture Author",
             "-c", "user.email=fixture@example.test", "-c", "commit.gpgSign=false",
             "-c", f"core.hooksPath={hooks}", *args],
            text=True, timeout=10,
        ).strip()

    def read_limit():
        observed = subprocess.check_output(
            [sys.executable, "reader.py", str(state)], cwd=repo, text=True, timeout=10,
        )
        return int(observed)

    def commit_reader(expression, subject):
        (repo / "reader.py").write_text(READER.format(expression=expression), encoding="utf-8")
        git("add", "--", "reader.py")
        git("commit", "--quiet", "-m", subject)

    git("init", "--quiet")
    commit_reader("selected or 3", "Publish original reader")
    state.write_text("{}", encoding="utf-8")
    assert read_limit() == 3

    commit_reader("3 if selected is None else selected", "Honor explicit zero")
    corrected = git("rev-parse", "HEAD")
    state.write_text('{"retry_limit": 0}', encoding="utf-8")
    assert read_limit() == 0

    git("revert", "--no-edit", corrected)
    assert read_limit() == 3
    assert json.loads(state.read_text(encoding="utf-8")) == {"retry_limit": 0}
    print("source reverted, stored value still zero, old reader returned three")
```

[Git revert records a commit that reverses an earlier patch](https://git-scm.com/docs/git-revert). In this exercise the state is managed outside the commit graph. Before relying on a revert for recovery, run the proposed fallback against data produced by the version already in service. Use the [interface compatibility review](../system-design/107-interfaces-contracts-and-evolution.md) to identify which data must remain readable during rollback.

## Looking Ahead

The safest correction depends on who has already seen the change. Chapter 34 moves from local commands to review, protected branches, and an explicit publication policy.

## References

- [Git restore](https://git-scm.com/docs/git-restore)
- [Git reset](https://git-scm.com/docs/git-reset)
- [Git revert](https://git-scm.com/docs/git-revert)
- [Git reflog](https://git-scm.com/docs/git-reflog)
