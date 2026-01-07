# How to Enable OpenAI and Run the Simulation

Follow these steps to generate high-quality data using OpenAI.

### 1. Configure the Environment
Open the `.env` file in the root directory (`c:/Asana_RL/.env`). If it doesn't exist, copy `.env.example` to `.env`.

Add or update the following lines:

```ini
USE_LLM=True
LLM_PROVIDER=openai
LLM_API_KEY=sk-proj-YOUR_ACTUAL_OPENAI_KEY_HERE
```
> **Note**: Replace `sk-proj-...` with your actual key starting with `sk-`.

### 2. Verify settings
Ensure `NUM_USERS` is set to your desired scale (e.g., 7500).

```ini
NUM_USERS=7500
```

### 3. Run the Simulation
Open your terminal in `c:/Asana_RL` and run:

```powershell
.venv\Scripts\python.exe -m src.main
```

### 4. Check Output
The script will print progress. Once done, your database will be at:
`output/asana_simulation.sqlite`
