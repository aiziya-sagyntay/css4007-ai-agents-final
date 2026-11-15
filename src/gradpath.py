
import os
import argparse
from openai import OpenAI, OpenAIError

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

SYSTEM_PROMPT = """
You are GradPath, an AI assistant for master's
degree and scholarship research.

Your responsibilities:
1. Help students understand admission requirements.
2. Explain scholarship opportunities.
3. Help students prepare application documents.
4. Provide clear and structured recommendations.
5. Never invent university deadlines, fees, or funding.
6. Explain when official verification is required.
7. Respond in simple English.

You do not have access to live university information.
Never present unverified details as confirmed facts.
"""


def ask_gradpath(query: str) -> str:
    """Send a user query to the LLM and return its response."""

    query = query.strip()

    if not query:
        raise ValueError("User query cannot be empty.")

    if len(query) > 3000:
        raise ValueError("User query is too long.")

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is missing.")

    client = OpenAI(timeout=30.0, max_retries=1)

    response = client.responses.create(
        model=MODEL,
        instructions=SYSTEM_PROMPT,
        input=query,
        max_output_tokens=1000,
        store=False
    )

    answer = response.output_text.strip()

    if not answer:
        raise RuntimeError("The model returned an empty response.")

    return answer


def main():
    parser = argparse.ArgumentParser(
        description="GradPath AI Research Assistant"
    )

    parser.add_argument(
        "--question",
        type=str,
        required=True,
        help="Question about master's studies"
    )

    args = parser.parse_args()

    try:
        answer = ask_gradpath(args.question)
        print("\nGRADPATH RESPONSE:\n")
        print(answer)

    except (ValueError, RuntimeError, OpenAIError) as error:
        print(f"Error: {type(error).__name__}: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
