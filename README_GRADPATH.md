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
