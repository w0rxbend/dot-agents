# Do Not Put Source Files in the Root Project (`no_source_in_root`)

**Rule:** Keep only shared settings/conventions in the root project; place source code in subprojects.

**Fix (structural — plan & move incrementally):** Create a subproject (e.g. `core/`), move `src/` into it with its own build script and language plugin, add `include("core")` to settings, and keep the build green.
