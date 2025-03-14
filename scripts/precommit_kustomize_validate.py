#!/usr/bin/env python3

import os
import subprocess
import sys
from typing import List

import yaml  # Requires PyYAML

# ------------------------------------------------------
# Define which groups are "standard" vs. CRD:
# ------------------------------------------------------
STANDARD_GROUPS = {
    "",  # 'core' resources like 'v1'
    "apps",
    "batch",
    "extensions",
    "networking.k8s.io",
    "autoscaling",
    "policy",
    "rbac.authorization.k8s.io",
    "storage.k8s.io",
    # Add others as needed...
}

# Kubernetes version to pin when validating standard resources
K8S_VERSION = "1.31.0"


def is_standard_resource(api_version: str) -> bool:
    """
    Decide if the given apiVersion is "standard" (i.e., should fail if missing a schema).
    For 'core' resources, apiVersion is often 'v1', so group is ''.
    Otherwise parse "group/version" and see if group is in STANDARD_GROUPS.
    """
    # Example: "apps/v1" -> group="apps"; version="v1"
    #          "v1"      -> group="";     version="v1"
    if "/" in api_version:
        group, _ = api_version.split("/", 1)
    else:
        group = ""  # core group if no slash
    return group in STANDARD_GROUPS


def main(filenames: List[str]) -> int:
    directories_to_check = set()

    # 1. Collect directories with a kustomization.yaml
    for file_path in filenames:
        dir_path = os.path.dirname(os.path.abspath(file_path))
        if os.path.isfile(os.path.join(dir_path, "kustomization.yaml")):
            directories_to_check.add(dir_path)

    for d in sorted(directories_to_check):
        print(f"[pre-commit] Running kustomize build + partial Kubeconform in: {d}")

        # 2. Kustomize build
        try:
            rendered_str = subprocess.check_output(
                ["kustomize", "build", "--enable-helm", "."], cwd=d, text=True
            )
        except subprocess.CalledProcessError as e:
            print(f"[pre-commit] ERROR: kustomize build failed in {d}")
            return e.returncode

        # 3. Split the rendered YAML docs into standard vs custom
        standard_docs = []
        custom_docs = []
        for doc in yaml.safe_load_all(rendered_str):
            if not doc or not isinstance(doc, dict):
                continue  # skip empty or invalid docs
            api_version = str(doc.get("apiVersion", ""))
            if is_standard_resource(api_version):
                standard_docs.append(doc)
            else:
                custom_docs.append(doc)

        # 4a. Validate standard resources strictly (fail if missing schema)
        if standard_docs:
            standard_yaml = "---\n".join(
                yaml.dump(doc, sort_keys=True) for doc in standard_docs
            )
            kubeconform_cmd = [
                "kubeconform",
                "--strict",
                "--kubernetes-version",
                K8S_VERSION,
                "--schema-location",
                "default",
            ]
            try:
                subprocess.run(
                    kubeconform_cmd, input=standard_yaml, text=True, check=True, cwd=d
                )
            except subprocess.CalledProcessError as e:
                print(
                    f"[pre-commit] ERROR: Kubeconform failed on standard resources in {d}"
                )
                return e.returncode

        # 4b. Validate custom resources ignoring missing schemas
        #     (if you'd prefer not to check them at all, skip this step entirely)
        if custom_docs:
            custom_yaml = "---\n".join(
                yaml.dump(doc, sort_keys=True) for doc in custom_docs
            )
            kubeconform_cmd = [
                "kubeconform",
                "--strict",
                "--ignore-missing-schemas",
                "--kubernetes-version",
                K8S_VERSION,
                "--schema-location",
                "default",
            ]
            try:
                subprocess.run(
                    kubeconform_cmd, input=custom_yaml, text=True, check=True, cwd=d
                )
            except subprocess.CalledProcessError as e:
                # If you want CRDs never to fail, you can remove return code here
                print(
                    f"[pre-commit] ERROR: Kubeconform failed on custom resources in {d}"
                )
                return e.returncode

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
