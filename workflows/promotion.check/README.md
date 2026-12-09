# Promotion policy and CI change scope

GitHub CI runs the promotion policy and keeps CodeQL independent. After
promotion policy passes, CI runs static bootstrap, native qualification and
site jobs. The scope report runs independently and is advisory.

The report looks for recent full qualification when a pull request has an
identical verified merge tree. For `staging` and `master`, the report follows
prior promotion parents to an exact-tree `dev` push. For `dev` and `js/dev`,
it also checks prior qualification when only existing CodeQL action pins
change. It records the comparison and successful push run in the job summary.

Direct PR runs load the reporting policy from the exact event base commit.
Changes to the CI entry point suppress the comparison. Pushes, manual runs
and reusable runs retain all checks and applicable release artifacts.

Run the policy and change scope tests with `dockpipe --workflow development.test`.
