# Chapter 14: Safe File and Directory Operations

Navigation establishes context. File operations change persistent names and content, so their scope, overwrite behavior, and recovery path must be understood before execution.

The central idea is:

> Treat every filesystem mutation as a state transition: inspect the starting state, constrain the target, perform one deliberate change, and verify the result.

## 1. Names and content are different concerns

A directory maps names to filesystem objects. Common commands change either the mapping, the object contents, or both.

```text
mkdir  creates a directory object and a name
cp     creates or replaces destination content
mv     changes a name or relocates content
rm     removes a name from a directory
```

Thinking only in terms of visible files hides important behavior. A rename within one filesystem can be a metadata operation, while a move across filesystems may require copying data and removing the source.

## 2. Work in an intentionally disposable boundary

Start a fresh Bash session on Linux or macOS. Create a private practice directory and enter it only after creation succeeds.

```bash
practice=$(mktemp -d) || exit 1
printf 'practice=%q\n' "$practice"
cd -- "$practice" || exit 1
```

Do not practice destructive commands in a repository, home directory, mounted share, or directory selected through an unchecked variable.

The new directory gives you a location with no valuable contents.

## 3. Create directories with explicit intent

`mkdir` creates directory entries:

```bash
mkdir reports
mkdir -p reports/2026/september
```

Without `-p`, a missing parent is an error. With `-p`, required parent directories are created and existing directories do not cause the same failure.

Use fixed relative paths in the practice directory. If a real workflow accepts a path from elsewhere, check how it resolves and who can change its parent directories. A string prefix only compares text. Components such as `..` and symbolic links can lead to a different directory. See [Chapter 13](13-navigation-and-path-resolution.md) for logical and physical paths.

## 4. `touch` primarily changes timestamps

`touch` updates access and modification timestamps. If a named file does not exist, it normally creates an empty file:

```bash
touch notes.txt
```

That common creation behavior does not make `touch` a content-writing tool. To create a known file with known content, write the content explicitly:

```bash
printf '%s\n' 'status=ready' > status.txt
```

Use `touch -c` when supported if an absent file must not be created.

## 5. Copying creates another state to maintain

The basic interface is:

```bash
cp -- source.txt destination.txt
cp -RP -- source-directory destination-directory
```

Before copying, answer:

- Does the destination exist?
- Will it be replaced or nested beneath another directory?
- Are permissions, timestamps, links, or extended metadata important?
- Is the destination on the same machine and filesystem?
- How will partial failure be detected?

