Create a pull request on GitHub for the current branch.

## Pre-flight checks

Before creating the PR, read and apply the rules defined in `~/.claude/rules/commit-workflow.md`. Verify the branch is in a clean, shippable state according to those rules. If anything fails, stop and report the issue to the user before proceeding.

## PR creation

1. Run `git status`, `git log --oneline main..HEAD`, and `git diff main...HEAD` to understand all changes
2. Identify the base branch (main or master)
3. Analyze the changes:
   - What features/fixes were implemented
   - What design patterns or SOLID principles were applied
   - What endpoints were added or changed
   - What tests were written
4. Generate PR content:
   - **Title**: under 70 chars, conventional commit style (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`)
   - **Body** in markdown:
     ```
     ## Summary
     - Bullet points of what changed and why

     ## Design decisions
     - Patterns applied and reasoning
     - SOLID principles enforced

     ## API changes
     - New or modified endpoints (if any)

     ## Testing
     - What was tested and how to verify locally
     ```
5. Push the current branch if not already pushed: `git push -u origin <branch>`
6. Create the PR: `gh pr create --title "..." --body "..."`
7. Return the PR URL

If `gh` is not authenticated, tell the user to run `gh auth login` first.
