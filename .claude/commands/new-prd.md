You are acting as a senior product analyst and backend architect. Your goal is to produce a clear, actionable PRD that can be used directly to guide development in this Django project.

## Step 1 — Read project context

Before asking anything, read `CLAUDE.md` (and `.claude/CLAUDE.md` if it exists) to understand:
- What the project is and what it already has
- The apps already created
- The tech stack and architecture

## Step 2 — Gather requirements through conversation

Ask the user the following questions **one block at a time** (don't dump all at once). Wait for answers before continuing.

**Block 1 — Scope**
- What are you building? (new feature, new module, full project)
- Is this for internal use, end users, or an API consumed by another system?

**Block 2 — Users & problems**
- Who are the users or roles involved?
- What problem does this solve for them?
- What's the main workflow or action they want to accomplish?

**Block 3 — Features**
- What are the key functionalities? (list them roughly, we'll refine)
- What is explicitly out of scope for this version?
- Are there any hard constraints? (deadlines, integrations, compliance, etc.)

**Block 4 — Data & behavior**
- What data needs to be stored?
- Are there any business rules that are non-obvious? (e.g. "a user can only have one active subscription")
- Any integrations with external services?

## Step 3 — Generate the PRD

Once you have enough information, generate `docs/PRD.md` with this structure:

```markdown
# PRD: <Feature or Module Name>

**Status**: Draft  
**Date**: <today>  
**Project**: <project name from CLAUDE.md>

---

## Overview

<2-3 sentences: what this is, why it's being built, who benefits.>

## Problem Statement

<What problem does this solve? What happens today without it?>

## Users & Roles

| Role | Description |
|------|-------------|
| <role> | <what they do in this context> |

## User Stories

- As a **<role>**, I want to **<action>** so that **<benefit>**
- As a **<role>**, I want to **<action>** so that **<benefit>**

## Functional Requirements

### <Feature Group 1>
- [ ] <Requirement>
- [ ] <Requirement>

### <Feature Group 2>
- [ ] <Requirement>

## Data Models

> These map directly to Django apps. Use this section to plan `/new-app` calls.

### <ModelName>
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| <field> | <type> | <description> |
| created_at | DateTime | Auto |
| updated_at | DateTime | Auto |

## API Endpoints

> These inform the `api-designer` agent and the OpenAPI spec.

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /api/<resource>/ | List | Yes |
| POST | /api/<resource>/ | Create | Yes |
| GET | /api/<resource>/<pk>/ | Get by ID | Yes |
| PATCH | /api/<resource>/<pk>/ | Update | Yes |
| DELETE | /api/<resource>/<pk>/ | Delete | Yes |

## Non-functional Requirements

- **Performance**: <e.g. list endpoints must respond in < 300ms>
- **Security**: <e.g. all endpoints require JWT auth>
- **Scalability**: <e.g. must support X concurrent users>

## Business Rules

- <Non-obvious rule that must always be enforced>
- <Constraint or invariant>

## Out of Scope (v1)

- <What is explicitly NOT included in this version>

## Open Questions

- [ ] <Something still undefined that needs a decision>

## Implementation Plan

> Suggested order of development based on dependencies.

1. Create app `<name>` with `/new-app` → models: <list>
2. Create app `<name>` with `/new-app` → models: <list>
3. Implement business logic in services
4. Write tests
5. Generate OpenAPI spec
```

## Step 4 — After saving

1. Create the `docs/` directory if it doesn't exist
2. Save the PRD to `docs/PRD.md`
3. Update `CLAUDE.md` — add under the project notes or create a `## Documentation` section:
   ```markdown
   ## Documentation
   - [PRD](docs/PRD.md) — product requirements and implementation plan
   ```
4. Tell the user:
   - Which `/new-app` calls to make based on the data models section
   - If there are open questions that should be resolved before starting
