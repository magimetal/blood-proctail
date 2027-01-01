# Contributing

Use Blood 0.0.30 on macOS arm64. After upgrading, run `blood load .` once from the repository root to rebuild your local store. Work on a branch from `origin/main` and run the checks from the repository root. Commit your changes before checking the branch range: comparing `main` with itself checks nothing.

On macOS arm64, use Apple Clang 17+ or upstream Clang 18+. On Linux arm64, use Clang 18+ and set `BLOOD_CC` if it is not the default compiler. On Debian 12 arm64, use `clang-19` and `lld-19`. Targets other than non-Windows arm64 retain the Clang 16+ floor.

```sh
blood pkg fetch
blood check --frozen
blood pkg lock
blood lint
blood test .
BLOOD_NO_VERDICT_CACHE=1 blood test . --dev --guard
BLOOD_NO_VERDICT_CACHE=1 blood test . --release --guard
git diff --exit-code HEAD -- package.lock
git diff --check
git diff --cached --check
git diff --check origin/main...HEAD
python3 -B scripts/test-check-readme.py
python3 -B scripts/check-readme.py --local
```

Keep the committed `package.lock` empty of dependencies. Run `blood pkg lock` to regenerate it and review the diff. CI checks whitespace across the full change. Run plain dev and both guarded suites. The tests compare tail capacity with a fresh allocation of the same length. This checks exact capacity in guarded runs and accounts for allocator rounding in plain runs. All runs require zero capacity when no bytes were read.

The README checker uses the committed example in a separate project. After pushing, run `python3 -B scripts/check-readme.py --public` from a clean checkout of the candidate to verify the exact commit over HTTPS with a fresh cache. This does not verify a release.

Use synthetic commands to test process behavior. Keep permission decisions and presentation out of the library. In the PR, report skipped or refused tests and any changes to the public API or grants.
