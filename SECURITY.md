# Security

This library is experimental. Send reports for the current `main` branch, or include the older revision where you found the problem.

## Report a vulnerability

Use [GitHub's private vulnerability reporting form](https://github.com/magimetal/blood-proctail/security/advisories/new). If the form is not available, open an issue asking for a private contact. Do not include the vulnerability details in that issue.

Include the affected commit, Blood version, operating system and steps to reproduce the problem with synthetic data. Remove credentials and private content from logs.

## Known limits

- The library starts the program that the caller gives it, with the privileges of the caller. It is not a sandbox. Run trusted commands only.
- With `env = .None`, the child inherits the environment of the caller, including any secrets in it. Use `.Some([])` to clear it.
- Shell policy, approvals and display belong to the caller.
