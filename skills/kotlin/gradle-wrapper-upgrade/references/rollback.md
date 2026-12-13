# Rolling Back a Blocked Upgrade

Entered from Step 6 (`:wrapper` failed, canary failed, or Run 2 interrupted). Restore exact prior state and report — never retry or edit build scripts.

## 1. Restore from snapshot

Use literal quoted `"<build-root>"` and `"<snapshot>"` from Step 3 (**never `$SNAP`**). **Lost a path? Stop and tell the user** — never search, guess, or rebuild.

**Snapshot only:** never use `git checkout`, `git restore`, or `git stash` (misses ignored jars, discards uncommitted edits).

Check contents first (any of the 4 wrapper files absent here was `missing:`):

```sh
find "<snapshot>" -type f
```

Copy each present file back — **one absolute source to one absolute destination per line**, skipping `missing:` files (never multi-source `cp` or whole-dir copy):

```sh
cp -p "<snapshot>/gradle/wrapper/gradle-wrapper.properties" "<build-root>/gradle/wrapper/gradle-wrapper.properties"
cp -p "<snapshot>/gradle/wrapper/gradle-wrapper.jar" "<build-root>/gradle/wrapper/gradle-wrapper.jar"
cp -p "<snapshot>/gradlew" "<build-root>/gradlew"
cp -p "<snapshot>/gradlew.bat" "<build-root>/gradlew.bat"
```

Delete every `missing:` file from Step 3 (skip if none; `-f` handles early failures):

```sh
rm -f "<build-root>/<path from a missing: line>"
```

## 2. Verify restore and re-run canary

```sh
diff -q "<snapshot>/gradlew" "<build-root>/gradlew"
diff -q "<snapshot>/gradlew.bat" "<build-root>/gradlew.bat"
diff -q "<snapshot>/gradle/wrapper/gradle-wrapper.properties" "<build-root>/gradle/wrapper/gradle-wrapper.properties"
diff -q "<snapshot>/gradle/wrapper/gradle-wrapper.jar" "<build-root>/gradle/wrapper/gradle-wrapper.jar"
```

All present files must be silent (redo `cp` on any `differ`), `missing:` files gone, `distributionUrl` restored.

Re-run the **exact Step 3 canary** (`tasks` or `tasks --all`):
- **Diffs silent, canary still red → stop.** Keep snapshot; report green Step 3 vs red now + error + snapshot path. Skip §3 (no verdict/ladder); do not use git or edit the build.
- **Canary green → delete snapshot** by filename + `rmdir` (**never `rm -rf`**; if `rmdir` refuses non-empty, leave it and tell user), then write §3:

```sh
rm -f "<snapshot>/gradlew" "<snapshot>/gradlew.bat" "<snapshot>/gradle/wrapper/gradle-wrapper.properties" "<snapshot>/gradle/wrapper/gradle-wrapper.jar" \
  && rmdir "<snapshot>/gradle/wrapper" "<snapshot>/gradle" "<snapshot>"
```

## 3. Closing report — all 4 items in final message

Missing any item = failed report. **Never say/imply the upgrade succeeded** ("upgraded to 9.0.0", "regenerated wrapper"). **Re-read** `cd "<build-root>" && ./gradlew --version` and `distributionUrl` *after* restore; report current disk state, not cached earlier output.

1. **Verdict (first):** *"This build does not appear to be upgradeable to Gradle `<target>`."* + restored current version.
2. **Error:** quote the exact failing error.
3. **Next rung (single path; recommend only, never auto-apply):** name the next final release after current (e.g. `8.5` → `8.6`) and give one single-release-at-a-time path up to `<target>`, clearing deprecations with `./gradlew --warning-mode=all build` on each rung. Never give conflicting advice (do not also recommend jumping to latest `8.x`). If no smaller next release exists, state that explicitly.
4. **Links:** release notes `https://docs.gradle.org/<target>/release-notes.html`, plus the major upgrade guide for major jumps (e.g. `https://docs.gradle.org/current/userguide/upgrading_major_version_9.html`).

**Run 2 interrupted mid-download:** nothing was learned about compatibility. Adjust items 1–3: (1) *"The upgrade to Gradle `<target>` did not complete — run 2 was interrupted while downloading."* + current version; (2) note interruption; (3) retry the **same** `<target>` with ≥10 min timeout or background wait (no ladder). Keep item 4.

## Recovery ladder — one final release at a time

Recovery only (used after a jump fails). Resolve the next rung from the feed rather than guessing:

```sh
curl -fsSL https://services.gradle.org/versions/all   # newest first
```

- **Final releases only:** `snapshot`, `nightly`, and `broken` must be `false`, and `rcFor` and `milestoneFor` empty (never RCs, milestones, or nightlies).
- **Always one rung above current:** `8.5` → `8.6`; if `8.6` → `9.0.0` fails, next is `8.7` — never repeat a rung or make another oversized jump (`8.5` → `8.14`).
- **Clear deprecations every rung:** run `./gradlew --warning-mode=all build` at each step until reaching the original target.
