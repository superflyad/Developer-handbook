# Chapter 20: Permissions in Daily Work

[Chapter 7](../foundations/07-identity-authentication-authorization-and-permissions.md) separated identity, authentication, authorization, and permissions. This chapter applies that model to ordinary Unix filesystem work.

The central idea is:

> Diagnose access from the requesting process through every directory to the target object, then make the narrowest change that satisfies the requirement.

## 1. “Permission denied” is a conclusion, not a diagnosis

An access attempt involves more than the final file's visible mode:

```text
process credentials
→ namespace and mount boundary
→ search permission on each directory
→ ownership, mode, and ACL evaluation
→ operation-specific checks
→ application policy
```

Changing the final object to mode `777` addresses only one possible layer and often creates an unnecessary exposure.

## 2. Inspect the requesting identity

Start with the process context:

```bash
id
whoami
```

`id` can show the effective user and group memberships available to the current process. Group changes made by an administrator may not appear in an already running login session.

For services, containers, CI jobs, and scheduled tasks, do not assume the identity matches your interactive shell. Inspect the actual launcher and process credentials.

## 3. Read a long listing as fields

A typical listing resembles:

```text
-rw-r----- 1 ada developers 240 Sep 14 10:30 report.txt
```

The leading fields communicate:

```text
-           object type indicator
rw-         owner-class permissions
r--         group-class permissions
---         other-class permissions
ada         owning user
developers  owning group
```

The displayed text is a summary. ACLs, extended attributes, mandatory-access-control systems, mount flags, and platform-specific markers may add constraints.

## 4. File permission bits describe operations

For a regular file:

- read permits reading content,
- write permits modifying content,
- execute permits requesting execution as a program, subject to format and other checks.

