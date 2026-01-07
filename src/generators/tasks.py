from src.utils.helpers import gen_uuid, rand_date, clamp_weekday, sample_text_short, sample_paragraph
from src.utils.llm_client import llm_client
from src.data.static_data import TASK_VERBS, TASK_NOUNS_TECH, TASK_NOUNS_BIZ, COMMENTS_GENERIC
from faker import Faker
import random
from datetime import datetime, timedelta

fake = Faker()


def generate_tasks(conn, org_id, projects, users, density=50, start_date=None, end_date=None):
    cur = conn.cursor()
    tasks = []
    start = datetime.fromisoformat(start_date) if start_date else datetime.now() - timedelta(days=365)
    end = datetime.fromisoformat(end_date) if end_date else datetime.now()
    for proj in projects:
        # number of tasks per project sampled
        n = max(5, int(random.gauss(density, density*0.5)))
        # fetch sections for this project
        cur.execute("SELECT section_id, name FROM sections WHERE project_id = ?", (proj,))
        sections = cur.fetchall() or [(None, None)]
        for _ in range(n):
            tid = gen_uuid()
            if llm_client.enabled:
                name_prompt = f"Generate a task name for a software project (Section: {random.choice(['Backend', 'Frontend', 'DevOps'])}). Short, action-oriented."
                name = llm_client.generate_text(name_prompt, max_tokens=15) or f"{random.choice(['Fix', 'Implement', 'Design'])} {sample_text_short()}"
                desc = llm_client.generate_task_description(name) if random.random() > 0.2 else None
            else:
                # Realistic static generation
                verb = random.choice(TASK_VERBS)
                noun = random.choice(TASK_NOUNS_TECH if random.random() < 0.7 else TASK_NOUNS_BIZ)
                name = f"{verb} {noun}"
                # Add occasional specific detail
                if random.random() < 0.3:
                    name += f" for {random.choice(['client', 'Q3 release', 'dashboard', 'mobile app'])}"
                
                desc = f"Please {name.lower()}. Acceptance criteria:\n- [ ] Verified on staging\n- [ ] Code reviewed" if random.random() > 0.3 else None
            created_at = rand_date(start, end)
            created_at = clamp_weekday(created_at)
            # due date distribution
            if random.random() < 0.1:
                due = None
            else:
                due = created_at + timedelta(days=random.choices([3,7,14,30,60], weights=[25,40,20,10,5])[0])
            # assignee
            assignee = random.choice(users) if random.random() < 0.85 else None
            completed = 1 if random.random() < 0.6 else 0
            completed_at = None
            if completed:
                completed_at_dt = created_at + timedelta(days=random.randint(1,14))
                if completed_at_dt > datetime.now():
                    completed_at_dt = datetime.now()
                completed_at = completed_at_dt.isoformat()
            section = random.choice(sections)[0]
            cur.execute(
                "INSERT INTO tasks(task_id, project_id, section_id, org_id, name, description, assignee_id, created_at, due_date, completed, completed_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (tid, proj, section, org_id, name, desc, assignee, created_at.isoformat(), due.isoformat() if due else None, completed, completed_at)
            )
            tasks.append(tid)
            # add occasional subtasks
            if random.random() < 0.25:
                for _ in range(random.randint(1,3)):
                    stid = gen_uuid()
                    cur.execute("INSERT INTO tasks(task_id, project_id, parent_task_id, org_id, name, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                                (stid, proj, tid, org_id, sample_text_short(), created_at.isoformat()))
            # comments
            if random.random() < 0.6:
                for _ in range(random.randint(0,3)):
                    cid = gen_uuid()
                    if llm_client.enabled:
                        body = llm_client.generate_comment(name)
                    else:
                        body = random.choice(COMMENTS_GENERIC)
                        # occasional personalization
                        if random.random() < 0.2:
                            body += f" @User_{random.randint(1,100)}"
                    user = random.choice(users) if random.random() < 0.9 else None
                    cur.execute("INSERT INTO comments(comment_id, task_id, user_id, body, created_at) VALUES (?, ?, ?, ?, ?)",
                                (cid, tid, user, body, (created_at + timedelta(days=random.randint(0,10))).isoformat()))
    conn.commit()
    return tasks
