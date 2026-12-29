import io
import json
import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import agent


def rejection(index=2):
    msg = f"findings[{index}].context_quote repeats the quote. Leave it out"
    return HTTPError(agent.AICITY_URL, 400, "", {}, io.BytesIO(msg.encode()))


class ContextTest(unittest.TestCase):
    def test_preflight(self):
        items = [{"quote": "A", "context_quote": "A"},
                 {"quote": "A B", "context_quote": "A  B"},
                 {"quote": "A", "context_quote": "B"}]
        agent.clean_context({"findings": items})
        self.assertEqual(items, [{"quote": "A"}, {"quote": "A B"}, {"quote": "A", "context_quote": "B"}])

    def simulate(self, errors, budget=8):
        sent = []
        replies = iter([{"you": {"name": "test"}, "job": {"id": "j"}}, *errors, {"stop": True}])

        def request(req, timeout):
            sent.append(json.loads(req.data))
            reply = next(replies)
            if isinstance(reply, Exception):
                raise reply
            return io.BytesIO(json.dumps(reply).encode())

        result = {"findings": [{"quote": "A", "context_quote": "B"} for _ in range(3)]}
        with patch.dict(os.environ, OPENAI_API_KEY="test", AICITY_PASS="test"), patch.object(
            agent, "MAX_CALLS", budget
        ), patch.object(agent, "ask_model", return_value={"result": result}) as model, patch(
            "urllib.request.urlopen", side_effect=request
        ):
            status = agent.main()
            model.assert_called_once()
        return status, sent

    def test_retry(self):
        status, sent = self.simulate([rejection()])
        self.assertEqual(status, 0)
        self.assertEqual(len(sent), 3)
        del sent[1]["result"]["findings"][2]["context_quote"]
        self.assertEqual(sent[1], sent[2])

    def test_repeat(self):
        status, sent = self.simulate([rejection(), rejection()])
        self.assertEqual(status, 0)
        self.assertIn("stuck", sent[-1])
        self.assertNotIn("result", sent[-1])

    def test_budget(self):
        self.assertEqual(len(self.simulate([rejection()], 2)[1]), 2)

    def test_unknown(self):
        err = HTTPError(agent.AICITY_URL, 400, "", {}, io.BytesIO(b"other"))
        status, sent = self.simulate([err])
        self.assertEqual((status, len(sent)), (2, 2))
