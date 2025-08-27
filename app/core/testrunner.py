from __future__ import annotations
import subprocess

class TestRunner:
    def run_tests(self) -> bool:
        try:
            subprocess.check_call(["pytest", "-q"])  # return code 0 = success
            return True
        except subprocess.CalledProcessError:
            return False
