# Chapter 16: Searching Text and Working with Regular Expressions

Text search is not simply “look for some characters.” It combines an input boundary, a pattern language, selection semantics, output formatting, and an exit-status contract.

The central idea is:

> Constrain the input set, choose the smallest pattern language that expresses the question, and treat matches, output, and exit status as separate results.

## 1. Search is a selection operation

By default, `grep` reads text records and writes selected lines:

```bash
grep 'ERROR' application.log
```

Conceptually:

```text
input lines → pattern predicate → selected lines
```

The normal output answers “which records matched?” The exit status answers “did selection occur, or did an error occur?” Diagnostics describe operational problems.

## 2. Start with a literal question

If the desired text is literal, say so:

```bash
grep -F 'price=$5.00' invoice.txt
```

`-F` treats the pattern as fixed strings rather than regular expressions. This avoids accidental meaning for characters such as `.`, `*`, `[`, or `$` and can communicate intent more clearly.

Do not reach for regex syntax when exact substring search solves the problem.

## 3. A regular expression describes text structure

A regular expression is a pattern language. With extended regular expressions:

```bash
grep -E '^(INFO|WARN|ERROR):' application.log
```

Selected operators include:

| Form | Meaning in a common extended regex |
| --- | --- |
| `^` | start of line |
| `$` | end of line |
| `.` | one matching character |
| `[abc]` | one character from a set |
| `[^abc]` | one character outside a set |
| `*` | zero or more of the preceding atom |
| `+` | one or more of the preceding atom |
| `?` | zero or one of the preceding atom |
| `(a\|b)` | grouped alternatives |

Regex dialects differ. “Regular expression” does not identify one universal language.

## 4. Basic and extended regex are different interfaces

Traditional `grep` uses basic regular expressions by default. `grep -E` selects extended regular expressions.

The same conceptual operator can require different escaping between dialects. Prefer an explicit mode and a readable pattern over punctuation optimized for brevity.

```bash
grep -E '^(GET|POST) ' access.log
```

Perl-compatible regex options exist in some implementations, including GNU `grep -P` and ripgrep's optional modes, but they are not a portable baseline. Use them only for a demonstrated requirement.

## 5. Quote the pattern for the shell

This protects regex characters from shell interpretation:

```bash
grep -E '^[[:space:]]*#' settings.conf
```

Single quotes are a strong default for static patterns. If shell data must become part of a search, first ask whether fixed-string mode is safer:

```bash
needle='a[b]'
grep -F -e "$needle" -- data.txt
```

