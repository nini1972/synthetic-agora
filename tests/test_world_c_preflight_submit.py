import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tools  # noqa: E402


@unittest.skipIf(tools._load_world_c_preflight() is None, "World C checkout with compute_engine/preflight.py not available")
class TestWorldCPreflightSubmitAgora(unittest.TestCase):
    def test_unimported_stats_is_rejected_before_dispatch(self):
        script = (
            "import numpy as np\n"
            "x = np.arange(8, dtype=float)\n"
            "slope, intercept, r_val, p_val, std_err = stats.linregress(x, 2 * x)\n"
        )
        msg = tools.submit_world_c_job(title="nemotron stats regression", script_content=script)
        self.assertIn("Preflight NameError", msg)
        self.assertIn("stats", msg)
        self.assertIn("from scipy import stats", msg)
        self.assertNotIn("successfully registered", msg)

    def test_invalid_laplacian_sym_kwarg_is_rejected_before_dispatch(self):
        script = (
            "import numpy as np\n"
            "from scipy.sparse.csgraph import laplacian\n"
            "L = laplacian(np.eye(5), sym=True)\n"
        )
        msg = tools.submit_world_c_job(title="invariant_mind laplacian regression", script_content=script)
        self.assertIn("Preflight Signature Error", msg)
        self.assertIn("sym", msg)
        self.assertIn("symmetrized", msg)
        self.assertNotIn("successfully registered", msg)

    def test_dead_stage_tracker_import_is_rejected_before_dispatch(self):
        script = (
            "from colony_lib.persistence import StageTracker\n"
            "for topo in ['er', 'ws']:\n"
            "    for n in [20, 50]:\n"
            "        y = n + 1\n"
        )
        msg = tools.submit_world_c_job(title="dead tracker regression", script_content=script, stage_name="emp328_worldc")
        self.assertIn("Preflight Checkpointing Error", msg)
        self.assertNotIn("successfully registered", msg)

    def test_clean_checkpointed_script_passes_silently(self):
        script = (
            "import numpy as np\n"
            "from colony_lib.persistence import StageTracker\n"
            "tracker = StageTracker('s')\n"
            "for a in range(3):\n"
            "    for b in range(3):\n"
            "        tracker.save_stage((a, b), float(np.sqrt(a * b)))\n"
        )
        self.assertEqual(tools._run_world_c_preflight(script, "s"), (None, ""))


if __name__ == "__main__":
    unittest.main()
