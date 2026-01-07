from faker import Faker
from src.utils.helpers import gen_uuid, iso
import random

fake = Faker()


def generate_users(conn, org_id, count=1000, start_date=None):
    cur = conn.cursor()
    users = []
    for _ in range(count):
        user_id = gen_uuid()
        name = fake.name()
        email = fake.unique.company_email() if random.random() < 0.6 else fake.unique.email()
        title = random.choice([
            "Software Engineer", "Product Manager", "Designer", "Marketing Manager",
            "Customer Success", "Sales", "DevOps Engineer", "Data Scientist", "HR"
        ])
        hire = fake.date_between(start_date='-5y', end_date='today').isoformat()
        created_at = hire
        cur.execute(
            "INSERT INTO users(user_id, org_id, full_name, email, title, hire_date, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, org_id, name, email, title, hire, created_at)
        )
        users.append(user_id)
    conn.commit()
    return users
