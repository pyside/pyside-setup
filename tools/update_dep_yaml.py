# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only

import argparse
import os
import yaml  # pip install pyyaml
import re
import subprocess
import sys
from pathlib import Path


USAGE = """Updates the SHA1 in PySide's dependencies.yaml file from the current state of a Qt
 repository."""


BLANKS = re.compile(r'\s+')
DEPENDENCIES_KEY = 'dependencies'
REF_KEY = "ref"
DEP_FILE = "dependencies.yaml"
PREFIX = "../../qt/"


def get_git_branch(path: str) -> str:
    """Return the current branch of a git repository."""
    cmd = ["git", "branch"]
    for line in subprocess.check_output(cmd, cwd=path).splitlines():
        if line.startswith(b"* "):
            return line[2:].strip().decode("utf-8")
    return "dev"


def get_git_submodule_sha1s(path: str, branch: str) -> dict:
    """Return a dictionary of submodule SHA1s of a git repository."""
    result = {}
    popen = subprocess.Popen("git ls-tree " + branch, stdout=subprocess.PIPE, cwd=path,
                             shell=True, universal_newlines=True)
    out, err = popen.communicate()
    if err or popen.returncode != 0:
        msg = f"git failed {popen.returncode}"
        if err:
            msg = ": " + err
        raise RuntimeError(msg)
    for line in out.splitlines():
        if " commit " in line:
            tokens = BLANKS.split(line)
            result[tokens[3]] = tokens[2]
    return result


def read_yaml(file_name: str) -> object:
    """Return YAML data of a file."""
    result = None
    try:
        file = open(file_name, 'r')
        result = yaml.load(file, Loader=yaml.SafeLoader)
    except Exception as e:
        print('Error parsing ', file_name, ': ', str(e), file=sys.stderr)
    finally:
        file.close()
    return result


def write_yaml(file_name: str, data: object):
    """Write YAML data to a file."""
    try:
        file = open(file_name, 'w')
        yaml.dump(data, file)
    except Exception as e:
        print('Error writing ', file_name, ': ', str(e), file=sys.stderrs)
    finally:
        file.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=USAGE,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('qtsource', nargs=1, help="Qt source directory")
    args = parser.parse_args()
    qt_source = args.qtsource[0]
    if not Path(qt_source).is_dir():
        raise Exception(f"{qt_source} is not a directory")
    qt_state = get_git_submodule_sha1s(qt_source, get_git_branch(qt_source))
    dep_file = Path(__file__).parents[1] / DEP_FILE
    dep_data = read_yaml(os.fspath(dep_file))
    changed = False
    for dep_module, param_dict in dep_data.get(DEPENDENCIES_KEY).items():
        mod_name = dep_module[len(PREFIX):]
        if qt_ref := qt_state.get(mod_name):
            old_ref = param_dict.get(REF_KEY)
            if qt_ref != old_ref:
                print(f"{mod_name:20} {old_ref} -> {qt_ref}")
                param_dict[REF_KEY] = qt_ref
                changed = True
        else:
            print("Warning: Module {mod_name} not found.", file=sys.stderr)
    if changed:
        write_yaml(os.fspath(dep_file), dep_data)
        subprocess.run(["git", "diff"])
    else:
        print("No changes made.")
