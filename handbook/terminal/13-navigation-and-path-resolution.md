# Chapter 13: Navigation and Path Resolution

A command that names a file depends on two things: the pathname supplied and the process's current working directory. Navigation becomes reliable when both are explicit.

The central idea is:

> A pathname is an instruction for resolving a name from a starting directory; predict that resolution before acting on the result.

## 1. Location is process state

Every user process has a current working directory. Relative pathname lookup normally starts there ([Linux `path_resolution(7)`](https://man7.org/linux/man-pages/man7/path_resolution.7.html)). A shell reports its own with:

```bash
pwd
```

When the shell launches a child, the child normally inherits that directory. Relative pathnames passed to the child are resolved from the child's working directory.

```text
shell working directory: /home/ada/project
relative pathname:       docs/guide.md
resolved object:         /home/ada/project/docs/guide.md
```

The terminal window does not own this location. The shell process does. Two shells displayed in two tabs can have different working directories.

## 2. Absolute and relative pathnames

An absolute pathname begins at the filesystem root:

```text
/home/ada/project/docs/guide.md
```

A relative pathname begins at the process's current working directory:

```text
docs/guide.md
```

Absolute paths are independent of the current directory but tied to one filesystem layout. Relative paths are portable within a project but depend on execution context.

Neither is inherently better. Choose based on the boundary you want to make explicit.

## 3. Directory entries form the route

A pathname is resolved component by component:

```text
docs/reference/api.md
 │       │       └─ entry api.md inside reference
 │       └───────── entry reference inside docs
 └───────────────── entry docs inside the starting directory
```

Intermediate components must resolve to searchable directories. The final component may identify a regular file, directory, symbolic link, device, or another filesystem object.

Repeated separators and `.` can often be normalized, but symbolic links and `..` make naive string cleanup different from actual filesystem resolution. The kernel resolves objects; text manipulation merely rewrites names.

## 4. The special entries `.` and `..`

`.` refers to the current directory in pathname resolution:

```bash
ls .
./tools/check
```

`..` refers to the parent directory:

```bash
cd ..
ls ../shared
```

These are not instructions to “go somewhere” by themselves. They are pathname components. `cd` changes the shell's directory to the object resolved by its operand.

At the filesystem root, `/..` still resolves to `/`.

## 5. Home-directory shorthand is shell expansion

In Bash, an unquoted leading tilde can expand before a command runs:

```bash
printf '%s\n' ~
ls ~/projects
```

`~` is not a directory entry and most external programs do not expand it. The shell changes the word first.

Quoting can prevent tilde expansion:

```bash
printf '%s\n' '~'
```

Use `$HOME` when the value is data inside a larger quoted word:

```bash
printf '%s\n' "$HOME/projects"
```

Chapter 18 examines expansion and quoting as a complete evaluation process.

## 6. `cd` must change the current shell

Run:

```bash
cd /tmp
pwd
```

`cd` is a shell builtin because a separate child process cannot permanently change its parent's working directory.

Useful forms include:

```bash
cd              # home directory in Bash
cd -- /tmp      # explicit end of options
cd -            # previous working directory in Bash
```

Check the destination before assuming the change succeeded. In automation, make failure stop the dependent work:

```bash
cd -- project || exit 1
```

Without that check, later relative paths may operate in the wrong directory.

## 7. Logical and physical locations

Symbolic links allow more than one pathname to reach an object. A shell may preserve the logical route used to enter a directory:

```bash
pwd -L
pwd -P
```

`pwd -L` displays the logical path when the shell has a valid logical working directory. `pwd -P` displays the path with symbolic links resolved. Use the options explicitly when the distinction matters.

The same distinction affects navigation. In Bash, `cd -L ..` uses the parent of the logical location, while `cd -P ..` uses the parent of the directory reached after following links. Those parents can be different directory objects. See [POSIX cd](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/cd.html) and [POSIX pwd](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/pwd.html).

## 8. Listing is observation, not navigation

`ls` lists directory entries or information about operands. It does not change location.

```bash
ls
ls -la
ls -ld -- directory
```

The distinction between the last two patterns matters. `ls -l directory` usually lists the directory's contents; `ls -ld directory` describes the directory entry itself.

Treat colored or column-formatted output as presentation for people. Do not parse `ls` in automation: names can contain surprising characters, display escaping varies, and metadata columns vary by implementation and locale.

## 9. Hidden means a naming convention

In Unix environments, entries whose names begin with `.` are omitted by many ordinary listings:

```bash
ls -a
```

The leading dot does not create an access-control boundary. A hidden configuration file is still governed by ordinary permissions and is directly addressable by name.

Also remember that shell glob patterns such as `*` traditionally omit leading-dot names unless configured otherwise. “Everything visible” and “every directory entry” are different sets.

## 10. Pathnames can contain spaces and newlines

Unix pathnames may contain almost any byte except NUL; an individual component cannot contain `/`. Spaces, tabs, quotes, wildcard characters, and newlines may therefore be valid data.

Quote expansions that should remain one pathname:

```bash
target='draft reports/May review.md'
ls -l -- "$target"
```

In Bash and POSIX-style shells, this unquoted form can split or expand the pathname:

```bash
ls -l $target
```

Default `zsh` does not split an unquoted scalar on whitespace. Quoting still makes the intended argument boundary explicit across these shells ([zsh parameter expansion](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Parameter-Expansion); [Bash word splitting](https://www.gnu.org/software/bash/manual/html_node/Word-Splitting.html)).

## 11. Establish location without relying on memory

Before a consequential operation:

```bash
pwd
printf 'target=%q\n' "$target"
```

`printf %q` is a Bash-specific diagnostic that produces reusable shell-escaped output. It helps reveal whitespace and control characters.

A strong interactive sequence is:

```text
locate yourself → inspect the target → constrain the command → perform the action → verify
```

This is more dependable than encoding the current directory in the prompt color and assuming it is correct.

## 12. Project-relative execution

Project tools often assume they run from a repository root. Make that assumption observable:

```bash
project_root=$(git rev-parse --show-toplevel) || exit 1
cd -- "$project_root" || exit 1
```

For a general script, a path relative to the script file and a path relative to the caller's working directory are different contracts. Part VI will address script-location techniques; for now, document which starting directory a command expects.

## 13. Common misconceptions

### “The prompt proves where I am”

The prompt is formatted shell configuration. `pwd` queries the shell's working-directory state.

### “`~` is stored in the filesystem”

It is shell shorthand expanded before pathname resolution.

### “An absolute path is always portable”

It avoids current-directory dependence but embeds a particular filesystem layout.

### “`ls -a` bypasses permissions”

It changes listing selection, not authority.

### “Normal filenames never contain newlines”

Many interfaces encourage simple names, but robust tools cannot assume them when input is untrusted.

## 14. Platform comparison

| Concept | POSIX-style environment | PowerShell on Windows |
| --- | --- | --- |
| Root syntax | `/` | drive roots such as `C:\` and provider roots |
| Home shorthand | shell expands `~` | PowerShell resolves `~` through its provider |
| Separator | `/` | commonly `\`; PowerShell often accepts `/` |
| Case sensitivity | depends on filesystem; commonly sensitive | commonly case-insensitive, case-preserving |
| Current location | process working directory | location can also belong to a PowerShell provider |

Git Bash, WSL, containers, remote shells, and native Windows programs can expose different pathname namespaces on the same computer. Always identify which environment resolves the path.

## Core Computer Science Concept

Path resolution is **name lookup in a hierarchy**. Each component selects an entry relative to a directory object, while the working directory supplies implicit context for relative names.

Implicit context makes interactive work concise. It also creates hidden coupling. Reliable systems either control that context or use names whose starting point is explicit.

## Engineering Connections

- Build tools choose a project root before resolving configuration.
- Web servers map URL paths into separate filesystem or object-store namespaces.
- Containers present a filesystem root different from the host's.
- CI runners frequently start in a checkout directory that differs from a laptop path.
- Path traversal vulnerabilities arise when untrusted components influence resolution beyond an intended root.

## From the Field

A cleanup command assumes it runs in a generated-output directory. A failed `cd` leaves the shell in the repository root, and the following relative removal targets source files instead.

The primary defect is not the removal command. It is allowing a required context change to fail without stopping dependent work.

## Engineering Review

### What problem does this solve?

It makes filesystem location and pathname interpretation predictable.

### Why was it designed this way?

Hierarchical names provide compact, composable references, while a per-process working directory supplies convenient local context.

### When should I use it?

Reason explicitly about paths whenever commands depend on location, cross environment boundaries, or modify files.

### When should I avoid it?

Avoid depending on an undocumented working directory in reusable automation. Establish or validate the required context.

### How does this make me a better engineer?

You can separate a textual pathname, its starting context, and the filesystem object ultimately resolved.

### How does this reduce waste?

Explicit location prevents “works on my machine” failures, misplaced outputs, and operations performed in the wrong directory.

## Handbook Principle #13

> Treat the working directory as input, and resolve every consequential pathname from a context you have verified.

## Practical Observation

Use Bash on macOS or Linux with a filesystem that supports symbolic links. Predict where `cd ..` lands after you enter a symbolic link that points two levels down.

```bash
(
  set -eu
  practice=$(mktemp -d)
  printf 'practice=%s\n' "$practice"
  cd -P -- "$practice"
  root=$(pwd -P)

  mkdir -p actual/work
  ln -s actual/work shortcut
  cd -L -- ./shortcut
  printf 'logical path: %s\n' "$(pwd -L)"
  printf 'physical path: %s\n' "$(pwd -P)"

  logical_parent=$(cd -L .. && pwd -P)
  physical_parent=$(cd -P .. && pwd -P)
  test "$logical_parent" = "$root"
  test "$physical_parent" = "$root/actual"
  printf 'logical parent: %s\n' "$logical_parent"
  printf 'physical parent: %s\n' "$physical_parent"

  child_location=$(sh -c 'pwd -P')
  test "$child_location" = "$root/actual/work"
  printf 'child working directory: %s\n' "$child_location"

  cd -P -- "$root"
  rm -- shortcut
  rmdir -- actual/work actual
  cd ..
  rmdir -- "$root"
)
```

The logical route entered `shortcut` from the practice directory, so logical navigation returns there. The physical route entered `actual/work`, so its parent is `actual`. The child inherits the current working-directory object `actual/work`. An inherited `PWD` value can still describe the logical route to that object.

## Looking Ahead

Navigation observes and changes process location. Chapter 14 uses that verified context to create, copy, move, and remove filesystem entries safely.

### Practice: inspect path grammar before resolving a name

A configuration file carries paths from multiple platforms. Before resolving one, identify which path grammar describes it. In Python 3.11 or later, compare these Windows spellings without opening any filesystem locations.

```python
from pathlib import PurePosixPath, PureWindowsPath

examples = (
    (r"C:work\report.txt", "C:", False),
    (r"\work\report.txt", "\\", False),
    (r"C:\work\report.txt", "C:\\", True),
    (r"\\files.example.test\reports\report.txt", "\\\\files.example.test\\reports\\", True),
)
for spelling, anchor, absolute in examples:
    path = PureWindowsPath(spelling)
    assert (path.anchor, path.is_absolute()) == (anchor, absolute)
    print(spelling, repr(path.anchor), path.is_absolute())

posix = PurePosixPath(r"C:\work\report.txt")
assert posix.parts == (r"C:\work\report.txt",) and not posix.is_absolute()
assert PurePosixPath("/work/report.txt").is_absolute()
print("POSIX parser kept the Windows-looking spelling as one component")
```

[Python's pure paths parse platform conventions without performing I/O](https://docs.python.org/3.14/library/pathlib.html#pure-paths). On Windows, `C:work\report.txt` depends on the current directory for drive C. `\work\report.txt` supplies a root but still needs a drive. The fixture classifies names and leaves access, mounts, and existence for the filesystem where they will be used.

## References

- [Linux manual: `path_resolution(7)`](https://man7.org/linux/man-pages/man7/path_resolution.7.html)
- [GNU Bash manual: tilde expansion](https://www.gnu.org/software/bash/manual/html_node/Tilde-Expansion.html)
- [GNU Bash manual: word splitting](https://www.gnu.org/software/bash/manual/html_node/Word-Splitting.html)
- [zsh manual: parameter expansion](https://zsh.sourceforge.io/Doc/Release/Expansion.html#Parameter-Expansion)
- [POSIX cd](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/cd.html)
- [POSIX pwd](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/pwd.html)
