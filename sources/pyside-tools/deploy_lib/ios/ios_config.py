# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
# Qt-Security score:critical reason:handling-untrusted-data

import logging
import re
from functools import cached_property
from pathlib import Path
from zipfile import ZipFile

from .. import Config, safe_extractall
from ..dependency_util import get_py_files, find_third_party_packages, find_permission_categories
from .ios_helper import (IOSData, IOS_PERMISSIONS, get_wheel_ios_target,
                         get_xcframework_python_version)
from .python_xcframework import download_python_support


# A name with an optional version specifier. Must not start with "-", or pip
# would read it as an option.
_PACKAGE_REQUIREMENT = re.compile(
    r"[A-Za-z0-9][A-Za-z0-9._-]*((==|>=|<=|~=|!=|<|>)[A-Za-z0-9.*+!_-]+)?")


def _unpack_wheel(wheel_path: Path, dest_parent: Path, package_name: str) -> Path:
    """
    Unpack a wheel's <package_name>/ directory into dest_parent. An existing
    directory is reused as is; delete dest_parent to force a fresh unpack.
    """
    dest = dest_parent / package_name
    if dest.is_dir():
        logging.info(f"[DEPLOY] Reusing the previously unpacked {package_name} in {dest}. "
                     f"Delete {dest_parent} to unpack the wheels again.")
        return dest
    dest_parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(wheel_path) as archive:
        safe_extractall(archive, dest_parent)
    return dest


def _version_tuple(v: str, what: str) -> tuple[int, ...]:
    try:
        return tuple(int(p) for p in v.split("."))
    except ValueError:
        raise RuntimeError(
            f"[DEPLOY] {what} is not a valid iOS version: \"{v}\" -- expected digits "
            "separated by dots, eg: \"18.0\""
        ) from None


def _qt_deployment_target(qt_ios: Path) -> str | None:
    """Read CMAKE_OSX_DEPLOYMENT_TARGET from Qt's own iOS toolchain file"""
    toolchain = qt_ios / "lib" / "cmake" / "Qt6" / "qt.toolchain.cmake"
    if not toolchain.is_file():
        return None
    m = re.search(
        r'set\(CMAKE_OSX_DEPLOYMENT_TARGET\s+"([\d.]+)"', toolchain.read_text()
    )
    return m.group(1) if m else None


def _default_bundle_id(name: str) -> str:
    """
    Xcode-style placeholder: 'com.example.<ProductName>', with the app
    name stripped down to what a bundle id segment actually allows
    (alphanumeric and hyphen, per Apple's CFBundleIdentifier rules).
    Meant to be overridden before App Store distribution, same as Xcode's
    own default organization identifier.
    """
    sanitized = re.sub(r"[^A-Za-z0-9-]", "", name).strip("-") or "App"
    return f"com.example.{sanitized}"


