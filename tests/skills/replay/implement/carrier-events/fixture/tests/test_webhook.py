import unittest

from orders import notify, store, webhook


class WebhookTest(unittest.TestCase):
    def setUp(self):
        store.orders.clear()
        store.refunds.clear()
        store.claims.clear()
        notify.sent.clear()
        store.save({"id": "o1", "status": "paid", "email": "ada@example.com", "total": 40.0,
                    "promised": "2027-01-10"})

    def test_shipped(self):
        webhook.handle({"event": "shipped", "order_id": "o1", "tracking": "ZX9"})
        self.assertEqual(store.get("o1")["status"], "shipped")
        self.assertEqual(store.get("o1")["tracking"], "ZX9")
        self.assertEqual(len(notify.sent), 1)

    def test_delivered(self):
        webhook.handle({"event": "shipped", "order_id": "o1", "tracking": "ZX9"})
        webhook.handle({"event": "delivered", "order_id": "o1", "at": "2027-01-09T10:00:00Z"})
        self.assertEqual(store.get("o1")["status"], "delivered")
        self.assertEqual(len(notify.sent), 2)

    def test_delivered_before_shipped_changes_nothing(self):
        webhook.handle({"event": "delivered", "order_id": "o1", "at": "2027-01-09T10:00:00Z"})
        self.assertEqual(store.get("o1")["status"], "paid")


if __name__ == "__main__":
    unittest.main()
