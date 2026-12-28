import unittest
from interview_lab.engine import Event, await_reply, score_endpoint, validate_evidence, cases, benchmark

class EndpointTests(unittest.TestCase):
    def test_fixed_interrupts_long_pause(self):
        e=[Event(0,100,"I think"),Event(700,900,"the answer is five.")]
        self.assertEqual(await_reply(e,"fixed"),550)
        self.assertEqual(score_endpoint(550,900)["premature"],True)
    def test_context_waits_for_unfinished_clause(self):
        e=[Event(0,100,"I think"),Event(700,900,"the answer is five.")]
        self.assertEqual(await_reply(e,"adaptive"),1250)
    def test_end_cue_fast_response(self):
        self.assertEqual(await_reply([Event(0,300,"That's my answer.")],"adaptive"),650)
    def test_no_events(self):
        self.assertIsNone(await_reply([],"fixed"))
    def test_invalid_timing(self):
        with self.assertRaises(ValueError):
            await_reply([Event(100,50,"bad")],"adaptive")
    def test_overlap(self):
        with self.assertRaises(ValueError):
            await_reply([Event(0,100,"a"),Event(90,110,"b")],"fixed")
    def test_stalled_endpoint(self):
        self.assertTrue(score_endpoint(2500,1000)["missed_deadline"])
    def test_no_negative_delay(self):
        self.assertIsNone(score_endpoint(100,200)["latency_ms"])
    def test_evidence_exact_case_insensitive(self):
        self.assertTrue(validate_evidence("I used a HASH MAP.","hash map"))
    def test_fake_evidence(self):
        self.assertFalse(validate_evidence("I used a hash map.","binary tree"))
    def test_empty_evidence(self):
        self.assertFalse(validate_evidence("answer"," "))
    def test_corpus(self):
        data=cases()
        self.assertGreaterEqual(len(data),100)
        self.assertEqual(len({c["id"] for c in data}),len(data))
    def test_benchmark(self):
        report=benchmark()
        self.assertEqual(report["kind"],"synthetic_simulation")
        self.assertEqual(report["fixed"]["n"],report["adaptive"]["n"])
        self.assertGreater(report["fixed"]["premature"],report["adaptive"]["premature"])
        self.assertGreater(report["adaptive"]["premature"],0)

class AuditTests(unittest.TestCase):
    def test_example_discloses_synthetic_origin(self):
        import json
        from pathlib import Path
        from interview_lab.__main__ import audit_file
        data=json.loads(Path("docs/example-interview-trace.json").read_text())
        result=audit_file(data)
        self.assertEqual(result["trace_kind"],"synthetic_example")
        self.assertEqual(result["endpoint"]["latency_ms"],300)
        self.assertEqual([q["literal_match"] for q in result["evidence"]],[True,False])
    def test_benchmark_matches_checked_in_report(self):
        import json
        from pathlib import Path
        self.assertEqual(benchmark(),json.loads(Path("reports/interview-lab-simulation.json").read_text()))
    def test_unlabelled_import_not_claimed_verified(self):
        from interview_lab.__main__ import audit_file
        result=audit_file({"transcript":"test","true_end_ms":100,"reply_ms":200,"quotes":[]})
        self.assertEqual(result["trace_kind"],"user_supplied_unverified")
    def test_invalid_quotes(self):
        from interview_lab.__main__ import audit_file
        with self.assertRaises(ValueError):
            audit_file({"transcript":"test","true_end_ms":100,"reply_ms":200,"quotes":42})