`-R` recurses into directories. `-P` explicitly copies source symbolic links as links. Existing destination entries can still influence where `cp` writes. Check the [GNU `cp` manual](https://www.gnu.org/software/coreutils/manual/html_node/cp-invocation.html) for its handling of destination symlinks. Archival copies and deployments may also require preservation of metadata or a separate publication step.

## 6. Destination interpretation depends on state

If `archive` is an existing directory, both `cp report.txt archive` and `cp report.txt archive/report.txt` write `archive/report.txt` when that name is absent or names an ordinary file, assuming the necessary permissions. If `archive` is absent, the first creates a regular file called `archive` and the second fails because the parent directory is missing.

Include the output name when the parent directory must already exist.

```bash
cp -- report.txt archive/report.txt
```

This form can still follow a link in the path. If `archive/report.txt` is itself a directory, `cp` can write another `report.txt` inside it. GNU `cp` also supports [explicit target directory options](https://www.gnu.org/software/coreutils/manual/html_node/Target-directory.html).

## 7. Overwrite protection is a policy choice

Interactive prompts can help during manual work:

```bash
cp -i -- draft.txt final.txt
mv -i -- draft.txt final.txt
```

They are poor foundations for unattended automation because a prompt may block forever or behave differently without a terminal.

Alternatives include:

- fail if the destination exists,
- create a versioned destination,
- write to a temporary file and rename after validation,
- preserve an explicit backup,
- or make replacement an intentional documented operation.

Options such as GNU `-n` or `--backup` are useful but not uniform across platforms. Check the local manual.

## 8. Moving can mean rename or copy-and-remove

Within one filesystem, `mv` can often rename an entry atomically:

```bash
mv -- report.tmp report.txt
```

When `mv` replaces an existing regular file using POSIX `rename()`, the destination name stays visible throughout the operation. New opens of that name can reach the old or new file during the transition. A reader that already opened the old file can keep reading it through its open descriptor. This makes a fully written and validated temporary file in the destination directory useful for publishing at one pathname. Crash durability has additional requirements covered in [Chapter 41](../operating-systems/41-space-allocation-caching-and-durability.md). See [POSIX `rename()`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html).

Across filesystems, GNU `mv` falls back to copying and removes the source only after a successful copy. The replacement no longer has the visibility guarantees of a rename, and copying can take substantially longer. See the [GNU `mv` manual](https://www.gnu.org/software/coreutils/manual/html_node/mv-invocation.html).

## 9. Removal usually removes a name

For a regular file:

```bash
rm -- obsolete.txt
```

The command requests removal of a directory entry. With POSIX `unlink()`, other hard links continue to name the file. After the last link is removed, open references can still keep the contents available until those references close. See [POSIX `unlink()`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/unlink.html).

This explains a common operational surprise: deleting a large active log may not immediately free space until the writer closes its open file descriptor.

Command-line removal does not normally move content to a desktop trash system. Recovery may be difficult or impossible.

## 10. Directory removal is intentionally constrained

`rmdir` removes empty directories:

```bash
rmdir empty-directory
```

Its refusal to remove nonempty directories is a useful safety property.

Recursive removal broadens scope through an entire tree. Never teach or use `rm -rf` as a generic response to permission, build, or cleanup problems. Before any recursive removal:

1. resolve the exact target,
2. reject empty or broad values,
3. ensure the target is inside the intended boundary,
4. inspect the tree,
5. consider a recoverable move instead,
6. and verify after the operation.

## 11. Globs can silently broaden or shrink scope

The shell expands a pattern before invoking the utility:

```bash
printf '%q\n' ./*.tmp
```

Inspecting with `printf` is safer than first discovering the expansion through `rm`.

Patterns also have edge cases:

- `*` normally omits leading-dot names,
- an unmatched pattern may remain literal in default Bash,
- configuration can change unmatched-pattern behavior,
- and a variable that expands to an empty string may change a constructed path.

Do not attempt to include hidden files with patterns such as `.*`; that style is difficult to reason about and can include special entries on some systems.

## 12. Quoting preserves one pathname, not correctness

This preserves the variable value as one argument:

```bash
rm -- "$target"
```

Quoting prevents splitting and pathname expansion. It does not prove that `$target` names the intended object.

Safety needs both syntactic and semantic checks:

```text
quote the value     → preserve its argument boundary
resolve the path    → check its scope under the expected directory
inspect the object  → understand current state
```

## 13. Prefer reversible transitions

When practical, stage changes before deletion:

```bash
mkdir -p -- quarantine
mv -- candidate.txt quarantine/
```

After verification and an appropriate retention period, the quarantine can be cleaned deliberately.

Version control, snapshots, backups, object versioning, and trash systems provide different recovery guarantees. A copy in the same directory is not a backup against disk failure, account compromise, or broad deletion.

## 14. Verify outcomes independently

Do not infer success only from silence. Inspect the expected postcondition:

```bash
test -f final.txt || {
  printf '%s\n' 'final file missing' >&2
  exit 1
}
```

For important content, compare sizes or cryptographic hashes as appropriate. For a rename, verify both that the destination exists and that the obsolete source name is gone.

The correct verification depends on the guarantee required.

## 15. Common misconceptions

### “`rm` erases bytes immediately”

It normally removes directory entries. Open references, links, filesystem behavior, and storage reuse affect what happens next.

### “`mv` is always atomic”

Same-filesystem rename can be atomic; cross-filesystem movement may be copy-and-remove.

### “Quotes make a destructive command safe”

They preserve argument boundaries. They cannot validate intent.

### “Interactive prompts make automation safe”

Interactive use relies on a person reading and answering the prompt. A command can also read the response from redirected standard input. Automation needs explicit preconditions and failure behavior.

### “A recursive flag is just a convenience”

It changes one-object scope into tree scope and deserves a higher review threshold.

## 16. Platform comparison

| Concern | Linux/GNU tools | macOS/BSD tools | Windows/PowerShell |
| --- | --- | --- | --- |
| Recursive copy options | commonly `cp -R` or `-r` | `cp -R`; details differ | `Copy-Item -Recurse` |
| Removal recovery | no default trash behavior | no default trash behavior | `Remove-Item` also bypasses Explorer Recycle Bin |
| Atomic rename | filesystem- and boundary-dependent | filesystem- and boundary-dependent | filesystem- and sharing-dependent |
| Metadata preservation | explicit options required | options differ | object/provider semantics differ |

Cross-platform tools should specify required guarantees instead of assuming identical flags.

## Core Computer Science Concept

Filesystem changes are **state transitions with preconditions and postconditions**.

```text
precondition → operation → postcondition
```

Idempotence, atomicity, durability, and reversibility are separate properties. A command can have one without the others.

## Engineering Connections

- Deployments often publish by atomic same-filesystem rename.
- Database migrations use the same precondition-and-verification discipline.
- Object stores may implement “rename” as copy plus delete.
- Build systems isolate generated outputs so cleanup has a narrow boundary.
- Incident recovery depends on backups tested before destructive maintenance.

## From the Field

A cleanup script constructs `"$build_root/output"`. When `build_root` is unexpectedly empty, the result becomes `/output`, a valid absolute path outside the project.

Quoting worked perfectly. Validation was missing. A safe implementation establishes a trusted root and proves that the resolved target remains beneath it.

## Engineering Review

### What problem does this solve?

It provides a disciplined way to change filesystem state without relying on optimistic assumptions.

### Why was it designed this way?

Unix exposes small operations over names and objects; their composition gives flexibility while leaving policy to the caller.

### When should I use it?

Use the inspect–constrain–change–verify sequence for routine work, scripts, deployments, and maintenance.

### When should I avoid it?

Avoid basic commands when the job needs transactions, synchronization, durable backups, access coordination, or application-aware migration.

### How does this make me a better engineer?

You can reason about scope, state-dependent behavior, atomicity, and recovery before mutation.

### How does this reduce waste?

Precise operations prevent rework, data loss, blocked automation, and time-consuming recovery.

## Handbook Principle #14

> Inspect before mutation, constrain destructive scope, prefer reversible transitions, and verify the postcondition independently.

## Practical Observation

Use Bash on Linux or macOS. Before running the exercise, predict what a reader opening `report.txt` would see if validation rejects `report.next`.

```bash
(
  set -eu
  practice=$(mktemp -d)
  printf 'practice=%s\n' "$practice"
  cd -- "$practice"

  printf '%s\n' 'version=1' > report.txt
  cp -- report.txt report.backup

  printf '%s\n' 'incomplete' > report.next
  if grep -qx 'version=2' report.next; then
    mv -- report.next report.txt
  else
    printf '%s\n' 'validation rejected the staged report'
  fi
  grep -qx 'version=1' report.txt

  printf '%s\n' 'version=2' > report.next
  grep -qx 'version=2' report.next
  mv -- report.next report.txt
  grep -qx 'version=2' report.txt
  test ! -e report.next
  printf '%s\n' 'published version 2'

  cp -- report.backup report.next
  grep -qx 'version=1' report.next
  mv -- report.next report.txt
  cmp -- report.backup report.txt
  printf '%s\n' 'restored version 1'

  rm -- report.txt report.backup
  cd ..
  rmdir -- "$practice"
)
```

The output reports a rejection, then publication, then recovery. The `grep -qx` checks require an exact matching line in these one-line files. A failed check outside the `if` stops the exercise and leaves the temporary directory available for inspection. The parent shell stays in its original directory.

Apply the same sequence to a generated configuration by substituting the application's own validation command. If other processes depend on the file, use the owning service's reload procedure and verify the configuration it actually loaded.

### Practice: observe how a bracketed filename is selected

A filename contains brackets that are meaningful to wildcard matchers. Before applying a file operation, check which name the shell or cmdlet will select. In an empty practice directory create `report[1].txt` with the contents `literal record` and `report1.txt` with `pattern record`.

For Bash, compare an unquoted pattern and a quoted operand.

```bash
cat -- report[1].txt
cat -- 'report[1].txt'
```

For PowerShell, keep the argument spelling quoted and change the parameter.

```powershell
Get-Content -Path 'report[1].txt'
Get-Content -LiteralPath 'report[1].txt'
```

Each pair prints `pattern record` followed by `literal record`. [Bash performs filename expansion on unquoted pattern characters](https://www.gnu.org/software/bash/manual/html_node/Filename-Expansion.html). [PowerShell's `Get-Content` documents literal selection separately from wildcard paths](https://learn.microsoft.com/powershell/module/microsoft.powershell.management/get-content#-literalpath). In the PowerShell example, quoting preserves the argument passed to the cmdlet. The parameter controls how the cmdlet uses that argument.

## References

- [POSIX rename](https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html)
- [POSIX unlink](https://pubs.opengroup.org/onlinepubs/9799919799/functions/unlink.html)
- [GNU Coreutils cp](https://www.gnu.org/software/coreutils/manual/html_node/cp-invocation.html)
- [GNU Coreutils mv](https://www.gnu.org/software/coreutils/manual/html_node/mv-invocation.html)
- [GNU Coreutils target directory options](https://www.gnu.org/software/coreutils/manual/html_node/Target-directory.html)

## Looking Ahead

Chapter 15 stops changing files and asks a different question: how can a filesystem tree be queried precisely by name, type, size, time, and other metadata?
