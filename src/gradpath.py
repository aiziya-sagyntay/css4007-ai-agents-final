
"""GradPath - Master's and Scholarship Research Assistant."""

import os
import json
import argparse

from openai import OpenAI, OpenAIError

from catalog import (
    search_programs,
    get_program_details,
    find_scholarships
)

from agent import run_agent
from workflow import run_workflow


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
    """Send a question to the OpenAI language model."""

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


def print_json(data):
    """Display structured JSON information."""

    print(json.dumps(
        data,
        indent=2,
        ensure_ascii=False
    ))


def main():
    parser = argparse.ArgumentParser(
        description="GradPath AI Research Assistant"
    )

    mode = parser.add_mutually_exclusive_group(required=True)

    mode.add_argument(
        "--question",
        type=str,
        help="Ask a question using the LLM"
    )

    mode.add_argument(
        "--agent",
        type=str,
        help="Run the AI agent with automatic tool calling"
    )

    mode.add_argument(
        "--workflow",
        type=str,
        help="Run the Week 14 autonomous workflow"
    )

    mode.add_argument(
        "--search",
        action="store_true",
        help="Search university programs"
    )

    mode.add_argument(
        "--program-id",
        type=str,
        help="Get details of a program"
    )

    mode.add_argument(
        "--scholarships-for",
        type=str,
        help="Get scholarship data for a program"
    )

    parser.add_argument("--country", type=str)
    parser.add_argument("--field", type=str)
    parser.add_argument("--language", type=str)

    args = parser.parse_args()

    if not args.search and any(
        x is not None for x in
        (args.country, args.field, args.language)
    ):
        parser.error(
            "Country, field and language filters "
            "require --search."
        )

    try:
        if args.workflow is not None:
            result = run_workflow(args.workflow)

            print("\nGRADPATH AUTONOMOUS WORKFLOW\n")
            print("Status:", result["status"])
            print("Rounds:", result["rounds"])
            print("Tool calls:", len(result["tool_calls"]))
            print("Stop reason:", result["state"]["stop_reason"])

            print("\nFINAL PLAN:")
            for step in result["state"]["plan"]:
                print(f"- [{step['status']}] {step['description']}")

            print("\nFINAL ANSWER:\n")
            print(result["answer"])

            if result["status"] == "failed":
                raise SystemExit(1)

        elif args.agent is not None:

            result = run_agent(args.agent)

            print("\nGRADPATH AI AGENT\n")
            print("Status:", result["status"])
            print("Rounds:", result["rounds"])

            print("\nTools used:")
            for tool in result["tool_calls"]:
                print(
                    f"- {tool['name']}: {tool['status']}"
                )

            print("\nFINAL ANSWER:\n")
            print(result["answer"])

        elif args.question is not None:

            answer = ask_gradpath(args.question)

            print("\nGRADPATH LLM RESPONSE:\n")
            print(answer)

        elif args.search:

            results = search_programs(
                country=args.country,
                field=args.field,
                language=args.language
            )

            print(f"\nFOUND {len(results)} PROGRAM(S):\n")
            print_json(results)

        elif args.program_id is not None:

            program = get_program_details(
                args.program_id
            )

            if program is None:
                print("Program not found.")
            else:
                print_json(program)

        elif args.scholarships_for is not None:

            result = find_scholarships(
                args.scholarships_for
            )

            print_json(result)

    except (
        ValueError,
        RuntimeError,
        OSError,
        OpenAIError
    ) as error:

        print(
            f"Error: {type(error).__name__}: {error}"
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
