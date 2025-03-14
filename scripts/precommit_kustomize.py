#!/usr/bin/env python3
import os
import subprocess
import sys
from typing import List


def main(filenames: List[str]) -> int:
    # Deduplicate directories by collecting them in a set
    directories_to_check = set()

    for file_path in filenames:
        # Convert to absolute path & find its directory
        dir_path = os.path.dirname(os.path.abspath(file_path))
        # Check if there's a kustomization.yaml in that directory
        kustomization_file = os.path.join(dir_path, "kustomization.yaml")
        if os.path.isfile(kustomization_file):
            directories_to_check.add(dir_path)

    for d in sorted(directories_to_check):
        print(f"[pre-commit] Running kustomize build in: {d}")
        try:
            subprocess.run(
                ["kustomize", "build", "--enable-helm", "."], cwd=d, check=True
            )
        except subprocess.CalledProcessError as e:
            print(f"[pre-commit] ERROR: kustomize build failed in {d}")
            return e.returncode  # Non-zero return blocks the commit

    return 0  # Zero means success


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