class IOSConfig(Config):
    """Wrapper class around pysidedeploy.spec file for pyside6-ios-deploy"""
    def __init__(self, config_file: Path, source_file: Path, dry_run: bool, ios_data: IOSData,
                 existing_config_file: bool = False, name: str = None,
                 bundle_id: str = None, team_id: str = None, app_version: str = None):
        super().__init__(config_file=config_file, source_file=source_file, dry_run=dry_run,
                         existing_config_file=existing_config_file, name=name)

        # A relative "input_file" in the spec is relative to the spec, but Config
        # resolves it against the current working directory, so running with only -c
        # from elsewhere points at a file that does not exist. Caught here because
        # otherwise it surfaces much later as a failing copy phase in Xcode.
        if not self.source_file.is_file():
            raise RuntimeError(f"[DEPLOY] Entrypoint {self.source_file} does not exist. "
                               "Run pyside6-ios-deploy from the project directory, or pass "
                               "the entrypoint explicitly.")

        if ios_data.wheel_pyside:
            self.wheel_pyside = ios_data.wheel_pyside
        else:
            wheel_pyside_temp = self.get_value("ios", "wheel_pyside")
            if not wheel_pyside_temp:
                raise RuntimeError("[DEPLOY] Unable to find PySide6 iOS wheel")
            self.wheel_pyside = Path(wheel_pyside_temp).resolve()

        if ios_data.wheel_shiboken:
            self.wheel_shiboken = ios_data.wheel_shiboken
        else:
            wheel_shiboken_temp = self.get_value("ios", "wheel_shiboken")
            if not wheel_shiboken_temp:
                raise RuntimeError("[DEPLOY] Unable to find shiboken6 iOS wheel")
            self.wheel_shiboken = Path(wheel_shiboken_temp).resolve()

        if ios_data.xcframework_path:
            self.xcframework_path = ios_data.xcframework_path
        else:
            # from config
            xcframework_temp = self.get_value("ios", "xcframework_path")
            if xcframework_temp:
                self.xcframework_path = Path(xcframework_temp).resolve()
            else:
                # download Python.xcframework
                self.xcframework_path = download_python_support(dry_run=dry_run)

        # arch/simulator are never given via cli -- the wheel's platform tag already
        # fixes them (eg: '...-ios_arm64_simulator.whl'), same as Android's
        # AndroidConfig._find_arch() deriving arch from the wheel name alone.
        wheel_target = get_wheel_ios_target(self.wheel_pyside)
        if not wheel_target:
            raise RuntimeError(
                f"[DEPLOY] Unable to determine target architecture from "
                f"{self.wheel_pyside.name} -- expected a platform tag like "
                f"'ios_arm64' or 'ios_arm64_simulator'"
            )
        if get_wheel_ios_target(self.wheel_shiboken) != wheel_target:
            raise RuntimeError(
                f"[DEPLOY] {self.wheel_shiboken.name} does not target the same iOS "
                f"platform as {self.wheel_pyside.name} -- both wheels must be built "
                f"for the same arch and device/simulator target"
            )
        self.arch, self.simulator = wheel_target

        # Device and simulator builds get their own subdirectory, so switching
        # between them doesn't overwrite the other's project and unpacked wheels.
        self._generated_files_path = self._generated_files_path / self.target_tag

        modls = self.get_value("qt", "modules")
        if modls:
            self._modules = modls.split(",")
        else:
            modls = self._find_pysidemodules()
            modls += self._find_qtquick_modules()
            self.modules = list(set(modls))

        existing_bundle_id = self.get_value("ios", "bundle_id")
        if name and not bundle_id and existing_bundle_id:
            logging.warning(f"[DEPLOY] --name changed but bundle_id '{existing_bundle_id}' is "
                            "unchanged (pass --bundle-id to change it)")
        bundle_id = bundle_id or existing_bundle_id or _default_bundle_id(self.title)
        self.bundle_id = self.set_or_fetch(bundle_id, "bundle_id", "ios")
        if team_id:
            self.set_value("ios", "team_id", team_id)
        self.team_id = team_id or self.get_value("ios", "team_id") or ""
        self.version = self.set_or_fetch(app_version, "version", "ios")
        python_version = get_xcframework_python_version(self.xcframework_path)
        if not python_version:
            raise RuntimeError(
                f"[DEPLOY] Unable to determine the Python version from "
                f"{self.xcframework_path} -- expected a 'lib/python3.XX' directory inside it"
            )
        self.python_version = python_version
        self.signing_style = self.get_value("ios", "signing_style") or "Automatic"
        self.entitlements = self.get_value("ios", "entitlements") or ""

        header_search_paths = self.get_value("ios", "header_search_paths")
        self.header_search_paths = header_search_paths.split(",") if header_search_paths else []

        listed = self.get_value("ios", "packages", ignore_fail=True)
        scanned, self.unresolved_imports = find_third_party_packages(
            self.project_dir, extra_ignore_dirs=self.extra_ignore_dirs,
            project_data=self.project_data)
        listed_names = {p.strip() for p in listed.split(",") if p.strip()} if listed else set()
        self.packages = sorted(listed_names | set(scanned))
        for package in self.packages:
            if not _PACKAGE_REQUIREMENT.fullmatch(package):
                raise RuntimeError(f"[DEPLOY] \"{package}\" is not a valid package requirement "
                                   "in [ios] packages, eg: \"requests\" or \"numpy==2.5.2\"")
        self.set_value("ios", "packages", ",".join(self.packages))

        listed = self.get_value("ios", "permissions", ignore_fail=True)
        listed_names = {p.strip() for p in listed.split(",") if p.strip()} if listed else set()
        for permission in listed_names:
            if permission not in IOS_PERMISSIONS:
                raise RuntimeError(f"[DEPLOY] \"{permission}\" in [ios] permissions is not a "
                                   f"permission. Possible values: {', '.join(IOS_PERMISSIONS)}")
        scanned = find_permission_categories(self.project_dir,
                                             extra_ignore_dirs=self.extra_ignore_dirs,
                                             project_data=self.project_data)
        self.permissions = sorted(listed_names | (scanned & IOS_PERMISSIONS.keys()))
        self.set_value("ios", "permissions", ",".join(self.permissions))

        # Left empty in the spec, [ios] deployment_target follows whatever the Qt kit
        # in the wheel was built for. It is deliberately never written back, so that
        # empty keeps meaning "follow Qt" across Qt upgrades, and any value in there
        # is known to be the user's own.
        deployment_target = self.get_value("ios", "deployment_target")
        qt_min_deployment_target = _qt_deployment_target(self.qt_ios)
        target_source = "pysidedeploy.spec"
        if not deployment_target:
            deployment_target = qt_min_deployment_target
            target_source = "the Qt kit in the PySide6 wheel"
        if deployment_target is None:
            raise RuntimeError(
                "[DEPLOY] Could not determine Qt's minimum iOS deployment target from "
                f"{self.qt_ios / 'lib' / 'cmake' / 'Qt6' / 'qt.toolchain.cmake'}, and no "
                "[ios] deployment_target was set in pysidedeploy.spec. Set it explicitly."
            )
        elif qt_min_deployment_target is None:
            logging.warning(
                "[DEPLOY] Could not read Qt's minimum iOS deployment target from "
                f"qt.toolchain.cmake, so [ios] deployment_target = \"{deployment_target}\" "
                "could not be validated against it."
            )
        elif (_version_tuple(deployment_target, f"the iOS deployment target from {target_source}")
                < _version_tuple(qt_min_deployment_target,
                                 "Qt's minimum iOS deployment target")):
            raise RuntimeError(
                f"[DEPLOY] [ios] deployment_target = \"{deployment_target}\" is lower than "
                f"{qt_min_deployment_target}, the minimum iOS version this Qt kit's binaries "
                "were themselves built for -- the app would claim to support OS versions its "
                "own linked Qt libraries can't run on."
            )
        logging.info(f"[DEPLOY] iOS deployment target: {deployment_target} "
                     f"(from {target_source})")
        self.deployment_target = deployment_target

    @property
    def wheel_pyside(self) -> Path:
        return self._wheel_pyside

    @wheel_pyside.setter
    def wheel_pyside(self, wheel_pyside: Path):
        self._wheel_pyside = wheel_pyside.resolve() if wheel_pyside else None
        if self._wheel_pyside:
            self.set_value("ios", "wheel_pyside", str(self._wheel_pyside))

    @property
    def wheel_shiboken(self) -> Path:
        return self._wheel_shiboken

    @wheel_shiboken.setter
    def wheel_shiboken(self, wheel_shiboken: Path):
        self._wheel_shiboken = wheel_shiboken.resolve() if wheel_shiboken else None
        if self._wheel_shiboken:
            self.set_value("ios", "wheel_shiboken", str(self._wheel_shiboken))

    @property
    def xcframework_path(self) -> Path:
        return self._xcframework_path

    @xcframework_path.setter
    def xcframework_path(self, xcframework_path: Path):
        self._xcframework_path = xcframework_path.resolve() if xcframework_path else None
        if self._xcframework_path:
            self.set_value("ios", "xcframework_path", str(self._xcframework_path))

    @property
    def target_tag(self) -> str:
        """The wheels' iOS platform tag, eg: 'ios_arm64', 'ios_arm64_simulator'"""
        return f"ios_{self.arch}_simulator" if self.simulator else f"ios_{self.arch}"

    @property
    def target_description(self) -> str:
        return f"{self.arch} {'simulator' if self.simulator else 'device'}"

    @cached_property
    def pyside6_dir(self) -> Path:
        """PySide6/ package directory, unpacked from wheel_pyside. Both the
        Qt module archives and libpyside6.a/libpyside6qml.a sit directly
        here, along with the full embedded Qt-for-iOS kit under Qt/."""
        return _unpack_wheel(self.wheel_pyside, self.generated_files_path / "_wheels", "PySide6")

    @cached_property
    def shiboken_dir(self) -> Path:
        """shiboken6/ package directory, unpacked from wheel_shiboken.
        libshiboken6.a and Shiboken.a both sit directly here."""
        return _unpack_wheel(self.wheel_shiboken, self.generated_files_path / "_wheels",
                             "shiboken6")

    @property
    def qt_ios(self) -> Path:
        """The Qt-for-iOS kit is embedded inside the PySide6 wheel
        (frameworks, headers, .prl files, plugins, qml modules, qt.toolchain.cmake)"""
        return self.pyside6_dir / "Qt"

    @property
    def name(self) -> str:
        return self.title

    @property
    def project_root(self) -> Path:
        return self.project_dir

    @property
    def output_dir(self) -> Path:
        return self.generated_files_path

    @property
    def app_icon(self) -> Path | None:
        """The app icon, when the icon in the config file is a PNG. The default icon is a
        macOS .icns file, which iOS cannot use."""
        icon = Path(self.icon)
        return icon if icon.suffix.lower() == ".png" else None

    @property
    def scripts(self) -> list[str]:
        """
        All local .py files to bundle -- main.py (source_file) always
        first, so main_mm.py's entry_script = cfg.scripts[0] still resolves
        correctly, followed by every other local .py file
        """
        main_rel = (str(self.source_file.relative_to(self.project_dir))
                    if self.source_file.is_relative_to(self.project_dir)
                    else str(self.source_file))
        others = sorted(
            str(f.relative_to(self.project_dir))
            for f in get_py_files(self.project_dir, extra_ignore_dirs=self.extra_ignore_dirs,
                                  project_data=self.project_data)
            if str(f.relative_to(self.project_dir)) != main_rel
        )
        return [main_rel] + others

    @property
    def qt_modules(self) -> list[str]:
        """cfg.modules with the 'Qt' prefix restored, eg: "Core" -> "QtCore"."""
        return [f"Qt{m}" for m in self.modules]

    @property
    def qml_dirs(self) -> list[str]:
        """App-local QML directories to bundle."""
        dirs = set()
        for f in self.qml_files:
            parent = f.parent.relative_to(self.project_dir) if f.is_relative_to(self.project_dir) \
                else f.parent
            if str(parent) != ".":
                dirs.add(str(parent))
        return sorted(dirs)

    @property
    def qml_root_files(self) -> list[str]:
        """QML files directly in the project directory, which qml_dirs leaves out."""
        names = []
        for f in self.qml_files:
            if f.parent == self.project_dir:
                names.append(f.name)
        return sorted(names)

    @property
    def qml_qt_modules(self) -> list[str]:
        """QML import URIs used (eg "QtQuick.Controls"), for resolve_qml_plugins()."""
        self._find_qtquick_modules()
        return sorted(self.qml_modules)
