"""Controlled task history; no production analytics, AI or network."""
import sqlite3
import unittest

from src.fable_realm.infrastructure import eidos_model_advice as advice


class ModelAdviceTest(unittest.TestCase):
    def test_scoped_history_and_mixed_labels(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE analytics_tasks(workspace_id,task_id,started_at);
            CREATE TABLE analytics_invocations(workspace_id,task_id,provider,source,model);
            CREATE TABLE analytics_events(workspace_id,task_id,source,kind);
        """)
        db.executemany("INSERT INTO analytics_tasks VALUES(?,?,?)", [
            ("a","one","2026-12-10T12:00:00"), ("a","mixed","2026-12-11T12:00:00"),
            ("a","unknown","2026-12-11T12:00:00"), ("a","open","2026-12-11T12:00:00"),
            ("b","one","2026-12-10T12:00:00"), ("a","old","2026-10-10T12:00:00"),
        ])
        for project, task, model in [
            ("a","one","instant"), ("a","one","instant"),
            ("a","mixed","instant"), ("a","mixed","thinking"),
            ("a","unknown",None), ("a","open","instant"), ("b","one","thinking"),
            ("a","old","thinking"),
        ]:
            db.execute("INSERT INTO analytics_invocations VALUES(?,?,?,?,?)",
                       (project,task,"chatgpt","chrome-chatgpt",model))
        for project, task, kind in [
            ("a","one","build_passed"), ("a","one","build_passed"),
            ("a","one","preview_rejected"), ("a","one","supplement_prepared"),
            ("b","one","build_passed"), ("a","mixed","build_passed"),
            ("a","open","preview_passed"),
        ]:
            db.execute("INSERT INTO analytics_events VALUES(?,?,?,?)",
                       (project,task,"chrome-chatgpt",kind))
        rows, excluded = advice.summarize(db,"a",("2026-12-01T00:00:00","2027-01-01T00:00:00"))
        self.assertEqual(excluded,2)
        self.assertEqual(rows,{"instant":{"tasks":2,"build_tasks":1,"passed":1,"clean":0,
                                         "replies":3,"supplements":1,"rejections":1}})

    def test_no_history_never_claims_winner(self):
        self.assertEqual(advice.recommend(advice.SCOPES[0],{})[0],"Instant")
        self.assertEqual(advice.recommend(advice.SCOPES[1],{})[0],"Thinking")
        self.assertIn("Not enough",advice.recommend(advice.SCOPES[0],{})[1])

    def test_history_can_change_recommendation(self):
        results = {"instant":{"build_tasks":10,"clean":5},
                   "thinking":{"build_tasks":10,"clean":9}}
        self.assertEqual(advice.recommend(advice.SCOPES[0],results)[0],"Thinking")
        results["thinking"]["build_tasks"] = 9
        self.assertEqual(advice.recommend(advice.SCOPES[0],results)[0],"Instant")


if __name__ == "__main__":
    unittest.main()
