import os
import sqlite3
import random
from datetime import datetime

# Local imports
from src.generators import users as users_gen
from src.generators import projects as projects_gen
from src.generators import tasks as tasks_gen
from src.scrapers.ycombinator import fetch_yc_companies
from src.utils.helpers import gen_uuid, iso
from src.config import (
    DB_PATH, 
    NUM_USERS, 
    START_DATE, 
    END_DATE, 
    DB_SCHEMA_PATH,
    YC_SCRAPER_ENABLED
)

def ensure_output_dir(path):
    d = os.path.dirname(path)
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)

def create_db(conn):
    cur = conn.cursor()
    with open(DB_SCHEMA_PATH, 'r', encoding='utf-8') as f:
        cur.executescript(f.read())
    conn.commit()

def main():
    print(f"Starting Simulation...")
    print(f"  Users: {NUM_USERS}")
    print(f"  Date Range: {START_DATE} to {END_DATE}")
    print(f"  DB Path: {DB_PATH}")

    ensure_output_dir(DB_PATH)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    conn.execute('PRAGMA foreign_keys = ON;')
    create_db(conn)

    # 1. Organization
    # Fetch real company names
    companies = fetch_yc_companies()
    if companies:
        company_data = random.choice(companies)
        org_name = company_data['name']
        domain = company_data.get('url')
    else:
        org_name = 'Acme Enterprise'
        domain = 'example.com'

    print(f"Creating Organization: {org_name}")
    org_id = gen_uuid()
    cur = conn.cursor()
    cur.execute('INSERT INTO organizations(org_id, name, domain, created_at) VALUES (?, ?, ?, ?)',
                (org_id, org_name, domain, iso(datetime.now())))
    conn.commit()

    # 2. Teams
    print("Generating Teams...")
    TEAMS_COUNT = max(5, int(NUM_USERS / 10)) # approx 10 users per team
    teams = projects_gen.generate_teams(conn, org_id, teams_count=TEAMS_COUNT)

    # 3. Users
    print("Generating Users...")
    users = users_gen.generate_users(conn, org_id, count=NUM_USERS, start_date=START_DATE)

    # 4. Team Memberships
    print("Assigning Team Memberships...")
    cur = conn.cursor()
    for t in teams:
        # 5-15 members per team
        team_size = random.randint(5, 15)
        members = random.sample(users, min(len(users), team_size))
        for m in members:
            cur.execute('INSERT INTO team_memberships(membership_id, team_id, user_id, role, joined_at) VALUES (?, ?, ?, ?, ?)',
                        (gen_uuid(), t, m, random.choice(['member', 'admin']), iso(datetime.now())))
    conn.commit()

    # 5. Projects
    print("Generating Projects...")
    projects = projects_gen.generate_projects(conn, org_id, teams, per_team_min=2, per_team_max=5)

    # 6. Tasks
    print("Generating Tasks (this may take a while)...")
    tasks = tasks_gen.generate_tasks(conn, org_id, projects, users, density=30, start_date=START_DATE, end_date=END_DATE)

    conn.close()
    print(f"SUCCESS: Wrote database to {DB_PATH}")
    print(f"  Total Teams: {len(teams)}")
    print(f"  Total Projects: {len(projects)}")
    print(f"  Total Tasks: {len(tasks)}")

if __name__ == '__main__':
    main()
