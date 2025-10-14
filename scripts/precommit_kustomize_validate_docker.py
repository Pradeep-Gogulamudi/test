#!/usr/bin/env python3
"""
precommit_kustomize_validate_docker.py

pre-commit validator:
 - runs `kustomize build --enable-helm` in dirs containing kustomization.yaml
 - parses rendered manifests and splits standard vs custom resources
 - runs kubeconform (inside a Docker container) for strict validation of standard resources
 - runs kubeconform with --ignore-missing-schemas for CRDs
 - collects all folder-level failures and reports them at the end (does not abort on first error)
 - if Docker is missing, kubeconform is skipped (warn-only), but kustomize + YAML parsing still run
"""
from __future__ import annotations

import os
import subprocess
import sys
from typing import List, Tuple

import yaml

# groups considered "standard" for stricter schema checks
STANDARD_GROUPS = {
    "",
    "apps",
    "batch",
    "extensions",
    "networking.k8s.io",
    "autoscaling",
    "policy",
    "rbac.authorization.k8s.io",
    "storage.k8s.io",
}

K8S_VERSION = "1.31.0"
KUBECONFORM_IMAGE = "ghcr.io/yannh/kubeconform:v0.6.3"


def is_standard_resource(api_version: str) -> bool:
    """Return True if resource group is considered standard/core (use strict schema checks)."""
    if "/" in api_version:
        group, _ = api_version.split("/", 1)
    else:
        group = ""
    return group in STANDARD_GROUPS


def docker_available() -> bool:
    """
    Lightweight check whether `docker` can be invoked by the current user.
    """
    try:
        subprocess.run(["docker", "ps"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True)
        return True
    except Exception:
        return False


def run_kustomize_build(directory: str) -> Tuple[bool, str, str]:
    """
    Run `kustomize build --enable-helm` in directory.
    Returns (success, stdout, stderr).
    """
# print(f"[pre-commit] Running kustomize build in: {d}")
    try:
        proc = subprocess.run(
            ["kustomize", "build", "--enable-helm", "."],
            cwd=directory,
            text=True,
            capture_output=True,
            check=True,
        )
        return True, proc.stdout, proc.stderr
    except subprocess.CalledProcessError as e:
        # return failure + captured output
        return False, e.stdout or "", e.stderr or ""


def run_kubeconform_with_docker(yaml_str: str, extra_args: List[str], cwd: str) -> Tuple[bool, str, str]:
    """
    Run kubeconform inside a Docker container by piping YAML to its stdin.
    Returns (success, stdout, stderr).
    """
    cmd = ["docker", "run", "--rm", "-i", KUBECONFORM_IMAGE] + extra_args
    try:
        proc = subprocess.run(cmd, input=yaml_str, text=True,
                              capture_output=True, check=True, cwd=cwd)
        return True, proc.stdout or "", proc.stderr or ""
    except subprocess.CalledProcessError as e:
        return False, e.stdout or "", e.stderr or ""


def collect_kustomize_directories(filenames: List[str]) -> List[str]:
    """
    Given a list of staged filenames, return a sorted list of unique directories that contain kustomization.yaml.
    """
    dirs = set()
    for file_path in filenames:
        dir_path = os.path.dirname(os.path.abspath(file_path))
        if os.path.isfile(os.path.join(dir_path, "kustomization.yaml")):
            dirs.add(dir_path)
    return sorted(dirs)


def safe_split_documents(rendered_str: str) -> Tuple[List[dict], List[dict], str]:
    """
    Parse YAML stream and split into (standard_docs, custom_docs, error_message).
    If parsing fails, standard_docs and custom_docs are empty and error_message contains details.
    """
    standard_docs = []
    custom_docs = []
    try:
        for doc in yaml.safe_load_all(rendered_str):
            if not doc or not isinstance(doc, dict):
                continue
            api_version = str(doc.get("apiVersion", ""))
            if is_standard_resource(api_version):
                standard_docs.append(doc)
            else:
                custom_docs.append(doc)
        return standard_docs, custom_docs, ""
    except yaml.YAMLError as e:
        return [], [], str(e)


def main(filenames: List[str]) -> int:
    directories_to_check = collect_kustomize_directories(filenames)
    if not directories_to_check:
        # nothing to validate
        print("[pre-commit] No kustomization.yaml found in staged files. Skipping kustomize/kubeconform checks.")
        return 0

    docker_ok = docker_available()
    if not docker_ok:
        print(
            "[pre-commit] WARNING: Docker not found. kubeconform validation will be skipped.")

    error_dirs = []  # directories that failed validation
    skipped_dirs = []  # directories where kubeconform was skipped due to docker absence

    for d in directories_to_check:
        # print(f"[pre-commit] Checking: {d}")

        # Run kustomize build
        ok, rendered_stdout, rendered_stderr = run_kustomize_build(d)
        if not ok:
            print(f"[pre-commit][ERROR] kustomize build failed in {d}")
            if rendered_stderr:
                print(rendered_stderr.strip())
            error_dirs.append(d)
            continue

        # Parse YAML safely
        standard_docs, custom_docs, yaml_err = safe_split_documents(
            rendered_stdout)
        if yaml_err:
            print(
                f"[pre-commit][ERROR] Invalid YAML generated by kustomize in {d}:")
            print(yaml_err.strip())
            error_dirs.append(d)
            continue

        if not docker_ok:
            if standard_docs or custom_docs:
                print(
                    f"[pre-commit][WARN] kubeconform skipped for {d} (Docker not available).")
                skipped_dirs.append(d)
            continue

        # Run kubeconform for standard docs (strict)
        if standard_docs:
            standard_yaml = "---\n".join(yaml.dump(doc, sort_keys=True)
                                         for doc in standard_docs)
            success, out, err = run_kubeconform_with_docker(
                standard_yaml,
                ["--strict",
                    f"--kubernetes-version={K8S_VERSION}", "--schema-location", "default"],
                cwd=d,
            )
            if not success:
                print(
                    f"[pre-commit][ERROR] kubeconform (standard resources) failed in {d}")
                if out:
                    print(out.strip())
                if err:
                    print(err.strip())
                error_dirs.append(d)
                # continue to next directory to collect more errors
                continue

        # Run kubeconform for custom docs (ignore missing schemas)
        if custom_docs:
            custom_yaml = "---\n".join(yaml.dump(doc, sort_keys=True)
                                       for doc in custom_docs)
            success, out, err = run_kubeconform_with_docker(
                custom_yaml,
                ["--strict", "--ignore-missing-schemas",
                    f"--kubernetes-version={K8S_VERSION}"],
                cwd=d,
            )
            if not success:
                print(
                    f"[pre-commit][ERROR] kubeconform (custom resources) failed in {d}")
                if out:
                    print(out.strip())
                if err:
                    print(err.strip())
                error_dirs.append(d)
                continue

        print(f"[pre-commit] OK: {d}")

    # Final summary
    if error_dirs:
        print("\n[pre-commit] ERROR: Validation FAILED in the following directories:")
        for ed in error_dirs:
            print(f"  - {ed}")
        if skipped_dirs:
            print(
                "\n[pre-commit] WARN: kubeconform was skipped for (Docker not available):")
            for sd in skipped_dirs:
                print(f"  - {sd}")
        return 1

    # No errors
    if skipped_dirs:
        print(
            "\n[pre-commit] WARN: kubeconform was skipped for (Docker not available):")
        for sd in skipped_dirs:
            print(f"  - {sd}")
        print(
            "\n[pre-commit] SUCCESS: Kustomize/YAML checks passed (kubeconform skipped).")
    else:
        # quiet success
        pass

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