Removing a name ordinarily requires write and search permission on its containing directory and search permission along the path. A read-only file can still be removed by a caller with that directory authority. Sticky directories and other policy can restrict removal further. See [POSIX unlink](https://pubs.opengroup.org/onlinepubs/9799919799/functions/unlink.html).

Likewise, read permission does not guarantee meaningful interpretation, and execute permission does not turn arbitrary bytes into a valid executable.

## 5. Directory permission bits have different meanings

For a directory:

- read permits listing entry names,
- write allows changes to directory entries when the caller also has search permission and satisfies the operation's other checks,
- execute means **search**: resolving names through that directory.

These combinations produce behavior that surprises people. A process may know a pathname but be unable to resolve it without search permission on a parent. It may search a directory without being allowed to list every name.

To open `/srv/app/config/settings`, the process needs search access through each directory on the resolved path, including `/srv`, `/srv/app`, and `/srv/app/config`. The operation also needs the applicable access to `settings`. See [Linux path resolution](https://man7.org/linux/man-pages/man7/path_resolution.7.html).

## 6. Symbolic `chmod` expresses a relative policy

Symbolic modes name a class, operation, and permissions:

```bash
chmod u+x tool
chmod g-w report.txt
chmod o= secret.txt
chmod u=rw,g=r,o= report.txt
```

Classes are:

```text
u  owner
g  group
o  other
a  all classes
```

Operators add (`+`), remove (`-`), or set (`=`) permission bits for the classes named. Specify the class when the change must have the same meaning under different creation masks. In a form such as `chmod +x tool`, the omitted class allows the current `umask` to limit which bits are changed. See [POSIX chmod](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/chmod.html).

## 7. Octal modes encode complete bit sets

The familiar values are:

```text
read     4
write    2
execute  1
```

Add them within each class:

```text
7 = read + write + execute
6 = read + write
5 = read + execute
4 = read
```

Examples:

```bash
chmod 600 private-key
chmod 644 public-document
chmod 750 team-tool
```

Numeric modes set the ordinary permission bits for all three classes at once. Check the existing mode first so you preserve access the workflow still needs. Treat special bits and ACLs as additional policy.

## 8. Execute is not a general “fix access” bit

Adding execute permission to data files rarely solves a legitimate need:

```bash
chmod +x data.json
```

Executable scripts also need a valid interpreter directive, readable content under relevant rules, a usable filesystem, and an environment that can locate the interpreter.

Prefer granting only the operation required. Read access and execution authority are distinct.

## 9. Ownership and mode solve different problems

Inspect before changing ownership:

```bash
ls -ld -- shared
id
```

Administrative commands may include:

```bash
chown user file
chgrp developers file
```

Changing ownership affects who controls future permission changes and may have security consequences. Recursive ownership changes are broad mutations and can break applications whose files intentionally have different owners.

Use group-based collaboration or application-specific service ownership instead of repeatedly transferring files between individual users.

## 10. `umask` filters permissions at creation

The process creation mask influences permission bits requested for new objects:

```bash
umask
umask 027
```

A useful model is:

```text
requested permission bits AND complement of umask
= initial permission bits under the ordinary mode-bit rules
```

For example, an application requesting mode `0666` with mask `027` gets `0640` under ordinary mode-bit rules. The mask can clear bits from the request. It cannot add execute permission that the application never requested. Changing the mask affects future creations, and a subshell can set it without changing its parent's mask. See [POSIX umask](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/umask.html).

On Linux, a parent directory's default ACL changes the creation rule. The new object inherits an ACL from the parent and permissions absent from the application's requested mode are cleared. See [Linux umask](https://man7.org/linux/man-pages/man2/umask.2.html) and [Linux ACLs](https://man7.org/linux/man-pages/man5/acl.5.html).

## 11. Privilege escalation crosses a security boundary

`sudo` can run an authorized command with another identity, commonly root:

```bash
sudo command
```

It is not a prefix for making unexplained errors disappear. Before elevation, ask:

- Which protected object requires the operation?
- Why should this identity perform it?
- Can ownership, group membership, or destination design avoid elevation?
- Exactly which command and expansions execute with increased authority?
- What files will become owned by the elevated account?

Shell redirection can occur before `sudo` runs. For example, `sudo printf ... > protected-file` may attempt the redirection as the original shell identity. Understanding the interpreter boundary prevents misleading fixes.

## 12. Shared directories need directory policy

Team collaboration involves more than changing individual files. A shared directory may need:

- a deliberate owning group,
- group write and search permissions,
- a creation mask compatible with collaboration,
- group inheritance behavior where supported,
- and possibly a default ACL.

The set-group-ID bit on a directory commonly makes new entries inherit the directory's group. The sticky bit on shared writable directories restricts who can remove or rename entries under platform rules.

These special bits solve specific shared-directory problems. Apply them only after reading the local documentation and threat model.

## 13. ACLs extend the basic mode model

Access control lists can grant or restrict permissions for additional users and groups. Tools such as `getfacl` and `setfacl` are common on Linux but not universal.

An ACL indicator may appear beside the mode in a long listing. On Linux, an extended ACL's mask limits the owning group and named user and group entries. When the ACL has a mask, the mode's group-class bits correspond to that mask. Inspect the ACL entries to see which of those permissions the requesting identity can actually use. See [Linux ACLs](https://man7.org/linux/man-pages/man5/acl.5.html).

Do not erase ACLs with a broad `chmod` operation while diagnosing. Inspect the extended policy first.

## 14. Other enforcement layers remain possible

An operation permitted by discretionary mode bits can still be denied by:

- a read-only mount,
- SELinux or AppArmor policy,
- container namespace mapping,
- network filesystem identity mapping,
- immutable flags,
- application sandboxing,
- or the application itself.

The correct response is to identify the denying layer, not to keep broadening Unix mode bits.

## 15. A systematic access diagnosis

Use a narrow sequence:

1. Reproduce the exact operation and record the diagnostic.
2. Identify the actual process user and groups.
3. Resolve the exact pathname.
4. Inspect every parent directory and the final object.
5. Inspect ACLs or security labels when indicated.
6. Check mount and namespace context.
7. State the minimum operation required: read, write, search, execute, create, remove, or rename.
8. Change the narrowest policy layer that should authorize it.
9. Retest as the real requesting identity.

This turns permission repair into causal debugging.

## 16. Common misconceptions

### “`chmod 777` proves whether permissions are the problem”

It changes exposure broadly and may not affect ACLs, mounts, labels, identity mapping, or application policy.

### “The file's write bit controls deletion”

Removal changes the containing directory entry and depends largely on directory permissions and special rules.

### “`sudo` applies to the entire line”

The current shell may perform expansions, pipelines, and redirections outside the elevated process.

### “`umask 022` subtracts 22 from every mode”

The mask clears requested permission bits; applications choose the original requested mode.

### “Group membership changes instantly everywhere”

Existing processes retain their credential state until an appropriate new session or process is created.

## 17. Platform comparison

| Concern | Linux | macOS | Windows |
| --- | --- | --- | --- |
| Basic Unix modes | supported | supported | not the primary native ACL model |
| Extended ACL tools | POSIX ACL tools commonly available | macOS ACL syntax and tools differ | Windows security descriptors and ACLs |
| Privilege boundary | root/capabilities and `sudo` policy | root and `sudo` policy | access tokens and UAC elevation |
| Additional controls | SELinux/AppArmor, namespaces, mounts | sandboxing, flags, system protections | integrity levels, Defender controls, sharing rules |

Git records the executable distinction for regular files. Inspect filesystem policy with native tools, such as [PowerShell Get-Acl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl) for Windows security descriptors.

## Core Computer Science Concept

Permission checking is **authorization over a request context**:

```text
subject + operation + object + policy + environment → allow or deny
```

Least privilege means granting the minimum subject only the operations it needs over the narrowest objects and duration.

## Engineering Connections

- Containers map host and container identities through namespace boundaries.
- CI runners need workspace permissions without permanent administrator authority.
- Cloud IAM generalizes subject, action, resource, and policy evaluation.
- Deployment services use dedicated identities to constrain blast radius.
- Shared repositories need collaboration policy separate from source-control history.

## From the Field

A build executed once with `sudo` creates root-owned outputs in a developer workspace. Later ordinary builds fail and the team responds by running every build with `sudo`.

The initial elevation changed ownership and created a self-reinforcing authority problem. Repair ownership on the exact generated boundary and run the build under the intended identity.

## Engineering Review

### What problem does this solve?

It explains how to diagnose and make routine Unix access decisions without indiscriminately broadening authority.

### Why was it designed this way?

Owner, group, and other modes provide compact discretionary policy, while directories control namespace traversal and mutation.

### When should I use it?

Use it when sharing files, running tools under service identities, preparing executables, or diagnosing access failures.

### When should I avoid it?

Avoid basic mode changes when the actual policy belongs to ACLs, containers, mounts, mandatory controls, or application-level authorization.

### How does this make me a better engineer?

It teaches operation-specific authorization, layered diagnosis, and least-privilege change design.

### How does this reduce waste?

Precise fixes prevent recurring elevation, broken ownership, overexposure, and repeated “permission denied” guesswork.

## Handbook Principle #20

> Diagnose the subject, operation, object, and every enclosing boundary before changing policy; grant only the authority the real workflow requires.

## Practical Observation

Use Bash as an ordinary user on a Linux or macOS filesystem that enforces Unix modes. The exercise creates and changes only its own temporary files. Predict whether each access will need read permission on the directory, search permission on it, or both.

<!-- bash-exercise: unix-directory-permissions -->

```bash
(
  set -eu
  umask 077
  practice=$(mktemp -d)
  printf 'practice=%s\n' "$practice"
  cd -- "$practice"

  mkdir private
  printf '%s\n' 'draft' > private/report.txt
  ls -ld -- private private/report.txt

  chmod u-x private
  entries=$(command ls -1 -- private)
  test "$entries" = report.txt
  printf '%s\n' "$entries"
  if cat -- private/report.txt >/dev/null 2>&1; then
    printf '%s\n' 'unexpected read without directory search permission' >&2
    exit 1
  fi

  chmod u+x,u-r private
  test "$(cat -- private/report.txt)" = draft
  if command ls -1 -- private >/dev/null 2>&1; then
    printf '%s\n' 'unexpected listing without directory read permission' >&2
    exit 1
  fi
  cat -- private/report.txt

  chmod u+r private
  rm -- private/report.txt
  rmdir -- private
  cd ..
  rmdir -- "$practice"
)
```

With ordinary mode bits, the listing shows a `700` directory and a `600` file. After search permission is removed, `ls -1` can still list `report.txt`, but opening that name fails. Restoring search permission lets you read the known file even after directory read permission is removed. If either result differs, check the effective identity, ACLs, and filesystem behavior before drawing a conclusion from the mode alone.

### Practice: inspect a read-only mode change on a disposable file

A portable script calls `chmod` and sees a mode change in the result. Find out which state it changed on the local platform. This Python 3.11+ fixture creates and restores a temporary file.

```python
import os
import stat
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    sample = Path(directory) / "fixture.txt"
    sample.write_text("example", encoding="utf-8")
    os.chmod(sample, 0o644)

    def observe():
        properties = sample.stat()
        write_bit = bool(properties.st_mode & stat.S_IWUSR)
        if os.name == "nt":
            readonly = bool(properties.st_file_attributes & stat.FILE_ATTRIBUTE_READONLY)
            return write_bit, readonly
        return write_bit,

    starting = observe()
    try:
        os.chmod(sample, 0o444)
        read_only = observe()
        assert read_only[0] is False
        if os.name == "nt":
            assert starting == (True, False) and read_only == (False, True)
    finally:
        os.chmod(sample, 0o644)

    restored = observe()
    assert restored == starting
    print("before", starting, "read-only", read_only, "restored", restored)
```

The Windows tuple records the write bit reported by Python and the native read-only attribute. The POSIX tuple records the observed owner-write bit only. Verify effective access with the owning identity and the actual permissions mechanism when reviewing a shared file. Python documents which `chmod` changes are supported by [its Windows implementation](https://docs.python.org/3.14/library/os.html#os.chmod).

## References

- [POSIX chmod](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/chmod.html)
- [POSIX umask](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/umask.html)
- [POSIX unlink](https://pubs.opengroup.org/onlinepubs/9799919799/functions/unlink.html)
- [Linux path resolution](https://man7.org/linux/man-pages/man7/path_resolution.7.html)
- [Linux umask](https://man7.org/linux/man-pages/man2/umask.2.html)
- [Linux ACLs](https://man7.org/linux/man-pages/man5/acl.5.html)
- [PowerShell Get-Acl](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-acl)

## Looking Ahead

Permissions determine whether software installation is authorized. Chapter 21 adds the trust, dependency, version, and lifecycle questions needed before bringing new code into an environment.
