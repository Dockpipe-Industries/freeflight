# Promotion policy and CI change scope

GitHub CI always runs the promotion policy and keeps CodeQL independent.
Pull requests with an identical verified merge tree can reuse a recent full
qualification. For `staging` and `master`, CI follows prior promotion parents
to an exact-tree `dev` push. Pull requests into `dev` and `js/dev` can also
reuse qualification when only existing CodeQL action pins change. CI records
the comparison and successful push run in the job summary.

Missing or stale evidence or changed staging and master trees run the full
matrix. Pushes, manual runs and reusable runs retain all checks and applicable
release artifacts.

Direct PR runs load the scope policy from the exact event base commit.
Changes to the CI entry point use full qualification. The required workflow
definitions themselves are governed by the repository's merge protections.

GitHub checks the caller before scheduling the optional scope job. Promotion
policy runs independently. If scope lookup fails or times out, CI runs full
qualification as long as promotion policy passed.

Run the policy and change scope tests with `dockpipe --workflow development.test`.
