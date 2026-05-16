---
name: change-impact
description: Analyzes the impact of code changes across the layered architecture (models, selectors, services, views, serializers, urls, tests). Generates a markdown report in docs/change_impact/. Use when modifying a model, selector, service, or any shared utility to understand the full blast radius before implementing dependent changes. Trigger when the user says "analyze the impact of", "what breaks if I change", "blast radius", or similar.
version: 1.0.0
---

# Change Impact Analysis

Analyze the impact of code changes across all layers of the layered architecture and generate a detailed report. Read-only — no code modifications, only the report.

## Trigger

Invoke when:
- A model field, class, or method is being changed or removed
- A selector method signature is changing
- A service method is being refactored or removed
- A shared utility in `utils/` is being modified
- The user wants to understand the blast radius before making a change

Examples:
- `/change-impact`
- `/change-impact added a new field to the Order model`
- `/change-impact removing get_active from OrderSelector`

## Input

1. **Git diff** (automatic): detect changed files via `git diff HEAD --name-only` and `git diff HEAD`
2. **User description** (optional): additional context passed as argument after `/change-impact`

If no diff is detected AND no description is provided, ask the user what change to analyze.

## Workflow

### Step 1: Gather changes

1. Run `git diff HEAD --name-only` to list modified files.
2. Run `git diff HEAD` to get the full diff.
3. If the diff is empty, use only the user description to determine what to analyze.

### Step 2: Identify changed components

Parse the diff to extract:
- **Changed models**: class names, field names, Meta changes
- **Changed selectors**: method names, return types, filter parameters
- **Changed services**: method names, logic changes, exception changes
- **Changed utils**: base class changes, exception changes, error codes

Build a list of **search terms**: class names, method names, field names that changed.

### Step 3: Trace dependencies across layers

For each search term, search in this order:

1. **Models** (`apps/*/models.py`) — other models with FK/M2M to the changed model
2. **Selectors** (`apps/*/selectors.py`) — selectors that query the changed model or call changed methods
3. **Services** (`apps/*/services.py`) — services that call changed selectors or depend on changed logic
4. **Serializers** (`apps/*/serializers.py`) — serializers that reference changed model fields
5. **Views** (`apps/*/views.py` or `apps/*/views/`) — views that call changed services or use changed serializers
6. **URLs** (`apps/*/urls.py`) — affected URL patterns
7. **Tests** (`apps/*/tests/`) — tests that cover the changed components
8. **Utils** (`utils/`) — base classes or utilities affected

For each match:
- Read the file to identify the specific function/class and line number
- Determine the impact: does it need updating, or is it just a reference?
- Assign risk: **high** (will break), **medium** (may need adjustment), **low** (cosmetic or test-only)

Skip files that are part of the original diff — those are the source, not the impact.

### Step 4: Generate recommendations

For each impacted file:
1. Identify the specific functions/methods affected (with line numbers)
2. Explain WHY it is affected
3. Write a concrete recommendation of what to adjust
4. Assign priority: high / medium / low

### Step 5: Write the report

1. Create `docs/change_impact/` if it does not exist.
2. Generate filename: `YYYY-MM-DD_<description-slug>.md`
3. Write the report with this structure:

```markdown
# Change Impact: <description>

**Date**: YYYY-MM-DD
**Branch**: <current branch>
**Changed files**: <list>

## Summary

<2-3 sentences describing the change and its overall impact.>

## Impact by Layer

### Models
| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|

### Selectors
| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|

### Services
| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|

### Serializers
| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|

### Views
| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|

### Tests
| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|

## Action Plan

Ordered by priority:

1. [ ] **HIGH** — <file>: <what to do>
2. [ ] **MEDIUM** — <file>: <what to do>
3. [ ] **LOW** — <file>: <what to do>
```

4. Announce the report path to the user.

## Rules

- **No code modifications.** Only generate the report file.
- **Be specific.** Always include function names and line numbers, not just file paths.
- **Be thorough.** Check ALL apps, not just the one where the change was made.
- If a report with the same name exists, overwrite it.
