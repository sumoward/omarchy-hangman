## What this changes

<!-- One or two sentences. Link any related issue: Closes #123 -->

## Checklist

- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] `python3 -m omarchy_hangman --selftest` prints `selftest: PASS`
- [ ] Demo still runs: `python3 -m omarchy_hangman --demo --seed 10 --category animals --difficulty easy`
- [ ] New/changed behaviour has tests
- [ ] Words (if any) are kid-safe, A–Z only, each with a hint, no duplicates
- [ ] No new dependencies; still offline and plain-text (see ACCESSIBILITY.md)
- [ ] `CHANGELOG.md` updated under "Unreleased" if user-visible
