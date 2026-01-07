from faker import Faker
from src.utils.helpers import gen_uuid
from src.utils.llm_client import llm_client
from src.data.static_data import PROJECT_TEMPLATES
import random

fake = Faker()


def generate_teams(conn, org_id, teams_count=50):
    cur = conn.cursor()
    teams = []
    for i in range(teams_count):
        team_id = gen_uuid()
        name = f"{fake.job().split()[-1]} Team {i+1}"
        desc = fake.sentence()
        created_at = fake.date_this_year().isoformat()
        cur.execute("INSERT INTO teams(team_id, org_id, name, description, created_at) VALUES (?, ?, ?, ?, ?)",
                    (team_id, org_id, name, desc, created_at))
        teams.append(team_id)
    conn.commit()
    return teams


def generate_projects(conn, org_id, teams, per_team_min=2, per_team_max=6):
    cur = conn.cursor()
    projects = []
    for team in teams:
        for _ in range(random.randint(per_team_min, per_team_max)):
            pid = gen_uuid()
            if llm_client.enabled:
                name_prompt = f"Generate a realistic project name for a {fake.job().split()[-1]} team. Short."
                name = llm_client.generate_text(name_prompt, max_tokens=10) or " ".join(fake.words(nb=random.randint(2,4))).title() + f" Project"
                desc_prompt = f"Generate a brief description for a project named '{name}'. 1 sentence."
                desc = llm_client.generate_text(desc_prompt, max_tokens=50) or fake.paragraph()
            else:
                # Use static data for realism
                category = random.choice(list(PROJECT_TEMPLATES.keys()))
                base_name = random.choice(PROJECT_TEMPLATES[category])
                # Add variation to ensure 5000+ employees don't have identical project names
                suffix = random.choice(['Alpha', 'Beta', 'V2', '2024', 'Q3', 'Launch', 'Revamp']) if random.random() > 0.7 else ""
                name = f"{base_name} {suffix}".strip()
                desc = f"{category} project focused on {base_name.lower()} to improve efficiency and metrics."
            created_at = fake.date_between(start_date='-1y', end_date='today').isoformat()
            cur.execute(
                "INSERT INTO projects(project_id, team_id, org_id, name, description, created_at, start_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (pid, team, org_id, name, desc, created_at, created_at)
            )
            # add default sections
            for idx, s in enumerate(["Backlog", "To Do", "In Progress", "Review", "Done"]):
                sid = gen_uuid()
                cur.execute("INSERT INTO sections(section_id, project_id, name, ord) VALUES (?, ?, ?, ?)", (sid, pid, s, idx))
            projects.append(pid)
    conn.commit()
    return projects
