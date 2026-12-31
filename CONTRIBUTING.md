# Contributing

Use Blood 0.0.29 on macOS arm64. Work on a branch from `origin/main` and run the checks from the repository root. Commit your changes before checking the branch range: comparing `main` with itself checks nothing.

```sh
blood pkg fetch
blood check --frozen
blood pkg lock
blood lint
BLOOD_NO_VERDICT_CACHE=1 blood test . --dev --guard
BLOOD_NO_VERDICT_CACHE=1 blood test . --release --guard
git diff --exit-code HEAD -- package.lock
git diff --check
git diff --cached --check
git diff --check origin/main...HEAD
python3 -B scripts/check-readme.py --local
```

Keep the committed `package.lock` empty of dependencies. Run `blood pkg lock` to regenerate it and review the diff. CI checks whitespace across the full change. Both test builds use `--guard`: Blood 0.0.29 allows allocator slack in `Bytes.cap()` on unguarded builds, while the guarded suite checks that capture releases its larger scratch allocation.

The README checker uses the committed example in a separate project. After pushing, run `python3 -B scripts/check-readme.py --public` from a clean checkout of the candidate to verify the exact commit over HTTPS with a fresh cache. This does not verify a release.

Use synthetic commands to test process behavior. Keep permission decisions and presentation out of the library. In the PR, report skipped or refused tests and any changes to the public API or grants.
