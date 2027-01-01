"""Offline regression tests. Model weights and Streamlit are not needed."""

import ast
import contextlib
import difflib
import hashlib
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from app import build_interface_source
from notebook_adapter import (
    INTERFACE, assess, cell_source, chat_session, stress_namespace,
)


class IntegrationTests(unittest.TestCase):
    def answers(self, adoss_option):
        ns = stress_namespace()
        response = {f"adoss_q{i:02d}": adoss_option for i in range(1, 21)}
        response.update({key: next(iter(options))
                         for key, options in ns["option_encodings"].items()})
        return response

    def test_notebooks_match_original_hashes(self):
        # These digests were recorded directly from the user's original files.
        root = Path(__file__).resolve().parent
        expected = json.loads((root / "original_notebook_sha256.json").read_text())
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((root / "notebooks" / name).read_bytes()).hexdigest(), digest)

    def test_interface_only_placeholder_changes(self):
        original = cell_source(INTERFACE, 1)
        integrated = build_interface_source()
        ast.parse(integrated)
        self.assertEqual(integrated.count("render_assessment()"), 1)
        self.assertEqual(integrated.count("render_chatbot()"), 2)
        changes = [line for line in difflib.ndiff(original.splitlines(), integrated.splitlines())
                   if line.startswith("+ ")]
        self.assertEqual([line.strip() for line in changes], [
            "+     render_assessment()", "+         render_chatbot()",
            "+             render_chatbot()",
        ])

    def test_all_ad_questions_and_original_scoring(self):
        ns = stress_namespace()
        self.assertEqual(len(ns["adoss_questions"]), 20)
        self.assertEqual(len(ns["supplementary_questions"]), 13)
        # These expected results come from the original notebook's test cases.
        for option, score in zip(ns["adoss_encoding"], (6, 22, 38, 54)):
            self.assertEqual(assess(self.answers(option))["score"], score)

    def test_original_feedback_and_supplementary_calculation(self):
        response = self.answers("Several days")
        response["workload_pressure"] = "Extremely"
        response["feeling_overwhelmed"] = "Often"
        result = assess(response)
        self.assertIn("You reported considerable academic pressure.", result["observations"])
        self.assertIn("You reported frequently feeling overwhelmed.", result["observations"])
        ns = stress_namespace()
        self.assertEqual(result["indicator"], ns["calculate_supplementary_indicator"](
            ns["encode_supplementary_responses"](response)
        ))
        self.assertTrue(0 <= result["indicator"] <= 100)

    def test_chat_history_isolated_with_mock_model(self):
        # The fake objects exercise the original chatbot function without
        # downloading Qwen. They verify that the bridge calls it and that
        # browser sessions never share the original global history list.
        class Inputs(dict):
            def to(self, device):
                return self

        class Tokenizer:
            eos_token_id = 0
            def apply_chat_template(self, messages, **kwargs):
                return messages[-1]["content"]
            def __call__(self, prompt, **kwargs):
                return Inputs(input_ids=np.array([[1, 2]]))
            def decode(self, response, **kwargs):
                return "Mock response"

        class Model:
            device = "cpu"
            def generate(self, **kwargs):
                return np.array([[1, 2, 3]])

        shared = {
            "tokenizer": Tokenizer(), "model": Model(),
            "torch": SimpleNamespace(no_grad=contextlib.nullcontext),
        }
        first, second = chat_session(shared), chat_session(shared)
        self.assertEqual(first["sahaara_chat"]("First session"), "Mock response")
        self.assertEqual(len(first["conversation_history"]), 2)
        self.assertEqual(second["conversation_history"], [])
        second["sahaara_chat"]("Second session")
        self.assertEqual(first["conversation_history"][0]["content"], "First session")
        self.assertEqual(second["conversation_history"][0]["content"], "Second session")


if __name__ == "__main__":
    unittest.main()
