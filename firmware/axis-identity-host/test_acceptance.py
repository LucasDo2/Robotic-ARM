"""Synthetic observations only. Run with python -B -m unittest -v."""
import unittest
from acceptance import compare, LOCATIONS


def fixture():
    sites = ["base", "shoulder", "elbow", "forearm", "wrist-input-5", "wrist-input-6"]
    rows = []
    for i, site in enumerate(sites, 1):
        driver, motor = ("DM556T_V4.0", "23HS32-4004S") if i == 2 else ("DM320T", "17HE15-1504S")
        row = dict(observed_site=site, label=f"J{i}", compiled_id=i,
                   step_gpio=f"GPIO{2*i+2}", dir_gpio=f"GPIO{2*i+3}",
                   command=f"CMD-{i} C.J10{i}>D.J10{i}>D.J20{i}",
                   driver=f"DRV-{i} {driver}", motor=f"MTR-{i} {motor}",
                   trunk=f"FIELD-{i}-TRUNK F.J10{i}.1>XFIELD-A{i}",
                   link=f"ANGLE-{i} A.J{i}>N{i}.J1")
        row.update(dict.fromkeys(LOCATIONS, site))
        chip = 1 if i <= 3 else 2
        bank, start = [("A", 0), ("A", 3), ("B", 0)][(i-1) % 3]
        for j, role in enumerate(("HOME", "MIN", "MAX")):
            row[role.lower()] = f"SW-A{i}-{role} NC>F.J10{i}.{2+j}>U{chip}.GP{bank}{start+j}"
        rows.append(row)
    return rows


class Identity(unittest.TestCase):
    def setUp(self):
        self.rows = fixture()
        self.a, self.b = self.rows[1:3]

    def swap(self, *keys):
        for key in keys:
            self.a[key], self.b[key] = self.b[key], self.a[key]

    def rejects(self, reason):
        self.assertIn(reason, " | ".join(compare(self.rows)))

    def test_correct_unordered(self):
        self.assertEqual(compare(self.rows[::-1]), [])

    def test_command_swap(self):
        self.swap("step_gpio", "dir_gpio", "command")
        self.rejects("shoulder command")
        self.rejects("elbow step_gpio")

    def test_switch_trunk_swap(self):
        self.swap("trunk", "home", "min", "max")
        for key in ("trunk", "home", "min", "max"):
            self.rejects("shoulder " + key)

    def test_angle_cross(self):
        self.swap("link")
        self.rejects("elbow link")

    def test_duplicate_id(self):
        self.a["compiled_id"] = 3
        self.rejects("duplicate compiled_id")

    def test_correct_id_wrong_mount(self):
        self.swap("node_site")
        self.rejects("shoulder node_site")

    def test_missing(self):
        for key in list(self.a):
            with self.subTest(key=key):
                value = self.a.pop(key)
                self.rejects(key)
                self.a[key] = value
        self.rows.pop()
        self.rejects("missing record")

    def test_common_mode_no_independent_site(self):
        self.swap(*(k for k in self.a if k != "observed_site"))
        self.rejects("shoulder label")
        for row in (self.a, self.b):
            del row["observed_site"]
        self.rejects("unknown observed_site")
        self.rejects("shoulder missing record")

    def test_duplicate_site(self):
        self.rows.append(self.a.copy())
        self.rejects("duplicate site")

    def test_motor_and_contact_locations(self):
        self.swap("motor_site", "min_site")
        self.rejects("elbow motor_site")
        self.rejects("shoulder min_site")

    def test_boolean_is_not_id_one(self):
        self.rows[0]["compiled_id"] = True
        self.rejects("base compiled_id")


if __name__ == "__main__":
    unittest.main()
