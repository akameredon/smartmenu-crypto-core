import unittest
from smartmenu_security import DeviceRegistry, MenuSafetyGate, SecurityError


class Clock:
    def __init__(self): self.now = 100.0
    def __call__(self): return self.now
    def advance(self, n): self.now += n


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.hub = DeviceRegistry(self.clock)
        self.hub.register("SM-0001", "REST-OW-01", b"k" * 32)

    def test_restaurant_binding_and_nonce_replay(self):
        proof = self.hub.authentication_proof("SM-0001", "REST-OW-01", "nonce-1")
        self.assertTrue(self.hub.authenticate("SM-0001", "REST-OW-01", "nonce-1", proof))
        with self.assertRaises(SecurityError):
            self.hub.authenticate("SM-0001", "REST-OW-01", "nonce-1", proof)
        with self.assertRaises(SecurityError):
            self.hub.authenticate("SM-0001", "OTHER", "nonce-2", proof)

    def test_order_integrity_counter_and_duplicate_id(self):
        payload = {"table": "T08", "items": [{"sku": "JOLLOF", "qty": 2}]}
        packet = self.hub.sign_order_for_test("SM-0001", 1, "ORD-001", payload)
        self.assertTrue(self.hub.accept_order(packet)["accepted"])
        with self.assertRaises(SecurityError): self.hub.accept_order(packet)
        stale = self.hub.sign_order_for_test("SM-0001", 1, "ORD-002", payload)
        with self.assertRaises(SecurityError): self.hub.accept_order(stale)

    def test_tampered_payload_rejected(self):
        packet = self.hub.sign_order_for_test("SM-0001", 1, "ORD-001", {"table": "T1"})
        packet["payload"]["table"] = "T2"
        with self.assertRaises(SecurityError): self.hub.accept_order(packet)

    def test_tamper_owner_clear_and_revocation(self):
        self.hub.report_tamper("SM-0001")
        with self.assertRaises(SecurityError):
            self.hub.clear_tamper("SM-0001", owner_authorized=False)
        self.hub.clear_tamper("SM-0001", owner_authorized=True)
        self.hub.revoke("SM-0001")
        with self.assertRaises(SecurityError):
            self.hub.authenticate("SM-0001", "REST-OW-01", "nonce-3", "bad")


class GateTests(unittest.TestCase):
    def test_missing_and_expired_hub_heartbeat(self):
        clock = Clock()
        gate = MenuSafetyGate(10, clock)
        self.assertFalse(gate.can_order())
        gate.authenticated_heartbeat()
        self.assertTrue(gate.can_order())
        clock.advance(11)
        self.assertEqual(gate.state(), "hub_unavailable")

    def test_tamper_and_revocation_lock(self):
        gate = MenuSafetyGate()
        gate.authenticated_heartbeat()
        gate.report_tamper()
        self.assertEqual(gate.state(), "tamper_locked")
        gate.revoke()
        self.assertEqual(gate.state(), "revoked")


if __name__ == "__main__":
    unittest.main()
