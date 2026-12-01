import asyncio
import tempfile
import unittest
from pathlib import Path

import aiosqlite
import db


class DailySessionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.original_path = db.DB_PATH
        db.DB_PATH = str(Path(self.directory.name) / "test.db")
        await db.init()
        await db.learn_word(1, "one", "один")
        await db.learn_word(1, "two", "два")

    async def asyncTearDown(self):
        db.DB_PATH = self.original_path
        self.directory.cleanup()

    async def test_rounds_and_daily_limit(self):
        seen = []
        for index in range(30):
            session = await db.daily_session(1)
            self.assertEqual(session["reviewed"], index)
            word_id = session["card"]["id"]
            seen.append(word_id)
            self.assertTrue(await db.daily_review(1, word_id, 4))
        for start in range(0, 30, 2):
            self.assertEqual(len(set(seen[start:start + 2])), 2)
        session = await db.daily_session(1)
        self.assertEqual(session["reviewed"], 30)
        self.assertIsNone(session["card"])
        self.assertFalse(await db.daily_review(1, seen[0], 4))
        async with aiosqlite.connect(db.DB_PATH) as con:
            boxes = await (await con.execute("SELECT box FROM user_words")).fetchall()
        self.assertEqual(boxes, [(2,), (2,)])

    async def test_deleted_card_keeps_count(self):
        word_id = (await db.daily_session(1))["card"]["id"]
        self.assertTrue(await db.daily_review(1, word_id, 3))
        await db.forget_word(1, word_id)
        session = await db.daily_session(1)
        self.assertEqual(session["reviewed"], 1)
        self.assertNotEqual(session["card"]["id"], word_id)

    async def test_concurrent_answers_cannot_exceed_limit(self):
        word_id = (await db.daily_session(1))["card"]["id"]
        for _ in range(29):
            self.assertTrue(await db.daily_review(1, word_id, 3))
        results = await asyncio.gather(*(db.daily_review(1, word_id, 3) for _ in range(2)))
        self.assertEqual(sum(results), 1)
        self.assertEqual((await db.daily_session(1))["reviewed"], 30)
