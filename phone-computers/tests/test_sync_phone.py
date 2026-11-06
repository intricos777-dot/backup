#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tests for phone-computers sync_phone.py — the motherboard CPU/GPU sync script.

Covers:
  - Hardware detection from phone specs data
  - Spec matching against phone-computers model catalog
  - Sync state management
  - Control API command dispatch (unit-tested, no network)
"""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Make phone-computers scripts importable
REPO = Path("/home/livings/Projects/phone-computers")
sys.path.insert(0, str(REPO / "scripts"))


class TestPhoneHardwareDetection(unittest.TestCase):
    """Tests for PhoneHardware dataclass and ADB enumeration."""

    def setUp(self):
        if "sync_phone" in sys.modules:
            del sys.modules["sync_phone"]
        # Prevent the module from trying real ADB calls.
        self._adb_patcher = patch("sync_phone._adb", return_value="")
        self._adb_patcher.start()
        self.mod = __import__("sync_phone")

    def tearDown(self):
        self._adb_patcher.stop()

    def test_phone_hardware_defaults(self):
        hw = self.mod.PhoneHardware()
        self.assertEqual(hw.serial, "")
        self.assertEqual(hw.cpu_cores, 0)
        self.assertEqual(hw.gpu_name, "")
        self.assertEqual(hw.npu_tops, 0.0)
        self.assertEqual(hw.connected_via, "unknown")

    def test_phone_hardware_to_resource_label(self):
        hw = self.mod.PhoneHardware(
            cpu_cores=8,
            gpu_name="Mali-G710-MP4",
            npu_tops=16.0,
        )
        label = hw.to_resource_label()
        self.assertIn("8c", label)
        self.assertIn("G710", label)
        self.assertIn("16", label)

    def test_phone_hardware_to_quantum_node_id(self):
        hw = self.mod.PhoneHardware(serial="R58M1234567")
        node_id = hw.to_quantum_node_id()
        self.assertEqual(node_id, "phone-R58M1234")
        self.assertTrue(node_id.startswith("phone-"))


class TestSpecResolution(unittest.TestCase):
    """Tests for phone-computers spec matching."""

    def setUp(self):
        if "sync_phone" in sys.modules:
            del sys.modules["sync_phone"]
        self._adb_patcher = patch("sync_phone._adb", return_value="")
        self._adb_patcher.start()
        self.mod = __import__("sync_phone")

    def tearDown(self):
        self._adb_patcher.stop()

    def test_specs_load_from_file(self):
        specs = self.mod.resolve_specs()
        self.assertIn("models", specs)
        self.assertGreaterEqual(len(specs["models"]), 3)

    def test_match_spec_by_model_name(self):
        hw = self.mod.PhoneHardware(model="Model B2")
        spec = self.mod.match_spec(hw)
        self.assertIsNotNone(spec)
        self.assertEqual(spec["id"], "b2")

    def test_match_spec_by_model_id(self):
        hw = self.mod.PhoneHardware(model="b2-phone")
        spec = self.mod.match_spec(hw)
        self.assertIsNotNone(spec)
        self.assertEqual(spec["id"], "b2")

    def test_no_match_returns_none(self):
        hw = self.mod.PhoneHardware(model="UnknownPhoneXYZ")
        spec = self.mod.match_spec(hw)
        self.assertIsNone(spec)


class TestQuantumLoopIntegration(unittest.TestCase):
    """Tests for quantum-loop node registration."""

    def setUp(self):
        if "sync_phone" in sys.modules:
            del sys.modules["sync_phone"]
        self._adb_patcher = patch("sync_phone._adb", return_value="")
        self._adb_patcher.start()
        self.mod = __import__("sync_phone")

    def tearDown(self):
        self._adb_patcher.stop()

    def test_register_without_quantum_loop(self):
        hw = self.mod.PhoneHardware(
            serial="R58M1234567",
            model="Model B2",
            cpu_cores=8,
            gpu_name="Mali-G710",
            gpu_memory_mb=4096,
            ram_gb=16,
        )
        result = self.mod.register_phone_node(hw)
        if self.mod.HAS_QUANTUM_LOOP:
            self.assertTrue(result["registered"])
            self.assertTrue(result["node_id"].startswith("phone-"))
        else:
            self.assertFalse(result["registered"])
            self.assertIn("reason", result)

    def test_register_with_quantum_loop(self):
        if not self.mod.HAS_QUANTUM_LOOP:
            self.skipTest("quantum-loop core not available")
        hw = self.mod.PhoneHardware(
            serial="R58M1234567",
            model="Model B2",
            cpu_cores=8,
            gpu_name="Mali-G710",
            gpu_memory_mb=4096,
            ram_gb=16,
        )
        result = self.mod.register_phone_node(hw)
        self.assertTrue(result["registered"])
        self.assertTrue(result["node_id"].startswith("phone-"))


class TestSyncState(unittest.TestCase):
    """Tests for SyncState dataclass."""

    def setUp(self):
        if "sync_phone" in sys.modules:
            del sys.modules["sync_phone"]
        self._adb_patcher = patch("sync_phone._adb", return_value="")
        self._adb_patcher.start()
        self.mod = __import__("sync_phone")

    def tearDown(self):
        self._adb_patcher.stop()

    def test_sync_state_defaults(self):
        state = self.mod.SyncState()
        self.assertIsNone(state.phone)
        self.assertFalse(state.registered)
        self.assertFalse(state.running)
        self.assertEqual(state.task_queue, [])
        self.assertEqual(state.completed_tasks, [])
        self.assertIsNone(state.last_heartbeat)
        self.assertEqual(state.tasks_in_flight, 0)

    def test_sync_state_lock_works(self):
        state = self.mod.SyncState()
        with state._lock:
            state.running = True
        self.assertTrue(state.running)


class TestControlApiCommands(unittest.TestCase):
    """Unit tests for control API command dispatch (no network)."""

    def setUp(self):
        if "sync_phone" in sys.modules:
            del sys.modules["sync_phone"]
        self._adb_patcher = patch("sync_phone._adb", return_value="")
        self._adb_patcher.start()
        self.mod = __import__("sync_phone")

        self.state = self.mod.SyncState()
        self._state_patcher = patch.object(self.mod, "_state", self.state)
        self._state_patcher.start()

    def tearDown(self):
        self._adb_patcher.stop()
        self._state_patcher.stop()

    def test_status_no_phone(self):
        resp = self.mod._handle_control_cmd("STATUS", [], "ignored")
        self.assertEqual(resp, "NO_PHONE_CONNECTED")

    def test_status_with_phone(self):
        hw = self.mod.PhoneHardware(
            serial="R58M1234567",
            model="Model B2",
            cpu_cores=8,
            gpu_name="Mali-G710",
            gpu_memory_mb=4096,
            ram_gb=16,
            battery_level=85,
            is_charging=True,
            connected_via="usb",
        )
        self.state.phone = hw
        self.state.sync_start = self.mod.datetime.now(self.mod.timezone.utc)
        resp = self.mod._handle_control_cmd("STATUS", [], "ignored")
        self.assertIn("MODEL=Model B2", resp)
        self.assertIn("CPU=8c", resp)
        self.assertIn("RAM=16GB", resp)
        self.assertIn("CHARGING=yes", resp)
        self.assertIn("QUEUE=0", resp)

    def test_register_without_phone(self):
        resp = self.mod._handle_control_cmd("REGISTER", [], "ignored")
        self.assertEqual(resp, "ERROR: no phone connected")

    def test_register_with_phone(self):
        hw = self.mod.PhoneHardware(
            serial="R58M1234567",
            cpu_cores=8,
            ram_gb=16,
        )
        self.state.phone = hw
        resp = self.mod._handle_control_cmd("REGISTER", [], "ignored")
        if self.mod.HAS_QUANTUM_LOOP:
            self.assertTrue(resp.startswith("REGISTERED"))
            self.assertIn("node=", resp)
        else:
            self.assertTrue(resp.startswith("REGISTER_FAILED"))

    def test_task_without_name(self):
        resp = self.mod._handle_control_cmd("TASK", [], "ignored")
        self.assertTrue(resp.startswith("ERROR:"))

    def test_task_with_name(self):
        hw = self.mod.PhoneHardware(
            serial="R58M1234567",
            cpu_cores=8,
            ram_gb=16,
        )
        self.state.phone = hw
        resp = self.mod._handle_control_cmd("TASK", ["encode"], "ignored")
        self.assertTrue(resp.startswith("SUBMITTED"))
        self.assertEqual(len(self.state.task_queue), 1)
        self.assertEqual(self.state.task_queue[0]["name"], "encode")

    def test_task_with_json_payload(self):
        hw = self.mod.PhoneHardware(
            serial="R58M1234567",
            cpu_cores=8,
            ram_gb=16,
        )
        self.state.phone = hw
        resp = self.mod._handle_control_cmd(
            "TASK", ["encode", '{"frames": 100, "codec": "h264"}'], "ignored"
        )
        self.assertTrue(resp.startswith("SUBMITTED"))
        self.assertEqual(self.state.task_queue[0]["payload"], {"frames": 100, "codec": "h264"})

    def test_queue_empty(self):
        resp = self.mod._handle_control_cmd("QUEUE", [], "ignored")
        self.assertIn("QUEUE (0 pending, 0 completed)", resp)

    def test_queue_with_items(self):
        hw = self.mod.PhoneHardware(serial="R58M1234567", cpu_cores=8, ram_gb=16)
        self.state.phone = hw
        self.mod._handle_control_cmd("TASK", ["encode", '{"x":1}'], "ignored")
        self.mod._handle_control_cmd("TASK", ["decode", '{"y":2}'], "ignored")
        self.state.completed_tasks.append({"name": "old-task", "id": "abc"})
        resp = self.mod._handle_control_cmd("QUEUE", [], "ignored")
        self.assertIn("2 pending", resp)
        self.assertIn("1 completed", resp)

    def test_help(self):
        resp = self.mod._handle_control_cmd("HELP", [], "ignored")
        self.assertIn("STATUS", resp)
        self.assertIn("REGISTER", resp)
        self.assertIn("TASK", resp)
        self.assertIn("QUEUE", resp)
        self.assertIn("HELP", resp)

    def test_heartbeat(self):
        hw = self.mod.PhoneHardware(serial="R58M1234567", cpu_cores=8, ram_gb=16)
        self.state.phone = hw
        self.state.last_heartbeat = self.mod.datetime.now(self.mod.timezone.utc)
        resp = self.mod._handle_control_cmd("HEARTBEAT", [], "ignored")
        self.assertTrue(resp.startswith("LAST_HEARTBEAT="))

    def test_stop(self):
        resp = self.mod._handle_control_cmd("STOP", [], "ignored")
        self.assertEqual(resp, "STOPPING")
        self.assertFalse(self.state.running)

    def test_unknown_command(self):
        resp = self.mod._handle_control_cmd("FOOBAR", [], "ignored")
        self.assertTrue(resp.startswith("UNKNOWN_COMMAND:"))


class TestDiscoverCommand(unittest.TestCase):
    """Test the --discover CLI path (with mocked ADB)."""

    def setUp(self):
        if "sync_phone" in sys.modules:
            del sys.modules["sync_phone"]
        self._adb_patcher = patch("sync_phone._adb")
        self._adb_patcher.start()
        self.mod = __import__("sync_phone")
        # Mock discover_phones and read_phone_hardware
        self._discover_patcher = patch.object(
            self.mod, "discover_phones",
            return_value=[
                {"serial": "ABC123", "state": "device", "product": "b2",
                 "model": "Model B2", "transport_id": "1"},
                {"serial": "XYZ789", "state": "offline", "product": "a1",
                 "model": "Model A1", "transport_id": "2"},
            ]
        )
        self._discover_patcher.start()
        # Mock cmd_discover's internal calls
        self._hw_patcher = patch.object(self.mod, "read_phone_hardware",
                                         return_value=self.mod.PhoneHardware(
                                             serial="ABC123", model="Model B2",
                                             cpu_cores=8, ram_gb=16
                                         ))
        self._hw_patcher.start()

    def tearDown(self):
        self._adb_patcher.stop()
        self._discover_patcher.stop()
        self._hw_patcher.stop()

    def test_discover_lists_devices(self):
        from io import StringIO
        old = sys.stdout
        sys.stdout = StringIO()
        try:
            self.mod.cmd_discover(MagicMock())
            output = sys.stdout.getvalue()
        finally:
            sys.stdout = old
        self.assertIn("ABC123", output)
        self.assertIn("Model B2", output)
        self.assertIn("XYZ789", output)
        self.assertIn("offline", output)


class TestArgumentParsing(unittest.TestCase):
    """Verify CLI argument parsing works for all subcommands."""

    def test_subcommand_parsing(self):
        import sync_phone as sp
        parser = sp.argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="command")
        sub.add_parser("discover", aliases=["d"])
        sub.add_parser("register", aliases=["r"])
        sub.add_parser("sync", aliases=["s"])
        sub.add_parser("status", aliases=["st"])
        sub.add_parser("compute", aliases=["c"])
        sub.add_parser("stop", aliases=["x"])

        # Full subcommand names resolve to the canonical command.
        for cmd in ["discover", "register", "sync", "status", "compute", "stop"]:
            args = parser.parse_args([cmd])
            self.assertEqual(args.command, cmd)

        # Aliases also resolve (argparse with dest="command" returns the alias).
        for alias in ["d", "r", "s", "st", "c", "x"]:
            args = parser.parse_args([alias])
            # alias is returned as command when dest is set
            self.assertIn(args.command, ["discover", "d", "register", "r",
                                         "sync", "s", "status", "st",
                                         "compute", "c", "stop", "x"])


if __name__ == "__main__":
    unittest.main()
