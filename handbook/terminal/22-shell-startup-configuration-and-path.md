# Chapter 22: Shell Startup, Configuration, and `PATH`

A shell session begins with program defaults, invocation mode, inherited environment, and selected startup files. Configuration is executable code that changes every later command.

The central idea is:

> Keep shell startup small, traceable, conditional on the right session type, and recoverable from a clean shell that does not load it.

## 1. Configuration creates implicit context

Shell configuration can change:

- environment variables,
- command resolution,
- aliases and functions,
- completion,
- line editing,
- prompt behavior,
- history policy,
- locale,
- and shell options.

This convenience becomes hidden coupling when a command works only because an undocumented startup file changed its environment.

## 2. Identify the shell and its mode

Do not infer the running shell solely from `$SHELL`. That environment variable commonly records a user's configured login shell, not necessarily the current process.

In Bash, inspect Bash-specific state:

```bash
printf 'Bash version: %s\n' "$BASH_VERSION"
case $- in
  *i*) printf '%s\n' 'interactive Bash' ;;
  *)   printf '%s\n' 'non-interactive Bash' ;;
esac
```

A shell may be:

- interactive or non-interactive,
- a login or non-login shell,
- invoked as `bash` or compatibility name `sh`,
- started normally or with files disabled,
- local, remote, embedded, or launched by another application.

Startup behavior depends on those facts.

## 3. Bash selects startup files by invocation mode

For a normal interactive login Bash shell, the documented sequence is broadly:

```text
/etc/profile
then the first readable one of:
  ~/.bash_profile
  ~/.bash_login
  ~/.profile
```

An interactive non-login Bash shell normally reads:

```text
~/.bashrc
```

A common arrangement has `~/.bash_profile` explicitly source `~/.bashrc`:

```bash
if test -f "$HOME/.bashrc"; then
  . "$HOME/.bashrc"
fi
```

In this arrangement the login profile loads `~/.bashrc` explicitly. For `bash -l`, Bash also processes login startup files when the shell is noninteractive. See [Bash startup files](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html).

## 4. Non-interactive shells are intentionally different

When Bash starts noninteractively to run a local script, it normally expands `BASH_ENV` if set and sources the resulting filename directly. Bash uses the supplied filename without searching `PATH` for it. A shell invoked as `sh` follows different startup rules, and noninteractive Bash started through a remote-shell daemon may read `~/.bashrc`. See [Bash startup files](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html).

Do not set `BASH_ENV` casually or rely on interactive aliases inside scripts. Automated execution should declare the environment it needs.

This explains many differences among:

```text
terminal command
shell script
CI step
cron or scheduler job
SSH remote command
IDE task
```

The command text can be identical while startup inputs differ.

## 5. `PATH` is ordered command-resolution policy

`PATH` is a colon-separated list in Unix-like environments:

```bash
printf '%s\n' "$PATH" | tr ':' '\n'
```

