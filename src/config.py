import os
from dotenv import load_dotenv

load_dotenv()

# Base Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
DATA_DIR = os.path.join(BASE_DIR, 'data')
DB_PATH = os.path.join(OUTPUT_DIR, 'asana_simulation.sqlite')

# Database
DB_SCHEMA_PATH = os.path.join(BASE_DIR, 'schema.sql')

# Scraper Configuration
YC_SCRAPER_ENABLED = os.getenv('YC_SCRAPER_ENABLED', 'True').lower() == 'true'
YC_OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'sources', 'ycombinator.json')
FAIL_ON_SCRAPING_ERROR = os.getenv('FAIL_ON_SCRAPING_ERROR', 'False').lower() == 'true'
USER_PROVIDED_COMPANIES_FILE = os.getenv('USER_PROVIDED_COMPANIES_FILE') # Path to manual JSON file

# LLM Configuration
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai') # openai or gemini
LLM_API_KEY = os.getenv('LLM_API_KEY')
USE_LLM = bool(LLM_API_KEY) and os.getenv('USE_LLM', 'False').lower() == 'true'

# Simulation Settings
NUM_USERS = int(os.getenv('NUM_USERS', 7500)) # Scaled for 5k-10k requirement
START_DATE = os.getenv('START_DATE', '2023-01-01')
END_DATE = os.getenv('END_DATE', '2024-01-01')

# Ensure directories exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(YC_OUTPUT_PATH), exist_ok=True)
if USER_PROVIDED_COMPANIES_FILE and not os.path.isabs(USER_PROVIDED_COMPANIES_FILE):
     USER_PROVIDED_COMPANIES_FILE = os.path.join(BASE_DIR, USER_PROVIDED_COMPANIES_FILE)
