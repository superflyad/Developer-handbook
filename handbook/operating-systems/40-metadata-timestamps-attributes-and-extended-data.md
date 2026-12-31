# Chapter 40: Metadata, Timestamps, Attributes, and Extended Data

Two files can contain identical visible bytes yet behave differently because their metadata differs. Ownership, access policy, timestamps, flags, link state, extended attributes, and alternate streams can affect execution, synchronization, backup, and security.

The central idea is:

> File content answers “what bytes?”; metadata answers “what object, governed and interpreted how?”

## 1. Inventory the full object state

Common metadata includes:

- object type, logical size, and allocated size;
- filesystem-local identity and hard-link count;
- owner, group, mode, and access-control information;
- modification, access, status-change, and sometimes birth or creation times;
- filesystem flags and platform attributes;
- extended attributes, alternate streams, and reparse data;
- labels or policy data used by security frameworks.

Not every filesystem represents every field. APIs may synthesize values, suppress expensive updates, round timestamps, or translate metadata across a network. Treat missing fields as unsupported or unobserved until proven otherwise.

## 2. File type is metadata

Regular files, directories, symbolic links, devices, sockets, and named pipes can all occupy pathname entries on Unix-like systems. Opening each with the same assumptions is unsafe. Windows similarly distinguishes directories, reparse points, devices, and other object behavior through APIs and attributes.

Inspect type before recursive automation. A directory-like entry may redirect into another volume or tree. A special file may represent a kernel or process interface rather than stored bytes. Tools that say “file” sometimes mean any filesystem object, while users often mean only a regular data file.

## 3. Timestamps describe events, not ground truth

On common Unix-like filesystems:

- **mtime** reflects content modification;
- **ctime** reflects inode-status change, not creation time;
- **atime** reflects access, subject to mount and update policy;
- **birth time** may exist but is not universally available.

Windows APIs commonly expose creation, last-access, and last-write times, with resolution and update behavior that vary by filesystem. On Windows, Python 3.12 and later expose creation time as `st_birthtime` where available and deprecate using `st_ctime` for that value. Network copies, archive extraction, synchronization software, and explicit timestamp-setting calls can preserve or rewrite values.

Do not use mtime alone as proof that content was authored at that time, or ctime as a creation date. Clock skew, delayed updates, timezone presentation, timestamp precision, and deliberate modification all limit forensic conclusions. Store application events in an auditable domain record when their time matters.

## 4. Attributes and flags modify behavior

Windows file attributes include concepts such as read-only, hidden, system, archive, compressed, encrypted, sparse, and reparse point. Their semantics depend on filesystem and API; the read-only attribute is not the same authorization mechanism as an NTFS DACL.

Linux filesystems may support flags such as immutable or append-only, and macOS exposes BSD flags in addition to other metadata. Changing restrictive flags can require elevated authority. A failed write may therefore be caused by policy beyond ordinary mode bits.

Observe first:

```bash
ls -ldO path       # macOS flags and basic listing
lsattr -- path     # Linux filesystem attributes, when supported
```

```powershell
Get-Item -LiteralPath path -Force | Select-Object FullName, Attributes, Length, CreationTimeUtc, LastWriteTimeUtc
```

These commands expose different layers and are not equivalent schemas.

## 5. Extended attributes carry namespaced data

Extended attributes associate named byte values with an object outside its primary data. Linux, macOS, and other Unix-like systems expose different namespaces and tools. They can hold security labels, provenance, quarantine information, application metadata, or user-defined values.

Read-only inspection examples are:

```bash
getfattr -d -- path     # Linux user.* attributes, when the attr tools are installed
xattr -l path           # macOS
```

On Linux, `getfattr -d` filters to the user namespace by default. Use `getfattr -n` with the exact attribute name when investigating another namespace and interpret permission errors separately from missing attributes. A copy tool may omit extended attributes unless configured to preserve them, and the destination filesystem may provide different namespaces. Identify an attribute's owner and purpose before changing it.

## 6. NTFS alternate data streams are additional content

NTFS can associate multiple named data streams with one file. The default unnamed stream is what ordinary tools usually show, while named streams can hold additional bytes. PowerShell can enumerate supported streams:

```powershell
Get-Item -LiteralPath path -Stream *
```

Copying to a filesystem without stream support can lose named streams. Archive and transfer tools vary. Stream presence is not inherently malicious. Windows uses related metadata mechanisms for legitimate features, but hidden or unexpected data belongs in the security model.

Extended attributes and alternate data streams are not identical implementations, even though both attach data beyond the primary visible content.

## 7. Preservation is a declared requirement

“Copy the file” can mean several things:

1. reproduce only primary bytes;
2. preserve names and directory structure;
3. preserve timestamps and ownership;
4. preserve ACLs, flags, links, extended data, and sparse layout;
5. reproduce an application-consistent point in time.

No generic copy command guarantees all five across every source and destination. Before migration or backup, define required metadata, confirm tool support, run a representative test, and verify the restored result, not merely the copy command's exit status.

Checksums of primary content do not validate ACLs, streams, or attributes. Conversely, metadata differences do not necessarily mean primary bytes changed. Select evidence for the property you need to prove.

## Common Misconceptions

- “ctime is creation time.” On Unix it conventionally means status-change time.
- “Read-only means access is denied.” A file attribute and an authorization decision are different mechanisms.
- “A matching checksum proves the files are equivalent.” It proves only the checked byte stream matches under that algorithm.
- “Copying a file preserves everything.” Preservation depends on source, destination, tool, options, and privileges.

