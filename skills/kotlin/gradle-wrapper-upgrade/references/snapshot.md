# Snapshotting the Wrapper

Run at Step 3 on every upgrade (git or not — git ignores untracked/ignored `gradle-wrapper.jar` and `git checkout` clobbers uncommitted edits).

Substitute literal absolute `"<build-root>"` and `"<snapshot>"`, keeping double quotes.

## Take the snapshot

```sh
cd "<build-root>" && d=${TMPDIR:-/tmp} && SNAP=$(mktemp -d "${d%/}/gradle-wrapper-snapshot.XXXXXX") \
  && echo "snapshot: $SNAP" && echo "build root: $(pwd)" && mkdir -p "$SNAP/gradle/wrapper" \
  && cp -p gradle/wrapper/gradle-wrapper.properties "$SNAP/gradle/wrapper/gradle-wrapper.properties" \
  && ok=1 && for f in gradlew gradlew.bat gradle/wrapper/gradle-wrapper.jar; do
       if [ -e "$f" ]; then cp -p "$f" "$SNAP/$f" || ok=0; else echo "missing: $f"; fi
     done && [ "$ok" = 1 ] && find "$SNAP" -type f
```

- `gradle-wrapper.properties` copies unconditionally; the other three copy if present or print `missing: <file>`.
- Copy each file to its matching relative path — **never** multi-source `cp` (flattens nested files into root).
- **Never suppress stderr** (`2>/dev/null`, `|| true`).
- **Verify shape:** `find` must list every non-missing file at its relative path under `<snapshot>` (`gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.properties`, `gradle/wrapper/gradle-wrapper.jar`) and nothing else.
- **Nonzero exit or wrong shape → clean up (never `rm -rf`; if `rmdir` refuses non-empty, leave it and tell user) and stop** (never upgrade without a snapshot):

```sh
rm -f "<snapshot>/gradlew" "<snapshot>/gradlew.bat" "<snapshot>/gradle/wrapper/gradle-wrapper.properties" "<snapshot>/gradle/wrapper/gradle-wrapper.jar" \
  && rmdir "<snapshot>/gradle/wrapper" "<snapshot>/gradle" "<snapshot>"
```

## Invariants

- **Message user before continuing:** report build root, snapshot path, and every `missing:` line.
- **Never reuse `$SNAP` across commands:** shell vars don't persist; empty `$SNAP` turns restore paths into `/`. Always use literal paths; if lost, stop and tell the user (never search, guess, or rebuild).
- **Track `missing:`:** `:wrapper` creates absent files that rollback must delete.
- **All four files:** Runs 1 and 2 rewrite scripts/jar from different templates; reverting only properties leaves mixed versions.
- **Outside the build:** `$TMPDIR` or `/tmp` only — never `.bak` inside the workspace.
