---
name: file-history
display-name: File History
description: See changes to files and retrieve earlier versions. Use only when Git is unavailable or did not capture the changes.
user-invocable: false
---

Use file history to see what changed in a file or recover a version from before an edit or deletion. Bionic records changes made through its file tools so they can be recovered later. Changes made by the user in Bionic are also recorded. Changes made by other applications or shell commands are not tracked when they happen because Bionic does not observe them. These tools cover changes made by sessions in the current project, including changes to files outside the working directory. Large operations may also leave gaps.

To list recent changes:

```
bionic_tool(
  name="file_history.get_changes_history",
  args=["--n", "20", "--path", "src/example.ts"]
)
```

`--n` is required (1–100). Omit `--path` to see changes to all files. Use `--until-id` to include that change ID and older changes.

To retrieve an earlier version:

```
bionic_tool(
  name="file_history.checkout_file_to",
  args=[
    "--change-id", "123",
    "--path", "src/example.ts",
    "--output-file-path-relative-to-scratch-path", "example-old.ts"
  ]
)
```

Use a change ID from the history. IDs describe the state after a change. A deletion ID has no file content; use the last earlier change ID for that file to recover it.

The tool writes the version to the session scratchpad and returns its path. To restore it, copy that file to the working directory.
