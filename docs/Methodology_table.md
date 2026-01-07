# Methodology — Column-level Data Generation (Table Format)

This file presents the column-by-column data generation strategy for key tables in the Asana simulation, matching the example layout provided.

Table: tasks

| Column           | Data Type   | Source Strategy        | Methodology & Justification                                                                                                                                                                                                 |
| :--------------- | :---------- | :--------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `task_id`        | TEXT (UUID) | Generated              | UUIDv4 generation to simulate Asana's GID format; stable and unique across tables.                                                                                                                                          |
| `project_id`     | TEXT (FK)   | Derived                | Selected from generated `projects`. Ensures tasks belong to existing projects.                                                                                                                                              |
| `section_id`     | TEXT (FK)   | Derived                | Chosen from `sections` created per project (default sections: Backlog, To Do, In Progress, Review, Done); maintains project-scoped section consistency.                                                                     |
| `parent_task_id` | TEXT (FK)   | Generated/Derived      | Represents subtask relationship. ~20-30% of tasks have 1–3 subtasks; subtasks reference parent `task_id` and have `created_at` >= parent.                                                                                   |
| `org_id`         | TEXT (FK)   | Derived                | Points to organization record; inherited from project/org context.                                                                                                                                                          |
| `name`           | TEXT        | Templates + Heuristics | Short actionable titles: verbs (Fix, Implement, Design) + component/context. Engineering: "[Action] [Component] - [Detail]". Marketing: "[Campaign] - [Deliverable]". Uses varied templates to avoid predictable sequences. |
| `description`    | TEXT        | Faker + LLM (optional) | 20% empty; 50% short (1–3 sentences); 30% long with bullets. Default uses `Faker` paragraphs and injected bullets; optional LLM enrichment uses temperature≈0.7, few-shot examples from `prompts/`.                         |
| `assignee_id`    | TEXT (FK)   | Heuristics/Derived     | ~85% assigned, chosen preferentially from users in the owning team; 15% unassigned to reflect planning/triage items. Assignment weighted by workload and team membership.                                                   |
| `created_by`     | TEXT (FK)   | Derived                | Random user from project/team, often same as `assignee_id` with some variance.                                                                                                                                              |
| `created_at`     | TIMESTAMP   | Synthetic + Heuristics | Sampled across the configured date range with weekday bias (higher Mon–Wed). Projects spawn creation clusters (e.g., sprint kickoff dates).                                                                                 |
| `due_date`       | DATE        | Synthetic + Heuristics | Distribution: 25% within 1 week, 40% within 1 month, 20% 1–3 months, 10% no due date, 5% overdue. Weekends avoided ~85% of the time. Engineering tasks cluster around sprint boundaries.                                    |
| `completed`      | BOOLEAN     | Synthetic + Heuristics | Completion rates vary by project type: sprint (70–85%), bug-tracking (60–70%), ongoing/ops (40–50%). Generator applies a baseline (~60%) with project-level adjustments.                                                    |
| `completed_at`   | TIMESTAMP   | Derived                | If `completed`, `completed_at` = `created_at` + offset sampled from a right-skewed distribution (typical 1–14 days). Always after `created_at` and not in the future.                                                       |
| `priority`       | TEXT        | Derived/Enum           | Optional custom field simulated as 'Low','Medium','High','Critical' with realistic skew (most tasks Medium).                                                                                                                |
| `effort`         | INTEGER     | Synthetic              | Story-point-like integer (0,1,2,3,5,8) sampled with a distribution favoring small sizes.                                                                                                                                    |

Table: users

