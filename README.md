# Data Analysis Agent

An agentic AI tool that lets you upload any CSV dataset and ask questions 
about it in plain English. The agent autonomously decides what analysis 
to run, writes and executes Python code, and explains findings in 
non-technical language.

## What it does
- Upload any CSV dataset
- Ask questions in plain English
- Agent writes and executes pandas code autonomously
- Returns results with plain English explanations and visualizations
- Shows the code it ran for full transparency

## How it works (Agentic Loop)
1. **Observe** — reads dataset structure, columns, types, missing values
2. **Plan** — decides what analysis to run based on your question
3. **Act** — writes and executes Python pandas/matplotlib code
4. **Observe** — interprets the output
5. **Respond** — explains findings in plain English

## Tech Stack
- Python
- Streamlit
- Pandas, Matplotlib, Seaborn
- Anthropic Claude API / Google Gemini API
- python-dotenv

## Use Cases
- Exploratory data analysis
- Finding trends and patterns
- Identifying anomalies and outliers
- Generating visualizations
- Summarizing insights for non-technical stakeholders

## Setup
1. Clone the repo
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Add your API key to `.env`
6. Run: `streamlit run app.py`
