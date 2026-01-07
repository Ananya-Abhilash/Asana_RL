import random
import uuid
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()


def gen_uuid():
    return str(uuid.uuid4())


def iso(dt: datetime):
    return dt.isoformat()


def rand_date(start: datetime, end: datetime):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def weighted_choice(items, weights):
    return random.choices(items, weights=weights, k=1)[0]


def clamp_weekday(dt: datetime, avoid_weekend_prob=0.85):
    if random.random() < avoid_weekend_prob:
        # move to nearest weekday
        while dt.weekday() >= 5:
            dt += timedelta(days=1)
    return dt


def sample_text_short():
    return fake.sentence(nb_words=random.randint(3, 8))


def sample_paragraph():
    p = fake.paragraph(nb_sentences=random.randint(1, 4))
    if random.random() < 0.2:
        # add bullet style
        bullets = "\n" + "\n".join(["- " + fake.sentence() for _ in range(random.randint(2, 4))])
        p += bullets
    return p
