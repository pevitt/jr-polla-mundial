# Post-Implementation Verification

After finishing any implementation (new feature, bug fix, refactor), always perform these checks before declaring the work done:

1. **Run the linters** — black, isort, and flake8 on the modified files. The pre-commit hook runs these automatically on `git commit`, but run them manually first to catch issues early:
   ```bash
   black apps/<app>/
   isort apps/<app>/
   flake8 apps/<app>/
   ```
   Fix any issues before proceeding.

2. **Run the relevant tests** — at minimum the tests for the affected app:
   ```bash
   pytest apps/<app>/tests/ -v
   ```
   If the change touches shared utilities (`utils/`), run the full test suite:
   ```bash
   pytest
   ```

3. **Verify layer boundaries** — ensure no violations were introduced (see layered-architecture rule):
   - Views only call services, never selectors or ORM directly
   - Services only call selectors, never ORM directly
   - Selectors extend BaseSelector and are the only place with ORM queries

4. **Check for unused imports** — remove any imports no longer needed after the change.

Do NOT tell the user the implementation is complete until all checks pass.
