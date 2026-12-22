"""Offline ToF report regression tests. No GUI, serial port or motor commands."""
import ast
from datetime import datetime
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

SOURCE = Path(__file__).with_name("argos_control_panel.py")
tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"))
report_function = next(node for node in ast.walk(tree)
                       if isinstance(node, ast.FunctionDef) and node.name == "_build_system_report")
namespace = {"re": re}
exec(compile(ast.Module(body=[report_function], type_ignores=[]), str(SOURCE), "exec"), namespace)


def reply(side, status="OK", measurement="OK 123 mm", address=None):
    address = address or ("0x30" if side == "LEFT" else "0x31")
    return f"TOF {side} | ADDR {address} | STATUS:{status} | RANGE:{measurement} | INT:0"


def build_report(lines):
    state = SimpleNamespace(
        system_test_lines=lines, system_test_started_at=datetime(2026, 12, 7),
        connection_label="offline", motor_state={"safe": "STOP"},
    )
    for name in ("last_i2c_var", "mpu_var", "tof_left_var", "tof_right_var",
                 "accel_var", "gyro_var", "tilt_var", "tof_left_distance_var",
                 "tof_right_distance_var", "left_motor_var", "right_motor_var"):
        # Deliberately healthy, stale UI. Only direct replies may authorize PASS.
        setattr(state, name, SimpleNamespace(get=lambda: "OK 999 mm"))
    return namespace["_build_system_report"](state, datetime(2026, 12, 7, 1), 0, 0)


class TofReportTests(unittest.TestCase):
    def check_report(self, lines, left, right):
        report = build_report(lines)
        for side, expected in (("Left", left), ("Right", right)):
            row = next(line for line in report.splitlines() if line.startswith(f"- ToF {side}:"))
            self.assertTrue(row.startswith(f"- ToF {side}: {expected} ("), row)
        return report

    def test_both_healthy(self):
        report = self.check_report([reply("LEFT"), reply("RIGHT", measurement="OK 456 mm")],
                                   "PASS", "PASS")
        self.assertIn("Valid range 123 mm", report)
        self.assertIn("Valid range 456 mm", report)

    def test_each_side_independently_missing(self):
        for missing in ("LEFT", "RIGHT"):
            with self.subTest(missing=missing):
                report = self.check_report(
                    [reply(side, status="YOK" if side == missing else "OK")
                     for side in ("LEFT", "RIGHT")],
                    "CHECK" if missing == "LEFT" else "PASS",
                    "CHECK" if missing == "RIGHT" else "PASS")
                self.assertIn("Sensor STATUS:OK not confirmed", report)

    def test_both_missing_yok_int_zero(self):
        self.check_report(["TOF LEFT | ADDR 0x30 | STATUS:YOK | INT:0",
                           "TOF RIGHT | ADDR 0x31 | STATUS:YOK | INT:0"], "CHECK", "CHECK")

    def test_no_reply_stale_ui_or_i2c_address_does_not_pass(self):
        report = self.check_report(
            ["ToF assign | LEFT 0x30:OK | RIGHT 0x31:OK",
             "TOF RANGE | LEFT:OK 888 mm | RIGHT:OK 777 mm"], "CHECK", "CHECK")
        self.assertIn("No direct TOF LEFT reply in this test run", report)
        self.assertIn("No direct TOF RIGHT reply in this test run", report)

    def test_one_side_unanswered(self):
        self.check_report([reply("LEFT")], "PASS", "CHECK")
        self.check_report([reply("RIGHT")], "CHECK", "PASS")

    def test_last_direct_reply_overrides_earlier_success(self):
        for side in ("LEFT", "RIGHT"):
            with self.subTest(side=side):
                lines = [reply("LEFT"), reply("RIGHT"),
                         f"TOF {side} | ADDR {'0x30' if side == 'LEFT' else '0x31'} | STATUS:YOK | INT:0"]
                self.check_report(lines, "CHECK" if side == "LEFT" else "PASS",
                                  "CHECK" if side == "RIGHT" else "PASS")
        self.check_report([reply("LEFT"), reply("RIGHT"), reply("LEFT", measurement="YOK 0 mm")],
                          "CHECK", "PASS")

    def test_invalid_or_missing_measurement_and_exact_status(self):
        invalid = [
            reply("LEFT", measurement="OK 0 mm"),
            reply("LEFT", measurement="OK -5 mm"),
            reply("LEFT", measurement="YOK 5 mm"),
            reply("LEFT", measurement="OK abc mm"),
            reply("LEFT", measurement="OK 5 cm"),
            reply("LEFT", status="YOK"),
            reply("LEFT", status="OKAY"),
            "TOF LEFT | ADDR 0x30 | STATUS:OK | INT:0",
            "TOF LEFT | ADDR 0x30 | RANGE:OK 123 mm | INT:0",
            reply("LEFT", address="0x31"),
        ]
        for line in invalid:
            with self.subTest(line=line):
                self.check_report([reply("LEFT"), reply("RIGHT"), line], "CHECK", "PASS")

    def test_multiple_lines_in_one_record_still_use_last_response(self):
        self.check_report([reply("LEFT")+"\n"+reply("RIGHT")+"\n"+
                           "TOF LEFT | ADDR 0x30 | STATUS:YOK | INT:0"],
                          "CHECK", "PASS")


if __name__ == "__main__":
    unittest.main()
