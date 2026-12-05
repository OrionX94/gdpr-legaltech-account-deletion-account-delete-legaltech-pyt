import unittest

from src.account_deletion import MatterIntake, delete_account


class RecordingClient:
    def __init__(self):
        self.events = []

    def list_sessions(self, user_id):
        self.events.append(("list", user_id))
        return [{"session_id": "session-a"}, {"session_id": "session-b"}]

    def revoke_session(self, session_id):
        self.events.append(("session", session_id))

    def revoke_key(self, key_id):
        self.events.append(("key", key_id))


class AccountDeletionTest(unittest.TestCase):
    def test_sessions_are_revoked_before_the_account_credential(self):
        client = RecordingClient()
        result = delete_account(client, MatterIntake("u-7", "m-7", "doc-7", "2026-12-01"), "key-7")
        self.assertEqual(result["sessions_revoked"], 2)
        self.assertTrue(result["credential_revoked"])
        self.assertEqual(client.events, [("list", "u-7"), ("session", "session-a"), ("session", "session-b"), ("key", "key-7")])


if __name__ == "__main__":
    unittest.main()

