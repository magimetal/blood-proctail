# Working on proctail

- This library owns process groups and bounded raw byte capture. Keep shell policy, approval, deadline selection and display in the caller.
- Use Blood 0.0.30 and follow [CONTRIBUTING.md](CONTRIBUTING.md). Preserve the public API, exact dropped-byte counts and cleanup on structured exits.
- The library and its tests use only the standard library and the `.Clock`, `.Process` and `.Scheduler` capabilities. Do not add dependencies, capabilities or FFI without review.
- Use synthetic children for process tests. Test app builds in a disposable checkout and report them separately from standalone checks. Package review does not publish a release or change the app's pin.