`-e` identifies the pattern even when its value starts with `-`. Quoting preserves the value as a single shell argument and `-F` gives pattern characters their literal meaning. `grep` still treats a newline inside the value as a separator between patterns. If the application accepts exactly one search term, reject embedded newlines at its input boundary. See [GNU grep matching control](https://www.gnu.org/software/grep/manual/html_node/Matching-Control.html).

## 6. Globs and regex solve different matching problems

Compare:

```bash
find . -name '*.log' -print
grep -E '.*\.log' names.txt
```

In a glob, `*` matches a sequence by itself. In a regex, `*` repeats the preceding atom, so `.*` means a sequence of matching characters.

The shell can interpret globs, `find -name` can interpret glob-like patterns, and `grep` can interpret regex. Always identify which component owns the pattern.

## 7. Scope inputs before optimizing patterns

Recursive search can visit far more than intended:

```bash
grep -R 'TODO' .
```

Prefer a constrained root and exclusions appropriate to the implementation:

```bash
grep -r --exclude-dir=.git --include='*.md' 'TODO' handbook
```

In GNU `grep`, `-r` follows symbolic links named on the command line and skips links found during traversal. `-R` follows links encountered inside the tree too. Use the narrower traversal when investigating a project, and pass a more specific root when only one part of the project matters. Check the local manual for recursive options on other implementations. See [GNU grep file and directory selection](https://www.gnu.org/software/grep/manual/html_node/File-and-Directory-Selection.html).

## 8. Output format serves a consumer

Useful reporting modes include:

```bash
grep -n 'ERROR' application.log       # line numbers
grep -H 'ERROR' ./*.log               # filenames
grep -l 'ERROR' ./*.log               # matching filenames only
grep -c 'ERROR' application.log       # selected-line count
grep -C 2 'ERROR' application.log     # surrounding context
```

`grep -c` counts selected lines, not necessarily the number of non-overlapping matches. A line containing the pattern three times still contributes one selected line.

Choose output for people or machines intentionally. Decorative color should generally be disabled when output is parsed.

## 9. Exit status distinguishes match, no match, and error

POSIX defines three outcomes for `grep`.

```text
0   at least one line selected
1   no line selected
>1  error
```

GNU `grep` uses 2 for errors. In quiet mode, a selected line can yield status 0 even if an error was reported for another input. Use ordinary search and redirect its selected output when a check must detect input errors across all files. See [POSIX grep](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/grep.html) and [GNU grep exit status](https://www.gnu.org/software/grep/manual/html_node/Exit-Status.html).

```bash
if grep -Fx -e 'enabled=true' -- settings.conf >/dev/null; then
  printf '%s\n' 'feature enabled'
else
  status=$?
  case $status in
    1) printf '%s\n' 'enable flag absent' ;;
    *) exit "$status" ;;
  esac
fi
```

`-x` requires the entire line to match, so a commented example containing `enabled=true` is ignored. The error branch preserves the failure status and leaves diagnostics on standard error.

## 10. Empty patterns and empty input need policy

An empty pattern selects every input line, including blank lines. An empty pattern file supplied with GNU `grep -f` contains zero patterns and selects no lines. See [GNU grep matching control](https://www.gnu.org/software/grep/manual/html_node/Matching-Control.html).

If an empty search term is invalid for an application, validate it before invoking the tool:

```bash
test -n "$needle" || {
  printf '%s\n' 'search term must not be empty' >&2
  exit 2
}
```

An empty input file normally produces no selected lines and a no-match status. That may mean “valid empty result” or “upstream failure”; the surrounding workflow decides.

## 11. Locale affects character interpretation

Character classes, ranges, case folding, and which byte sequences form characters can depend on locale.

Prefer named classes for intent:

```bash
grep -E '^[[:digit:]]+$' identifiers.txt
```

For byte-oriented reproducible behavior, a command may intentionally use:

```bash
LC_ALL=C grep -F 'token' data.bin
```

That is a contract change, not a universal performance trick. It may be inappropriate for human-language text.

## 12. Binary detection is implementation behavior

GNU `grep` may classify input as binary and suppress normal matching output. Options can force text treatment or skip binary files, but sending arbitrary bytes to a terminal can produce confusing or unsafe display effects.

If the data is genuinely structured or binary, use a format-aware tool. Search heuristics do not turn arbitrary bytes into trustworthy text.

## 13. Ripgrep is a practical extension

After understanding the native model, `rg` provides fast recursive project search with useful defaults:

```bash
rg -n -F 'TODO' handbook
rg -n --glob '*.md' 'Chapter [0-9]+' .
```

Ripgrep commonly respects ignore files and skips hidden or binary data by default. Those defaults are excellent for source trees but mean “search this directory” does not automatically mean “read every entry.”

Use `rg --help` and its official guide to inspect the exact selection rules. Tool convenience never removes the need to define scope.

## 14. Search structured data structurally

This is fragile:

```bash
grep '"status": "ready"' response.json
```

Equivalent JSON can vary in whitespace, ordering, escaping, and nesting. Use a JSON parser when the question concerns JSON fields. The same principle applies to CSV, XML, logs with schemas, and compressed formats.

Text search is appropriate when line-oriented text representation is itself the contract.

## 15. Debug patterns with controlled fixtures

Create a small representative input:

```bash
printf '%s\n' \
  'INFO: started' \
  'WARN: retrying' \
  'ERROR: unavailable' > sample.log

grep -nE '^(WARN|ERROR):' sample.log
```

Test:

- a match,
- no match,
- malformed or missing input,
- surprising punctuation,
- non-ASCII text when relevant,
- and the exit status for each case.

The fixture is an executable statement of pattern intent.

## 16. Common misconceptions

### “Regex and shell wildcards are the same”

They are different languages often interpreted by different components.

### “No output means the command failed”

It may mean a valid no-match result. Inspect the documented exit status.

### “`grep -c` counts every occurrence”

It normally counts selected lines.

### “Recursive search reads everything”

Links, ignores, binaries, permissions, devices, and implementation defaults affect the input set.

### “A more powerful regex is always better”

Literal search and format-aware parsers are often clearer and safer.

## 17. Platform comparison

| Concern | POSIX/GNU `grep` | macOS/BSD `grep` | PowerShell |
| --- | --- | --- | --- |
| Literal search | `grep -F` | `grep -F` | `Select-String -SimpleMatch` |
| Extended regex | `grep -E` | `grep -E` | .NET regular expressions by default |
| Recursive options | GNU-specific details | details differ | pipeline over filesystem objects |
| Project-aware tool | `rg` when installed | `rg` when installed | `rg` or `Select-String` |

Patterns must be reviewed when moving between regex engines, not merely between operating systems.

## Core Computer Science Concept

Text search applies a **predicate over a sequence of records**. A regex is a compact recognizer for a language of strings; the tool combines that recognizer with input traversal and result reporting.

Separating recognizer, input set, and output contract prevents a clever pattern from hiding a badly scoped search.

## Engineering Connections

- Source search accelerates code comprehension and refactoring.
- Monitoring rules fail when log representation changes without a stable schema.
- Security filters are dangerous when approximate regex matching stands in for parsing.
- CI conditions need explicit treatment of no-match versus operational error.
- Database indexes and search engines apply the same selection idea with different data structures and guarantees.

## From the Field

A CI check runs `grep -q forbidden generated.log` under a fail-on-any-nonzero wrapper. An empty, valid report produces status 1 and fails the build as if the search crashed.

The repair is to encode the three-state contract: match, no match, and error. Flattening every nonzero status destroyed useful meaning.

## Engineering Review

### What problem does this solve?

It selects relevant text records from a defined input set using literal or pattern-based criteria.

### Why was it designed this way?

Separating the pattern, inputs, selected output, diagnostics, and status makes search composable in interactive and automated workflows.

### When should I use it?

Use it for line-oriented text, source trees, logs, and quick investigations whose representation is understood.

### When should I avoid it?

Avoid regex as a substitute for parsing structured or adversarial data when correctness depends on the structure.

### How does this make me a better engineer?

It teaches precise predicates, dialect awareness, scope control, and three-state result handling.

### How does this reduce waste?

Well-scoped searches replace manual browsing while preventing noisy results and false automation failures.

## Handbook Principle #16

> Define the input boundary, use the least powerful sufficient pattern, and preserve the difference between match, no match, and error.

## Practical Observation

In Bash on Linux or macOS, predict which records each pattern selects and what status each of the last two searches returns. Use a fresh directory so the missing-file case is reproducible.

```bash
(
  set -eu
  practice=$(mktemp -d)
  printf 'practice=%s\n' "$practice"
  cd -- "$practice"

  printf '%s\n' 'cost=5.00' 'cost=5000' 'status=ready' > records.txt

  grep -n 'cost=5.00' records.txt
  grep -nFx -e 'cost=5.00' -- records.txt

  grep -Fx -e 'status=failed' -- records.txt || printf 'no match: %s\n' "$?"
  grep -Fx -e 'status=ready' -- records.txt absent.txt ||
    printf 'input error: %s\n' "$?"

  rm -- records.txt
  cd ..
  rmdir -- "$practice"
)
```

The regular expression selects both cost lines because `.` matches the literal period or a digit. The exact fixed-string search selects only line 1. A search for `status=failed` returns 1. The last search prints the matching line from `records.txt` and reports a missing input on standard error. Its exit status is 2 with GNU `grep` and greater than 1 under the POSIX contract.

### Practice: compare search case and empty-result behavior

A filter that returns no records can succeed, and two search tools can select different rows with the same pattern. In an empty practice directory create `status.txt` with two lines, `READY r17` and `ready r18`.

In Bash with GNU grep, inspect the selected line and capture the status of the unmatched pattern.

```bash
grep '^ready' status.txt
missing=0
grep '^finished' status.txt || missing=$?
printf 'no-match exit %s\n' "$missing"
```

In PowerShell, count returned match objects and make read errors terminate the check.

```powershell
$normal = @(Select-String -LiteralPath status.txt -Pattern '^ready' -ErrorAction Stop)
$sensitive = @(Select-String -LiteralPath status.txt -Pattern '^ready' -CaseSensitive -ErrorAction Stop)
$empty = @(Select-String -LiteralPath status.txt -Pattern '^finished' -ErrorAction Stop)
"counts $($normal.Count) $($sensitive.Count) $($empty.Count)"
```

The Bash run prints `ready r18` and `no-match exit 1`. The PowerShell counts are `2 1 0`. [GNU grep defines its no-match status](https://www.gnu.org/software/grep/manual/html_node/Exit-Status.html), and [Select-String documents case sensitivity](https://learn.microsoft.com/powershell/module/microsoft.powershell.utility/select-string#-casesensitive). Decide what an empty selection means for the workflow before handling a tool's completion result.

## References

- [POSIX grep](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/grep.html)
- [GNU grep matching control](https://www.gnu.org/software/grep/manual/html_node/Matching-Control.html)
- [GNU grep file and directory selection](https://www.gnu.org/software/grep/manual/html_node/File-and-Directory-Selection.html)
- [GNU grep exit status](https://www.gnu.org/software/grep/manual/html_node/Exit-Status.html)

## Looking Ahead

Search selects records. Chapter 17 broadens the data workflow to viewing, counting, ordering, selecting fields, and transforming text while preserving its representation contract.
