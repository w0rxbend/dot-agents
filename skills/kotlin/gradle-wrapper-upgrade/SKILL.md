---
name: gradle-wrapper-upgrade
description: "Upgrade or update an existing Gradle wrapper (`gradlew`, `distributionUrl`, `gradle-wrapper.properties`, Gradle 7.0–9.x), or explain how. Act on imperative requests ('upgrade/bump the wrapper'); answer with copy-pasteable commands on 'how' questions. Not for adding a wrapper where none exists."
license: Apache-2.0
metadata:
  author: gradle
  version: "1.1.0"
---

# Gradle Wrapper Upgrade

## Modes

Decide first:
- **Act** ("upgrade/bump the wrapper to 8.14.4"): execute Steps 1–6, verify, report.
- **Answer** ("how do I upgrade?", or ambiguous): give copy-pasteable commands + the run-twice rule, then stop — do not run them. Omit Step 3's snapshot, Step 5's `diff`/delete, and the `cd "<build-root>" &&` prefix.

Always use the `:wrapper` task; never hand-edit `gradle-wrapper.properties`, `gradlew`, `gradlew.bat`, or `gradle-wrapper.jar` (generated files get overwritten). **Scope:** existing wrappers only (creating one needs a system `gradle :wrapper`).

Open `references/snapshot.md` (Step 3) and `references/rollback.md` (Step 6) **only** when their step instructs you to.

## Step 1 — Orient

Find the build root containing `gradle/wrapper/gradle-wrapper.properties` (next to `gradlew`). Read `distributionUrl` for **current version** (e.g. `gradle-8.14-bin.zip` → `8.14`) and **distribution type** (`-bin` or `-all`).

Note the absolute path (`pwd`) as `"<build-root>"` for all commands (repos may contain multiple builds).

**Act mode requires a POSIX shell** (macOS, Linux, WSL, Git Bash). In native Windows `cmd`/PowerShell, do not upgrade or translate to `Copy-Item`/`Remove-Item` — switch to Answer mode and state that WSL or Git Bash is required. (Manual Windows users swap `./gradlew` for `gradlew.bat` in cmd or `.\gradlew` in PowerShell.)

## Step 2 — Pin version and SHA-256

Use the user's version, or resolve latest to a concrete release:

```sh
curl -fsSL https://services.gradle.org/versions/current   # → version + checksumUrl
```

**Target == current → still run all steps** (repairs bot/hand-edit half-done upgrades). Resolve before pinning (no checksum for `--gradle-version=latest`).

Fetch `<distributionUrl>.sha256` and **verify it is a 64-char hex string** before passing it to Gradle:

```sh
SHA=$(curl -fsSL https://services.gradle.org/distributions/gradle-9.0.0-bin.zip.sha256)
printf '%s\n' "$SHA" | grep -Eq '^[0-9a-fA-F]{64}$'   # must exit 0
```

- `.sha256`, **not `.sha256sum`** (404s on all releases). `-fsSL` follows the `301` redirect to `downloads.gradle.org` and fails on HTTP 4xx/5xx; the 64-hex check rejects HTML/empty bodies. Genuine 404 → use `checksumUrl` above or `https://gradle.org/release-checksums/` (never guess URLs).
- **Match exact zip type** (`-bin` vs `-all`, not the wrapper JAR); mismatch fails with `Verification of Gradle distribution failed!`.
- Once `distributionSha256Sum` is set, changing `--gradle-version` requires passing the new sum (same version preserves it).

## Step 3 — Baseline canary and snapshot

```sh
cd "<build-root>" && ./gradlew --console=plain tasks
```

- Use `tasks`, **not `build`**: configures all plugins/tasks without compiling or hitting flaky tests/repos.
- If `org.gradle.configuration-on-demand=true`, use `tasks --all` instead. **Use the identical canary command in Steps 3, 5, and 6.**
- **Red canary → stop; do not upgrade** (`:wrapper` will fail configuration too). Report what broke.
- **Green canary → read `references/snapshot.md`** and snapshot the wrapper outside the build (every upgrade, git or not).

## Step 4 — Run `:wrapper` twice

```sh
cd "<build-root>" && ./gradlew --console=plain :wrapper --gradle-version=8.14.4 --gradle-distribution-sha256-sum=<sha256>
cd "<build-root>" && ./gradlew --console=plain :wrapper --gradle-version=8.14.4 --gradle-distribution-sha256-sum=<sha256>
```

Leading `:` targets the root task. Both runs are mandatory.
- **Preserve distribution type:** if Step 1 had `-all.zip`, add `--distribution-type=all` to **both** runs (default is `bin`).
- **Trust exit codes; never grep `BUILD SUCCESSFUL`.** Nonzero on either run → Step 6 (do not retry).
- **Allow ≥10 min timeout** (or background + wait): Run 2 downloads 100 MB+; silence is normal. Aborting leaves a half-done upgrade with no error to quote.

## Step 5 — Verify and re-run canary

Use literal quoted paths (**never `$SNAP`**):

```sh
diff -q "<snapshot>/gradle/wrapper/gradle-wrapper.properties" "<build-root>/gradle/wrapper/gradle-wrapper.properties"
```

- Expect `differ`. Silent is valid **only** when target == current; otherwise `:wrapper` ran in another dir — stop, report where it ran, and **do not roll back**. `No such file` means a wrong path.
- Confirm target version with `cd "<build-root>" && ./gradlew --version`. (Scripts/jar only change when templates change; both runs exiting 0 proves they are current.)
- Re-run the **exact Step 3 canary**:
  - **Nonzero → Step 6.**
  - **Zero → delete snapshot by file name then `rmdir` (never `rm -rf`; if `rmdir` refuses non-empty, stop & tell user) and report:**

```sh
rm -f "<snapshot>/gradlew" "<snapshot>/gradlew.bat" "<snapshot>/gradle/wrapper/gradle-wrapper.properties" "<snapshot>/gradle/wrapper/gradle-wrapper.jar" \
  && rmdir "<snapshot>/gradle/wrapper" "<snapshot>/gradle" "<snapshot>"
```

## Step 6 — Roll back blocked upgrades

Triggered if: (1) `:wrapper` failed, (2) `:wrapper` succeeded but Step 5 canary failed (file checks pass on a broken build), or (3) Run 2 was interrupted mid-download.

**Read and follow `references/rollback.md` now.** Never retry or edit build scripts to force it through.

## Why run twice

`:wrapper` writes all four files from the **currently running** Gradle's templates. Run 1 (old Gradle) updates `gradle-wrapper.properties` and writes scripts/jar from *old* templates; Run 2 downloads the new Gradle and rewrites them from *new* templates. Skipping Run 2 — or bots like Dependabot editing `distributionUrl` directly — leaves persistent warnings or odd `gradlew` diffs.

## Version formats

`--gradle-version` accepts `latest`, `release-candidate`, `release-nightly`, `nightly`, `release-milestone`, and bare `9`/`9.1` on Gradle 9+, but prefer a concrete version to pin a checksum. Gradle 9.0+ requires full `X.Y.Z` in `gradle-wrapper.properties`. Check options via `./gradlew help --task=:wrapper`.

## Out of scope

**Never edit build scripts** to force or repair an upgrade. Boundary is the **build phase**:
- **Configuration failure** (`:wrapper` or canary fails) → blocked → roll back (Step 6).
- **Execution failure** (configures cleanly, then compile/test fails) → upgrade landed; keep the new wrapper and report the failure. (`tasks` passing does not promise compilation.)

Canonical: https://docs.gradle.org/current/userguide/gradle_wrapper.html
