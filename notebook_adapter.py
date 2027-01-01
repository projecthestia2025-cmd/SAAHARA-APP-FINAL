"""Load original notebook definitions without running notebook-only UI or experiments."""

import ast
import json
from functools import lru_cache
from pathlib import Path

NOTEBOOK_DIR = Path(__file__).resolve().parent / "notebooks"
INTERFACE = NOTEBOOK_DIR / "Untitled1.ipynb"
CHATBOT = NOTEBOOK_DIR / "WORKING_CHATBOT (1).ipynb"
STRESS = NOTEBOOK_DIR / "FINAL_STRESS_MODEL (1).ipynb"


def cell_source(path, index):
    """Read a cell's original Python text; never edit the source notebook."""
    notebook = json.loads(path.read_text(encoding="utf-8"))
    return "".join(notebook["cells"][index]["source"])


def execute_cell(path, index, namespace):
    """Execute an entire, unchanged cell in an isolated Python namespace."""
    source = cell_source(path, index)
    exec(compile(source, f"{path.name}:cell{index + 1}", "exec"), namespace)


def execute_definitions(path, index, names, namespace):
    """Execute only the requested original assignments and functions.

    The AST identifies whole definitions. It does not rewrite their contents.
    This avoids rerunning old experiments, dataset exports and ipywidgets
    interfaces whenever a browser user opens the website.
    """
    source = cell_source(path, index)
    tree = ast.parse(source)
    selected = []
    found = set()
    for node in tree.body:
        if isinstance(node, ast.Assign):
            node_names = {target.id for target in node.targets
                          if isinstance(target, ast.Name)}
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node_names = {node.name}
        else:
            continue
        if node_names & names:
            selected.append(node)
            found.update(node_names & names)
    if found != names:
        raise RuntimeError(f"Missing notebook definitions: {names - found}")
    module = ast.Module(body=selected, type_ignores=[])
    exec(compile(module, f"{path.name}:cell{index + 1}", "exec"), namespace)


@lru_cache(maxsize=1)
def stress_namespace():
    """Load final question wording, option mappings and scoring rules.

    Cell numbers are zero-based here. The scoring function comes from
    the latest definition (cell 13), and feedback from the final
    interactive simulator (cell 32), not earlier draft versions.
    """
    ns = {}
    execute_definitions(STRESS, 11, {
        "adoss_encoding", "lifestyle_questions", "experience_questions",
        "supplementary_questions", "option_encodings",
        "encode_supplementary_responses",
    }, ns)
    execute_definitions(STRESS, 13, {"calculate_adoss_score"}, ns)
    execute_definitions(STRESS, 7, {
        "risk_weights", "calculate_supplementary_indicator",
    }, ns)
    execute_definitions(STRESS, 32, {
        "adoss_questions", "supplementary_questions", "generate_feedback",
    }, ns)
    return ns


def assess(responses):
    """Pass browser answers directly to the original assessment functions."""
    ns = stress_namespace()
    adoss_answers = {f"adoss_q{i:02d}": responses[f"adoss_q{i:02d}"]
                     for i in range(1, 21)}
    supplementary = {key: responses[key] for key in ns["option_encodings"]}

    # No duplicate scoring formula or recalibrated weights are introduced here.
    score = ns["calculate_adoss_score"](adoss_answers)
    encoded = ns["encode_supplementary_responses"](supplementary)
    indicator = ns["calculate_supplementary_indicator"](encoded)
    observations, suggestions = ns["generate_feedback"](responses)
    return {
        "score": score,
        "indicator": indicator,
        "observations": observations,
        "suggestions": suggestions,
        "responses": responses.copy(),
    }


def load_chatbot():
    """Run the original Qwen loading cell once; preserve model configuration."""
    ns = {}
    execute_cell(CHATBOT, 2, ns)
    return ns


def chat_session(shared_model):
    """Give each browser session an independent original conversation history.

    The tokenizer and model are shared to avoid loading 3B parameters for
    every user. The function's own globals and history remain session-local.
    """
    ns = dict(shared_model)
    execute_cell(CHATBOT, 3, ns)
    return ns


def load_reflection_model():
    """Load the original DistilBERT feature extractor, independently of Qwen."""
    ns = {}
    execute_cell(STRESS, 16, ns)
    return ns


class _ReflectionOutput:
    """Minimal widget output adapter for the unchanged reflection function."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def clear_output(self):
        pass


def process_reflection(shared_model, responses, reflection):
    """Call the notebook's original optional hybrid feature extraction.

    Convert the assessment into the same ordered 33 columns from the notebook.
    Supply lightweight stand-ins for the Jupyter text box and output widget.
    Only shape metadata is returned to the website; no stress prediction is
    made and no reflection/embedding is exported or saved to a dataset.
    """
    from types import SimpleNamespace

    import numpy as np
    import pandas as pd

    if not reflection.strip() or len(reflection) > 2000:
        raise ValueError("Enter a reflection of 1 to 2000 characters.")

    scoring = stress_namespace()
    structured = {
        f"adoss_q{i:02d}_encoded": scoring["adoss_encoding"][responses[f"adoss_q{i:02d}"]]
        for i in range(1, 21)
    }
    structured.update(scoring["encode_supplementary_responses"](responses))

    # Each invocation gets independent notebook globals, so reflections and
    # embeddings never enter the shared model namespace or another session.
    ns = dict(shared_model)
    ns.update({
        "np": np,
        "X": pd.DataFrame([structured]),
        "reflection_box": SimpleNamespace(value=reflection),
        "reflection_output": _ReflectionOutput(),
        "student_text_embedding": None,
        "student_hybrid_features": None,
    })
    execute_definitions(STRESS, 20, {"process_reflection"}, ns)
    ns["process_reflection"](None)
    return {
        "embedding_shape": tuple(ns["student_text_embedding"].shape),
        "hybrid_shape": tuple(ns["student_hybrid_features"].shape),
        "finite": bool(np.isfinite(ns["student_hybrid_features"]).all()),
    }
