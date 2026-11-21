# GradPath - AI Scholarship Research Agent

## Project Overview

GradPath is an AI assistant designed to help students
research master's degrees and scholarship opportunities.

Difficulty level: A (Advanced)

## Week 11 Functionality

The current prototype can:
- Accept a user question through the command line.
- Send requests to a real OpenAI language model.
- Generate recommendations about master's applications.
- Validate empty and overly long inputs.
- Handle missing API keys and empty model responses.
- Handle OpenAI API errors.

This is an initial LLM-powered prototype.
Autonomous planning and tool calling will be added later.

## Setup

1. Install Python 3.10 or newer.
2. Install dependencies:

   pip install -r requirements.txt

3. Set OPENAI_API_KEY in your environment.
4. Optionally set OPENAI_MODEL (default: gpt-6-luna).

Never commit a real API key.

## Run the Application

python src/gradpath.py --question "What documents do I need for a master's degree?"

## Run Tests

python -m unittest discover -s tests -p "test_gradpath.py" -v

## Limitations

GradPath does not yet have live university search.
It cannot independently verify deadlines, tuition fees,
scholarship amounts, or admission requirements.
Official university sources must be checked.

## Planned Development

Week 12: Core functionality and structured data.
Week 13: LLM tool calling.
Week 14: Multi-step autonomous workflows.
Week 15: Guardrails and reliability.
Week 16: Evaluation and improvements.
Week 17: Final submission and defense.

## AI Assistance

ChatGPT was used to help plan, implement, explain,
and test the initial prototype.
The program was executed and tested in Google Colab.


## Week 12 - Core Functionality

The GradPath prototype now supports a local catalog
of 15 master's degree programs:

- Italy: 8 programs
- Germany: 6 programs
- France: 1 program

### Implemented Features

1. Load and validate the program catalog.
2. Search programs by country, field, and language.
3. Retrieve detailed program information by ID.
4. Check recorded scholarship information.
5. Return an unknown status when scholarship data
   is not available.
6. Reject malformed records and duplicate IDs.
7. Display structured JSON results.

### Run Catalog Search

```bash
python src/gradpath.py --search --country Italy --field "Data Science" --language English
```

### Get Program Details

```bash
python src/gradpath.py --program-id IT-02
```

### Check Scholarships

```bash
python src/gradpath.py --scholarships-for IT-02
```

### Run Automated Tests

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### Week 12 Test Results

- Python tests: 18 passed.
- Instructor starter tests: 10 passed.
- Integration checks: 3 passed.
- Proposal validation: passed.

### Current Limitations

The catalog contains 15 program records, but
deadlines, tuition fees, scholarship details,
and admission requirements are not yet populated.

Program information and official URLs require
further source verification before being treated
as fully confirmed.

Search tools are currently invoked directly
through the command-line interface.

Automatic LLM tool calling and autonomous planning
are planned for the next development stages.