## Core Computer Science Concept

Metadata is a **schema around data**. Compatibility requires more than transporting values; both ends must agree on field meaning, precision, ownership, and unsupported cases. Cross-filesystem copying is therefore a schema-translation problem, not only byte transfer.

## Engineering Connections

- Build tools use timestamps for incremental work and can fail under skew or coarse precision.
- Security labels and quarantine metadata can control whether downloaded code executes.
- Backup validation must include policy metadata required for a safe restore.
- Deployment tools should distinguish content identity from ownership and runtime access.

## From the Field

A migration verifies every file with a content checksum, then the application fails because executable bits, ACLs, and extended security labels were not preserved. The byte-transfer validation succeeded; the object-state migration did not. The corrected plan defines the required metadata contract and performs a restore rehearsal on the target filesystem.

## Engineering Review

### What problem does this solve?

It identifies the non-content state that controls how filesystem objects are interpreted, accessed, synchronized, and restored.

### Why was it designed this way?

Separating content from metadata allows the filesystem and operating system to manage identity, policy, lifecycle, and optimization independently.

### When should I use it?

Use this model for migrations, backups, build caching, permission diagnosis, file comparison, and security review.

### When should I avoid it?

Avoid inferring business events from timestamps alone or changing unfamiliar attributes merely to make an operation succeed.

### How does this make me a better engineer?

You can define what “same file” and “successful copy” mean for the system at hand.

### How does this reduce waste?

It catches incomplete migrations and false comparisons before they become recovery or production incidents.

## Handbook Principle #40

> Define and verify the metadata contract whenever file behavior matters beyond its visible bytes.

## Practical Observation

Run this in PowerShell on Windows with the temporary directory on NTFS. The exercise copies the primary bytes from one temporary file to another, then verifies the content and the streams independently.

```powershell
$source = New-TemporaryFile -ErrorAction Stop
try {
    $copy = New-TemporaryFile -ErrorAction Stop
    try {
        Set-Content -LiteralPath $source.FullName -Value 'Sample report' -ErrorAction Stop
        Set-Content -LiteralPath $source.FullName -Stream 'handbook-note' -Value 'Review me' -ErrorAction Stop
        [IO.File]::WriteAllBytes($copy.FullName, [IO.File]::ReadAllBytes($source.FullName))

        $sourceHash = (Get-FileHash -LiteralPath $source.FullName).Hash
        $copyHash = (Get-FileHash -LiteralPath $copy.FullName).Hash
        "Primary bytes match: $($sourceHash -eq $copyHash)"
        "Source streams: $((Get-Item -LiteralPath $source.FullName -Stream *).Stream -join ', ')"
        "Copy streams: $((Get-Item -LiteralPath $copy.FullName -Stream *).Stream -join ', ')"
    } finally {
        Remove-Item -LiteralPath $copy.FullName
    }
} finally {
    Remove-Item -LiteralPath $source.FullName
}
```

The hash comparison prints `True`. Both files have the default `:$DATA` stream, and only the source lists `handbook-note`. If a restore must preserve that stream, make its name and contents an explicit verification step. When evaluating a copy tool, repeat the stream inventory after using the tool and record the source and destination filesystem types.

## Looking Ahead

Metadata reports logical size and timestamps, but neither proves how much storage is allocated or when writes became durable. Chapter 41 examines space, caching, and persistence boundaries.

### Practice: verify contents after comparing timestamps and size

An incremental check treats matching file length and modification time as evidence that two artifacts are identical. Reproduce a case where those fields match and the bytes differ. Use Python 3.11+ in a temporary directory.

```python
import os
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    root = Path(directory)
    first, second = root / "first.txt", root / "second.txt"
    first.write_bytes(b"ready\n")
    second.write_bytes(b"stale\n")
    timestamp_ns = 1_700_000_000_000_000_000
    for path in (first, second):
        os.utime(path, ns=(timestamp_ns, timestamp_ns))

    left, right = first.stat(), second.stat()
    assert left.st_size == right.st_size
    assert left.st_mtime_ns == right.st_mtime_ns
    assert first.read_bytes() != second.read_bytes()
    print("equal size and modification timestamp, different bytes")
```

Timestamps can be set independently of file content. Filesystem and platform resolution also determine what timestamps can be represented and returned. Metadata is useful for deciding when to recheck an artifact. Compare its bytes or a trusted content digest when the result must identify the exact artifact. See [Python's timestamp API](https://docs.python.org/3.14/library/os.html#os.utime).

## References

- [Linux `inode(7)`](https://man7.org/linux/man-pages/man7/inode.7.html)
- [Linux `getfattr(1)`](https://man7.org/linux/man-pages/man1/getfattr.1.html)
- [Linux `xattr(7)`](https://man7.org/linux/man-pages/man7/xattr.7.html)
- [Microsoft: File Attribute Constants](https://learn.microsoft.com/en-us/windows/win32/fileio/file-attribute-constants)
- [Microsoft: File Times](https://learn.microsoft.com/en-us/windows/win32/sysinfo/file-times)
- [Microsoft: File Streams](https://learn.microsoft.com/en-us/windows/win32/fileio/file-streams)
- [Python: `os.stat_result` timestamps](https://docs.python.org/3/library/os.html#os.stat_result)