When Bash searches `PATH` for an external command, the first matching executable wins. Aliases, functions, builtins, and remembered external paths can affect which command actually runs. A pathname containing a slash selects that path directly. See [Bash command search and execution](https://www.gnu.org/software/bash/manual/html_node/Command-Search-and-Execution.html).

```text
PATH=/opt/team/bin:/usr/local/bin:/usr/bin:/bin
     first match wins ────────────────────────→
```

Order is behavior. Adding a directory can replace which implementation a familiar name resolves to.

## 6. Modify `PATH` without destroying it

To prepend one trusted directory:

```bash
export PATH="$HOME/.local/bin${PATH:+:$PATH}"
```

To append:

```bash
export PATH="${PATH:+$PATH:}$HOME/.local/bin"
```

Prepending gives the new directory priority. Appending preserves priority for existing system locations.

Before changing it, verify:

- the directory exists,
- it is controlled by an appropriate identity,
- empty path entries are not introduced,
- duplication will not grow on repeated sourcing,
- and the desired precedence is explicit.

In Bash an empty `PATH` component means the current directory. The conditional expansions above add a separator only when the previous `PATH` is nonempty. Inspect the previous value for existing leading, trailing, or doubled separators too. See [Bash variables](https://www.gnu.org/software/bash/manual/html_node/Bash-Variables.html).

## 7. Command caches can preserve an older resolution

Bash can remember external command locations. After installing a replacement or changing filesystem state, inspect and clear resolution deliberately:

```bash
type -a tool
hash -t tool 2>/dev/null
hash -r
command -v tool
```

Assigning `PATH` clears Bash's remembered command locations. Installing a new executable into an earlier directory without assigning `PATH` can leave the older executable cached. `type -a` lists alternatives, `hash -t` shows the remembered pathname, and `hash -r` clears the table. See [Bash hash](https://www.gnu.org/software/bash/manual/html_node/Bourne-Shell-Builtins.html).

Always verify the selected command after configuration changes.

## 8. Aliases are interactive textual conveniences

Bash expands eligible aliases when it reads a command. It leaves alias expansion off in noninteractive shells unless `expand_aliases` is enabled. See [Bash aliases](https://www.gnu.org/software/bash/manual/html_node/Aliases.html).

```bash
alias ll='ls -la'
```

Aliases are useful for short interactive abbreviations. They are limited for arguments and can make copied commands behave differently.

Avoid changing safety semantics invisibly:

```bash
alias rm='rm -i'
```

Such an alias may encourage habits that fail in scripts or other machines. Safety should live in the workflow, not depend on an optional prompt alias.

## 9. Functions express reusable shell behavior

A function can accept arguments and compose commands:

```bash
croot() {
  local root
  root=$(git rev-parse --show-toplevel) || return
  cd -- "$root" || return
}
```

Functions run in the current shell, so they can intentionally change its state. They are suitable for small interactive workflows.

When logic grows, requires tests, needs portability, or performs consequential automation, move it into a versioned script with an explicit interface.

## 10. The prompt should reveal useful state cheaply

Bash uses variables such as `PS1` and may run `PROMPT_COMMAND` before displaying a primary prompt.

A prompt can show location, version-control state, environment, or prior status. Every prompt render occurs in the interactive loop, so expensive commands create persistent latency.

Do not place secrets in prompts, terminal titles, or command arguments. Do not treat prompt color as proof of production or privilege context; verify the real environment before consequential work.

## 11. Completion improves correctness as well as speed

Readline provides command-line editing and basic completion. Bash programmable completion can supply command-specific candidates.

Completion reduces spelling mistakes and reveals available objects, but it is not authorization or validation. A completed pathname can still identify the wrong environment or destructive target.

Treat completion output as suggestions derived from current shell state.

## 12. History is sensitive persistent state

Bash can store interactive commands in a history list and later write them to a history file. Configuration variables influence size, filtering, timestamps, and synchronization.

History is valuable for retrieval and incident reconstruction, but commands can contain:

- tokens,
- passwords supplied incorrectly as arguments,
- private URLs,
- customer identifiers,
- and sensitive filesystem paths.

Do not rely on history filters as a secret-management system. Prevent secrets from entering command lines and rotate any credential that does.

## 13. Dotfiles are executable configuration assets

Files such as `.bashrc`, `.bash_profile`, and `.profile` deserve source control, review, and portability discipline when they become important.

A good configuration is:

- small enough to understand,
- split only when boundaries are clear,
- guarded when optional commands may be absent,
- free of machine-specific secrets,
- safe when sourced more than once,
- and testable without replacing the current working setup.

Avoid cloning a large framework into startup merely to obtain one alias or prompt feature. Every dependency adds startup and debugging surface.

## 14. Make repeated sourcing predictable

Users often reload a configuration with:

```bash
. "$HOME/.bashrc"
```

If each load blindly prepends the same directory, `PATH` grows duplicates. If it starts background agents or appends hooks, repeated sourcing can create multiple processes or handlers.

Guard repeatable additions against duplicates. This example prepends a trusted directory on the first addition and preserves its existing position on later loads.

```bash
case ":${PATH-}:" in
  *":$HOME/.local/bin:"*) ;;
  *) export PATH="$HOME/.local/bin${PATH:+:$PATH}" ;;
esac
```

Configuration reload is not always equivalent to starting a fresh shell because old variables, functions, aliases, and options may remain.

## 15. Keep a recovery entrance

Bash can start without normal startup files:

```bash
env -u BASH_ENV -u ENV bash --noprofile --norc -i
```

The options skip normal login profiles and interactive startup files. The environment still carries inherited values such as `PATH`. Compare those values separately from any state created by startup code. See [Invoking Bash](https://www.gnu.org/software/bash/manual/html_node/Invoking-Bash.html).

Other useful techniques include:

```bash
bash -n ~/.bashrc
bash --noprofile --rcfile "$HOME/.bashrc" -ix
```

`bash -n` checks shell syntax without executing commands, though it cannot prove runtime correctness. Trace mode can expose sensitive expanded values, so capture and share traces cautiously.

## 16. Debug configuration by subtraction

When startup is slow or broken:

1. reproduce with a clean shell,
2. identify the exact invocation mode,
3. confirm which startup files should be read,
4. syntax-check the relevant files,
5. disable half of the configuration,
6. repeat until the responsible section is isolated,
7. inspect command resolution and environment changes,
8. test in a new shell before closing the recovery shell.

This is the same controlled-experiment method used for application debugging.

## 17. macOS and other shells require their own model

Modern macOS commonly uses Zsh as the default login shell. Zsh has its own startup-file sequence and configuration conventions. Bash installed separately can have a different version and location from the system Bash.

For Zsh, check `ZDOTDIR` and the login and interactive modes before choosing a file. For PowerShell, inspect `$PROFILE` in the specific host that has the problem. It exposes profile paths that depend on the host and user scope. See [Zsh startup files](https://zsh.sourceforge.io/Doc/Release/Files.html) and [PowerShell profiles](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_profiles).

## 18. Common misconceptions

### “`$SHELL` is the current interpreter”

It usually indicates configured login-shell preference, not definitive current-process identity.

### “`.bash_profile` and `.bashrc` are always both loaded”

Bash selects files by invocation mode; one file may explicitly source another.

### “Putting a directory first in `PATH` only adds commands”

It can shadow every same-named command in later directories.

### “Aliases make scripts safer”

Scripts generally should not depend on interactive aliases, and alias presence varies by shell configuration.

### “Reloading `.bashrc` recreates a clean session”

It executes more configuration in the current state and may leave prior definitions behind.

## 19. Platform comparison

| Concern | Bash | Zsh | PowerShell |
| --- | --- | --- | --- |
| Interactive configuration | commonly `~/.bashrc` | commonly `~/.zshrc` | profile paths exposed by `$PROFILE` |
| Login configuration | profile selection rules | Zsh-specific startup sequence | host and scope profiles |
| Command search variable | `PATH` | `PATH` and shell array facilities | `$env:PATH` plus command precedence |
| Completion | Readline and programmable completion | Zsh completion system | PowerShell completers |
| Clean startup | `--noprofile --norc` | Zsh-specific flags | `-NoProfile` |

The durable practice is to identify mode, source files, and command precedence for the actual shell.

## Core Computer Science Concept

Shell startup is **configuration layering and precedence**. Defaults, system files, user files, inherited environment, and interactive changes combine into effective state.

Layering provides customization. Without provenance and precedence rules, it creates configuration drift.

## Engineering Connections

- Application configuration needs explicit source precedence for the same reason.
- CI environments should minimize dependence on interactive user state.
- Dotfile repositories are configuration-as-code at personal scale.
- `PATH` shadowing resembles dependency confusion and namespace precedence defects.
- Fast prompts illustrate latency budgets on frequently executed hooks.

## From the Field

A tool works in a developer's terminal but fails in an IDE task. The terminal is an interactive shell that loads a version-manager function; the IDE launches the executable directly with a different `PATH`.

The durable fix is to configure the toolchain at the launcher boundary or use an explicit executable path, not to keep adding startup files and hoping every launcher reads them.

## Engineering Review

### What problem does this solve?

It makes interactive shell behavior, command resolution, and persistent customization traceable and recoverable.

### Why was it designed this way?

Layered startup allows system defaults and user customization across different invocation modes.

### When should I use it?

Use shell configuration for small interactive environment settings, trusted path additions, completion, and carefully scoped conveniences.

### When should I avoid it?

Avoid hiding project dependencies, production automation, secrets, or large untested programs in interactive startup files.

### How does this make me a better engineer?

It teaches configuration precedence, provenance, idempotence, recovery, and command-resolution security.

### How does this reduce waste?

Small reproducible configuration reduces startup latency, machine drift, and time spent debugging terminal-versus-automation differences.

## Handbook Principle #22

> Treat shell startup as executable configuration: keep it minimal, make precedence visible, verify command resolution, and preserve a clean recovery path.

## Practical Observation

Predict which child shell reads an explicit interactive startup file, which reads `BASH_ENV`, and which only inherits an exported value. Run the comparison from Bash. It uses new fixture files and leaves your startup files alone.

```bash
(
  set -eu
  practice=$(mktemp -d)
  printf 'practice=%s\n' "$practice"

  printf '%s\n' 'printf "%s\n" "read interactive startup"' > "$practice/bashrc"
  printf '%s\n' 'printf "%s\n" "read BASH_ENV"' > "$practice/script-env"
  export INHERITED=visible

  BASH_ENV="$practice/script-env" \
    HISTFILE=/dev/null bash --noprofile --rcfile "$practice/bashrc" -ic 'printf "%s\n" "interactive: $INHERITED"'
  BASH_ENV="$practice/script-env" \
    bash --noprofile --norc -c 'printf "%s\n" "noninteractive: $INHERITED"'
  env -u BASH_ENV \
    bash --noprofile --norc -c 'printf "%s\n" "startup skipped: $INHERITED"'

  rm -- "$practice/bashrc" "$practice/script-env"
  rmdir -- "$practice"
)
```

The first shell reads the supplied interactive startup file. The second reads `BASH_ENV` even though `--noprofile` and `--norc` were passed. The third receives no `BASH_ENV` and all three inherit `INHERITED`. If you run the example without a terminal, the interactive child may report that job control is unavailable.

### Practice: compare an inherited setting with a startup override

A runner starts a shell and a tool reads a different setting than it does locally. First identify the value the shell inherited. Then test whether a startup file overrides it. Run the Bash fixture in a disposable directory.

```bash
printf '%s\n' 'export HANDBOOK_FIXTURE_SOURCE=startup-file' > fixture-startup.sh
env -u BASH_ENV HANDBOOK_FIXTURE_SOURCE=parent \
  bash --noprofile --norc -c 'printf "%s\n" "$HANDBOOK_FIXTURE_SOURCE"'
HANDBOOK_FIXTURE_SOURCE=parent BASH_ENV="$PWD/fixture-startup.sh" \
  bash --noprofile --norc -c 'printf "%s\n" "$HANDBOOK_FIXTURE_SOURCE"'
```

Use a disposable PowerShell 7 process for the matching inheritance check.

```powershell
$env:HANDBOOK_FIXTURE_SOURCE = 'parent'
pwsh -NoProfile -Command '$env:HANDBOOK_FIXTURE_SOURCE'
```

The Bash cases print `parent` and `startup-file`. The PowerShell child prints `parent`. This fixture supplies the Bash startup file explicitly and starts the PowerShell child without profiles. In a runner diagnosis, record the launch mode, the inherited value, and the startup step that changed it. See [Bash startup behavior](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html) and [the PowerShell no-profile option](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_profiles#the-no-profile-parameter).

## References

- [Bash startup files](https://www.gnu.org/software/bash/manual/html_node/Bash-Startup-Files.html)
- [Invoking Bash](https://www.gnu.org/software/bash/manual/html_node/Invoking-Bash.html)
- [Bash command search and execution](https://www.gnu.org/software/bash/manual/html_node/Command-Search-and-Execution.html)
- [Bash variables](https://www.gnu.org/software/bash/manual/html_node/Bash-Variables.html)
- [Bash builtins, including hash](https://www.gnu.org/software/bash/manual/html_node/Bourne-Shell-Builtins.html)
- [Bash aliases](https://www.gnu.org/software/bash/manual/html_node/Aliases.html)
- [Zsh startup files](https://zsh.sourceforge.io/Doc/Release/Files.html)
- [PowerShell profiles](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_profiles)

### Practice: compare LF and CRLF on the actual script runner

A shell script works in your terminal and fails on another runner. Compare its source bytes before treating the error as a change in shell syntax. Use Python 3.11+ with Bash on `PATH`, or pass the full path to the Bash executable as the first argument when running the saved fixture.

```python
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

bash = sys.argv[1] if len(sys.argv) > 1 else shutil.which("bash")
assert bash
source = b"if true; then\n  printf '%s\\n' ready\nfi\n"
fixture_env = {
    key: value for key, value in os.environ.items()
    if key not in {"BASH_ENV", "ENV", "SHELLOPTS"}
}

with TemporaryDirectory() as directory:
    root = Path(directory)
    for kind, content in (("LF", source), ("CRLF", source.replace(b"\n", b"\r\n"))):
        fixture = root / "launch.sh"
        fixture.write_bytes(content)
        result = subprocess.run(
            [bash, "--noprofile", "--norc", fixture.name],
            cwd=root, env=fixture_env, capture_output=True, timeout=10,
        )
        print(kind, "exit", result.returncode, "stdout", result.stdout)
        if kind == "LF":
            assert result.returncode == 0 and result.stdout == b"ready\n"
        if result.returncode:
            print("first diagnostic", result.stderr.splitlines()[0])
```

Record the executable and line-ending bytes with the reproduction. The fixture reports the CRLF result because different Bash builds can handle this case differently. If a repository requires LF for script checkouts, specify and verify it as part of the source contract. See [Git's text and end-of-line attributes](https://git-scm.com/docs/gitattributes#_text).

## Looking Ahead

Chapter 23 combines Part II into an efficient workflow: retrieve commands, investigate safely, compose incrementally, verify results, and recognize when interactive work should become automation.
