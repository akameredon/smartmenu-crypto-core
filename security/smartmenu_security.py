"""SmartMenu hub-bound device security reference core (stdlib only).

Reference model, not production firmware. Production devices need per-device
keys in a secure elements, signed firmware and durable atomic hub storage.
"""
from dataclasses import dataclass
import hashlib
import hmac
import json
import time


class SecurityError(ValueError):
    pass


@dataclass
class Device:
    device_id: str
    restaurant_id: str
    secret: bytes
    revoked: bool = False
    tamper_latched: bool = False
    last_counter: int = 0
    last_seen: float | None = None


class DeviceRegistry:
    def __init__(self, clock=time.monotonic):
        self.devices = {}
        self.challenges = set()
        self.orders = set()
        self.clock = clock

    def register(self, device_id, restaurant_id, secret):
        if not device_id or not restaurant_id or not isinstance(secret, bytes) or len(secret) < 32:
            raise ValueError("IDs required; device secret must be at least 256 bits")
        if device_id in self.devices:
            raise ValueError("Device ID already registered")
        self.devices[device_id] = Device(device_id, restaurant_id, secret)

    def _get(self, device_id):
        try:
            return self.devices[device_id]
        except KeyError as exc:
            raise SecurityError("Unknown device") from exc

    def revoke(self, device_id):
        self._get(device_id).revoked = True

    def report_tamper(self, device_id):
        self._get(device_id).tamper_latched = True

    def clear_tamper(self, device_id, owner_authorized=False):
        d = self._get(device_id)
        if not owner_authorized or d.revoked:
            raise SecurityError("Owner authorisation required; revoked devices remain revoked")
        d.tamper_latched = False

    def authentication_proof(self, device_id, restaurant_id, challenge):
        d = self._get(device_id)
        msg = f"SMARTMENU-AUTH-V1|{restaurant_id}|{device_id}|{challenge}".encode()
        return hmac.new(d.secret, msg, hashlib.sha256).hexdigest()

    def authenticate(self, device_id, restaurant_id, challenge, proof):
        d = self._get(device_id)
        if d.revoked or d.tamper_latched:
            raise SecurityError("Device revoked or tamper-locked")
        if restaurant_id != d.restaurant_id:
            raise SecurityError("Wrong restaurant")
        key = (device_id, challenge)
        if not challenge or key in self.challenges:
            raise SecurityError("Missing or replayed challenge")
        expected = self.authentication_proof(device_id, restaurant_id, challenge)
        if not isinstance(proof, str) or not hmac.compare_digest(expected, proof):
            raise SecurityError("Authentication failed")
        self.challenges.add(key)
        d.last_seen = self.clock()
        return True

    @staticmethod
    def _message(device_id, restaurant_id, counter, order_id, payload):
        envelope = {"version": 1, "device_id": device_id, "restaurant_id": restaurant_id,
                    "counter": counter, "order_id": order_id,
                    "payload": json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                          ensure_ascii=False)}
        return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode()

    def sign_order_for_test(self, device_id, counter, order_id, payload):
        """Test helper only. Production firmware signs internally; never exports its key."""
        d = self._get(device_id)
        msg = self._message(device_id, d.restaurant_id, counter, order_id, payload)
        sig = hmac.new(d.secret, msg, hashlib.sha256).hexdigest()
        return {"device_id": device_id, "restaurant_id": d.restaurant_id,
                "counter": counter, "order_id": order_id, "payload": payload, "signature": sig}

    def accept_order(self, packet):
        fields = {"device_id", "restaurant_id", "counter", "order_id", "payload", "signature"}
        if not isinstance(packet, dict) or set(packet) != fields:
            raise SecurityError("Malformed order packet")
        d = self._get(packet["device_id"])
        if d.revoked or d.tamper_latched:
            raise SecurityError("Device revoked or tamper-locked")
        if packet["restaurant_id"] != d.restaurant_id:
            raise SecurityError("Wrong restaurant")
        counter, order_id, payload = packet["counter"], packet["order_id"], packet["payload"]
        if not isinstance(counter, int) or isinstance(counter, bool) or counter <= d.last_counter:
            raise SecurityError("Stale or replayed counter")
        if not isinstance(order_id, str) or not order_id or not isinstance(payload, dict):
            raise SecurityError("Invalid order ID or payload")
        msg = self._message(d.device_id, d.restaurant_id, counter, order_id, payload)
        expected = hmac.new(d.secret, msg, hashlib.sha256).hexdigest()
        sig = packet["signature"]
        if not isinstance(sig, str) or not hmac.compare_digest(expected, sig):
            raise SecurityError("Invalid order signature")
        order_key = (d.device_id, order_id)
        if order_key in self.orders:
            raise SecurityError("Duplicate order ID")
        # Production: atomically persist order, counter and deduplication key before ACK.
        d.last_counter = counter
        d.last_seen = self.clock()
        self.orders.add(order_key)
        return {"accepted": True, "device_id": d.device_id,
                "order_id": order_id, "counter": counter}

    def status(self, device_id):
        d = self._get(device_id)
        state = "revoked" if d.revoked else "tamper_locked" if d.tamper_latched else "registered"
        return {"device_id": d.device_id, "restaurant_id": d.restaurant_id,
                "status": state, "last_counter": d.last_counter, "last_seen": d.last_seen}


class MenuSafetyGate:
    """Menu-side fail-closed gate; only authenticated hub heartbeats count."""
    def __init__(self, timeout_seconds=30, clock=time.monotonic):
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self.timeout = timeout_seconds
        self.clock = clock
        self.last_heartbeat = None
        self.tamper = False
        self.revoked = False

    def authenticated_heartbeat(self):
        self.last_heartbeat = self.clock()

    def report_tamper(self):
        self.tamper = True

    def revoke(self):
        self.revoked = True

    def can_order(self):
        return (not self.revoked and not self.tamper and self.last_heartbeat is not None
                and self.clock() - self.last_heartbeat <= self.timeout)

    def state(self):
        if self.revoked:
            return "revoked"
        if self.tamper:
            return "tamper_locked"
        return "authorised" if self.can_order() else "hub_unavailable"
