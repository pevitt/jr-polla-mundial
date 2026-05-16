# Commit Workflow

Before creating a git commit, always follow these steps in order:

1. **Stage the modified files** with `git add <specific files>`. Never use `git add .` — it can accidentally include `.env` files or unintended changes.

2. **Verify linting manually** before committing (the pre-commit hook will also run these automatically, but catching issues early avoids the hook blocking the commit):
   ```bash
   black --check <files>
   isort --check-only <files>
   flake8 <files>
   ```
   If any fail, fix the issues and re-stage.

3. **Run the relevant tests** to confirm nothing is broken:
   ```bash
   pytest apps/<app>/tests/ -v
   ```

4. **Create the commit** using conventional commit format:
   - `feat:` — new feature
   - `fix:` — bug fix
   - `refactor:` — code restructure without behavior change
   - `test:` — adding or updating tests
   - `chore:` — tooling, config, dependencies
   - `docs:` — documentation only

   The pre-commit hook will automatically run black, isort, and flake8 on staged Python files, auto-format them if needed, and block the commit if flake8 errors remain.

Never commit with `--no-verify`. If the pre-commit hook fails, fix the underlying issue.