| Column      | Data Type   | Source Strategy                  | Methodology & Justification                                                                                                   |
| :---------- | :---------- | :------------------------------- | :---------------------------------------------------------------------------------------------------------------------------- |
| `user_id`   | TEXT (UUID) | Generated                        | `uuid4` for uniqueness.                                                                                                       |
| `org_id`    | TEXT (FK)   | Derived                          | Points to organization.                                                                                                       |
| `full_name` | TEXT        | Faker (census-based)             | Uses `Faker` with realistic name distributions. Ensures cultural diversity by using Faker locales where applicable.           |
| `email`     | TEXT        | Faker / company-email heuristics | Mix of company-specific emails and generic emails (≈60% company emails) to reflect directory completeness.                    |
| `title`     | TEXT        | Template + Sampling              | Titles sampled from realistic role lists (Engineer, PM, Designer, Marketing Manager, etc.) with skew matching a B2B SaaS org. |
| `hire_date` | DATE        | Synthetic                        | Distributed over past 0–10 years; newer employees more likely in product/marketing cohorts.                                   |
| `is_active` | BOOLEAN     | Synthetic                        | Mostly active; a small percent inactive/disabled to simulate offboarded users.                                                |

Table: teams

| Column        | Data Type   | Source Strategy   | Methodology & Justification                                                                                  |
| :------------ | :---------- | :---------------- | :----------------------------------------------------------------------------------------------------------- |
| `team_id`     | TEXT (UUID) | Generated         | `uuid4`.                                                                                                     |
| `org_id`      | TEXT (FK)   | Derived           | Organization association.                                                                                    |
| `name`        | TEXT        | Templates + Faker | Names reflect functional groups ("Payments", "Growth", "Frontend") and include an index to avoid duplicates. |
| `description` | TEXT        | Faker             | Short description of team responsibilities.                                                                  |

Table: projects

| Column                    | Data Type   | Source Strategy             | Methodology & Justification                                                                                                                 |
| :------------------------ | :---------- | :-------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------ |
| `project_id`              | TEXT (UUID) | Generated                   | `uuid4`.                                                                                                                                    |
| `team_id`                 | TEXT (FK)   | Derived                     | Each project is owned by a team.                                                                                                            |
| `org_id`                  | TEXT (FK)   | Derived                     | Organization association.                                                                                                                   |
| `name`                    | TEXT        | Templates + Public Patterns | Project names drawn from Asana templates, GitHub milestone titles, and product launch language (e.g., "Payments v2", "Q3 Growth Campaign"). |
| `description`             | TEXT        | Faker + Templates           | Short project charter; may include success criteria and milestones.                                                                         |
| `start_date` / `end_date` | DATE        | Synthetic                   | Start aligns with `created_at`; end either absent or set based on project type (sprints 2–4 weeks, initiatives 1–6 months).                 |

Design decisions (summary)

- Custom fields: modeled with `custom_field_definitions` (per-organization) and `custom_field_values` (task-level). Field `options` stores enum choices as JSON/text. Values stored across `value_text`, `value_number`, and `value_bool` columns to support common types.
- Task hierarchy: single `tasks` table with `parent_task_id` referencing `tasks(task_id)` to support nested subtasks and simplified querying.
- Sections: created per-project so section membership is scoped and consistent.

Data sources & evidence

- Company name patterns: Y Combinator directory, public Crunchbase lists (used only for naming patterns, not copied data).
- Task naming patterns: public GitHub issues, Asana community templates, ProductHunt launch descriptions.
- Distribution benchmarks: Asana "Anatomy of Work" reports and Agile literature for sprint lengths, completion/cycle times. These guided due-date and completion-rate distributions.

Temporal & relational consistency rules

- `created_at` <= `completed_at` when `completed` is true.
- `due_date` may fall before `created_at` for overdue items (≈5% of tasks).
- Subtasks' `created_at` are not earlier than their parent's `created_at`.
- Tasks reference sections that exist on the same project.

LLM usage (optional)

- Prompts are in `prompts/`. When enabled, use temperature≈0.7, 2–3 few-shot examples, and request 1–3 variants to increase diversity. Keep seeds for reproducibility.

Running the generator

1. `pip install -r requirements.txt`
2. Copy `.env.example` → `.env` and set `USERS_COUNT`/`TEAMS_COUNT`/date range.
3. `python src/main.py`

Output: `output/asana_simulation.sqlite`
