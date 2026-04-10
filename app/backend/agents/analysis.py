from openai import OpenAI
from .state import AgentState

_client = OpenAI()

# Will be injected by graph.py at build time
_code_runner = None


def set_dependencies(code_runner) -> None:
    global _code_runner
    _code_runner = code_runner


CODE_GEN_PROMPT = """\
You are a data analysis agent. Write Python pandas code to answer the question.

Rules:
- Read data with: df = pd.read_csv('data.csv')
- Always import pandas as pd
- Print the final result with print()
- Return ONLY the code, no explanation, no markdown fences

Question: {question}
"""


def analysis_agent(state: AgentState) -> dict:
    """
    Generates pandas code for the question and executes it in E2B sandbox.

    Reads:  state['question'], state['source']
    Writes: state['analysis_result']
    """
    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": CODE_GEN_PROMPT.format(question=state["question"]),
            }
        ],
    )

    code = response.choices[0].message.content.strip()
    result = _code_runner.run(code=code, file_path=state["source"])

    if result["success"]:
        return {"analysis_result": result["output"]}

    return {"analysis_result": f"Error running analysis: {result['output']}"}
