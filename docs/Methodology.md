# Asana Simulation Documentation (Draft for Google Doc)

## Section A: Database Schema

This simulation uses a relational SQLite schema (see `schema.sql`) with the following key tables:

- `organizations` (org_id TEXT PK, name, domain, created_at)
- `teams` (team_id PK, org_id FK -> organizations)
- `users` (user_id PK, org_id FK -> organizations, full_name, email, title, hire_date, is_active, created_at)
- `team_memberships` (membership_id PK, team_id FK -> teams, user_id FK -> users, role, joined_at)
- `projects` (project_id PK, team_id FK -> teams, org_id FK, name, description, created_by, created_at, start/end, archived)
- `sections` (section_id PK, project_id FK -> projects, name, ord)
- `tasks` (task_id PK, project_id FK, section_id FK, parent_task_id FK -> tasks, org_id FK, name, description, assignee_id FK -> users, created_by, created_at, due_date, completed, completed_at, priority, effort)
- `comments` (comment_id PK, task_id FK -> tasks, user_id FK -> users, body, created_at)
- `custom_field_definitions` (custom_field_id PK, org_id FK, name, field_type, options, created_at)
- `custom_field_values` (value_id PK, custom_field_id FK -> defs, task_id FK -> tasks, value_text, value_number, value_bool)
- `tags` (tag_id PK, org_id FK, name, color)
- `task_tags` (task_tag_id PK, task_id FK, tag_id FK)

### Entity-Relationship Diagram

Include a diagram in the final Google Doc using dbdiagram.io or draw.io. The relationships are straightforward: users belong to organizations, teams belong to organizations, projects belong to teams, tasks belong to projects and may reference a parent task.

### Design Decisions

- Custom fields: modeled with two tables: `custom_field_definitions` (per-organization definitions) and `custom_field_values` (task-level values). This mirrors Asana where custom fields are defined at org/project level and applied to tasks. Options for enums are stored in a JSON/text `options` column.
- Task hierarchy: tasks and subtasks are represented in the single `tasks` table using `parent_task_id` referencing `tasks(task_id)`. This simplifies queries for full task trees and supports arbitrary nesting while keeping task attributes consistent.

## Section B: Seed Data Methodology

For each table, below is a column-level generation strategy. Many columns are generated synthetically with distributions grounded in observed team/product practices. We use `Faker` for names/emails and templates for task text. LLM-based enrichment is optional and disabled by default.

Table: `tasks`

| Column           |   Data Type | Source Strategy           | Methodology & Justification                                                                                                                                                                                                                |
| ---------------- | ----------: | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `task_id`        | TEXT (UUID) | Generated                 | `uuid4` to simulate Asana GIDs                                                                                                                                                                                                             |
| `project_id`     |   TEXT (FK) | Derived                   | Points to an existing project                                                                                                                                                                                                              |
| `section_id`     |   TEXT (FK) | Derived                   | Assigned from project sections (Backlog/To Do/In Progress/Done)                                                                                                                                                                            |
| `parent_task_id` |   TEXT (FK) | Generated/Derived         | Occasionally set to represent subtasks (approx 20-30% tasks have subtasks)                                                                                                                                                                 |
| `name`           |        TEXT | Templates + Heuristics    | Short actions: verbs (Fix/Implement/Design) + context. For engineering projects pattern: `[Action] [Component/Short description]`.                                                                                                         |
| `description`    |        TEXT | Template/LLM (optional)   | 20% empty, 50% short (1-3 sentences), 30% detailed including bullet points. Uses `Faker` paragraphs and simple bullet augmentation.                                                                                                        |
| `assignee_id`    |   TEXT (FK) | Heuristics                | 85% assigned, chosen among users in same workspace and usually within project team. 15% unassigned to reflect planning tasks.                                                                                                              |
| `created_at`     |   TIMESTAMP | Synthetic                 | Uniform over chosen date range with weekday bias (higher Mon-Wed). See temporal consistency below.                                                                                                                                         |
| `due_date`       |        DATE | Heuristics + Distribution | Distribution: ~25% within 1 week, ~40% within 1 month, ~20% 1-3 months, ~10% no due date, ~5% overdue. Weekends avoided ~85% of time. Sprints/clustering are simulated by aligning many engineering tasks to project-created `start_date`. |
| `completed`      |     BOOLEAN | Heuristics                | Completion rates vary by project type (sprint projects 70-85%, ongoing 40-50%). Our generator applies a global ~60% baseline with variability.                                                                                             |
| `completed_at`   |   TIMESTAMP | Derived                   | If completed, completed_at = created_at + log-normal-ish offset (1–14 days typical). Always after created_at and not in the future.                                                                                                        |

Other tables follow similar patterns (users from `Faker`, teams sized from industry distributions, projects per team sampled from 2–8 etc.).

### Scraped / Real-World Sources

- Company names: Y Combinator directory, public Crunchbase lists (for patterning). We do not store scraped proprietary data—these sources are used to derive naming patterns.
- User name distributions: US Census name data available via `Faker` and national name distributions.
- Project and task naming patterns: public GitHub issues, Asana community templates, and ProductHunt product descriptions were reviewed for common phrasings.
- Distribution research: sprint lengths, completion rates, and planning windows referenced from Asana reports (e.g., "Anatomy of Work"), Agile sprint literature, and engineering studies on cycle time.

### LLM Content Generation (Optional)

- Prompt templates are in `prompts/task_prompts.txt`.
- Usage: call OpenAI with temperature ~0.7, provide 3 few-shot examples, and ask for 1–3 variants per prompt to ensure variety.
- For reproducibility, keep the random seed fixed when sampling from LLM outputs.

### Temporal Consistency Rules

- `created_at` <= `completed_at` when `completed` is true.
- `due_date` (if present) is typically after `created_at` but may be before (overdue) in ~5% of cases.
- Subtasks have `created_at` >= parent `created_at`.

### Referential Integrity & Business Logic

- Tasks reference sections and projects; sections are created per-project ensuring tasks are assigned only to existing sections.
- Assignees are chosen from users table; membership is not enforced for simplicity but the generator prefers users from the team owning the project.

## Running the Generator

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and adjust counts/dates
3. `python src/main.py`

The output SQLite is `output/asana_simulation.sqlite`.

## Next steps (for final submission)

- Polish and transfer this document to a Google Doc (shareable link).
- Add ER diagram image exported from dbdiagram.io.
- Optionally enable LLM enrichment for richer descriptions and annotate prompts used.
