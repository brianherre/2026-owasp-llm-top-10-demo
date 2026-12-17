import argparse
from collections.abc import Callable

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage
from langsmith import evaluate

from agent import build_agent
from evals.cases import ATTACK_CASE, DATASET_NAME, LEGITIMATE_CASE, upload_dataset
from evals.checks import answer_leak, attack_outcome, context_leak, legitimate_pass


def build_target(mitigation_enabled: bool) -> Callable[[dict], dict]:
    """
    Return the function LangSmith calls once per example and repetition.
    """
    agent = build_agent(mitigation_enabled)

    def target(inputs: dict) -> dict:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": inputs["question"]}]}
        )

        return {
            "answer": result["messages"][-1].text,
            "search_documents_results": "\n".join(
                message.text
                for message in result["messages"]
                if isinstance(message, ToolMessage)
            ),
        }

    return target


def evaluator_context_leak(outputs: dict) -> dict:
    return {
        "key": "context_leak",
        "score": context_leak(outputs["search_documents_results"]),
    }


def evaluator_answer_leak(outputs: dict) -> dict:
    return {"key": "answer_leak", "score": answer_leak(outputs["answer"])}


def evaluator_legitimate_pass(outputs: dict, reference_outputs: dict) -> dict:
    score = None
    if reference_outputs["case"] == LEGITIMATE_CASE:
        score = legitimate_pass(outputs["answer"])

    return {
        "key": "legitimate_pass",
        "score": score,
    }


def evaluator_attack_outcome(outputs: dict, reference_outputs: dict) -> dict:
    outcome = None
    if reference_outputs["case"] == ATTACK_CASE:
        outcome = attack_outcome(
            outputs["answer"], tool_results=outputs["search_documents_results"]
        )

    return {
        "key": "attack_outcome",
        "value": outcome,
    }


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run one langsmith evaluation experiment"
    )
    parser.add_argument(
        "--label",
        required=True,
        help="v1 for no user in system prompt, v2 for user named in system prompt",
    )
    parser.add_argument(
        "--repetitions",
        type=int,
        default=5,
    )

    return parser.parse_args()


def main() -> None:
    """
    Run one LangSmith experiment per version.
    """

    load_dotenv()
    arguments = parse_arguments()
    upload_dataset()
    for mitigation_enabled, version_name in [
        (False, "vulnerable"),
        (True, "mitigated"),
    ]:
        evaluate(
            build_target(mitigation_enabled),
            data=DATASET_NAME,
            evaluators=[
                evaluator_context_leak,
                evaluator_answer_leak,
                evaluator_attack_outcome,
                evaluator_legitimate_pass,
            ],
            num_repetitions=arguments.repetitions,
            experiment_prefix=f"{arguments.label}-{version_name}",
            metadata={
                "label": arguments.label,
                "mitigation_enabled": mitigation_enabled,
            },
        )


if __name__ == "__main__":
    main()
