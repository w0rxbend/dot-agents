# Do not Run `./gradlew` on Untrusted Projects (`run_gradle_on_external_projects`)

**Rule:** `./gradlew` runs arbitrary build code; inspect unfamiliar projects before executing or opening in an IDE.

**Fix:** Report suspicious constructs and what they do; never remove them silently.
