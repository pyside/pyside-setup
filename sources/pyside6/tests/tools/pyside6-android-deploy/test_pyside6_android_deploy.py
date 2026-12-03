# Copyright (C) 2023 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
from __future__ import annotations

import importlib
import os
import re
import shutil
import sys
import tempfile
import types
import unittest
import subprocess
import zipfile
from pathlib import Path
from unittest import mock
from unittest.mock import patch

sys.path.append(os.fspath(Path(__file__).resolve().parents[2]))
from init_paths import init_test_paths  # noqa: E402
init_test_paths(False)


class DeployTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pyside_root = Path(__file__).parents[5].resolve()
        cls.example_root = cls.pyside_root / "examples"
        cls.temp_dir = tempfile.mkdtemp()
        cls.current_dir = Path.cwd()
        cls.pyside_wheel = Path("/tmp/PySide6-6.5.0a1-6.5.0-cp37-abi3-android_x86_64.whl")
        cls.shiboken_wheel = Path("/tmp/shiboken6-6.5.0a1-6.5.0-cp37-abi3-android_x86_64.whl")
        cls.ndk_path = Path("/tmp/android_sdk/ndk/25.2.9519653")
        cls.sdk_path = Path("/tmp/android_sdk")
        pyside_tools = cls.pyside_root / "sources" / "pyside-tools"

        # install extra python dependencies
        android_requirements_file = pyside_tools / "requirements-android.txt"
        with open(android_requirements_file, 'r', encoding='UTF-8') as file:
            while line := file.readline():
                dependent_package = line.rstrip().split('==')[0]
                if not bool(importlib.util.find_spec(dependent_package)):
                    command = [sys.executable, "-m", "pip", "install", dependent_package]
                    subprocess.run(command)

        sys.path.append(str(pyside_tools))
        cls.deploy_lib = importlib.import_module("deploy_lib")
        cls.android_deploy = importlib.import_module("android_deploy")
        sys.modules["android_deploy"] = cls.android_deploy

        # required for comparing long strings
        cls.maxDiff = None

        # print no outputs to stdout
        sys.stdout = mock.MagicMock()

        # Buildozer.initialize() rejects any Jdk other than 17, which is
        # what python-for-android needs to build. These tests only write
        # the configuration files and never build, so the check would
        # only tie them to the Jdk the developer happens to have.
        cls._jdk_check_patcher = patch("deploy_lib.android.buildozer.check_jdk_version")
        cls._jdk_check_patcher.start()

        # The Ndk and the Sdk are looked up in ~/.pyside6_android_deploy
        # before anything is downloaded. Point that at an empty directory,
        # so the tests take the download path they already mock instead of
        # picking up whatever the developer happens to have cached.
        cls._cache_patcher = patch("deploy_lib.android.android_config.ANDROID_DEPLOY_CACHE",
                                   Path(cls.temp_dir) / "android_cache")
        cls._cache_patcher.start()

    def tearDown(self) -> None:
        super().tearDown()
        os.chdir(self.current_dir)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._cache_patcher.stop()
        cls._jdk_check_patcher.stop()
        shutil.rmtree(Path(cls.temp_dir))


@patch("deploy_lib.android.android_config.extract_and_copy_jar")
class TestPySide6AndroidDeployWidgets(DeployTestBase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        example_widget_application = cls.example_root / "gui" / "analogclock"
        cls.temp_example = Path(
            shutil.copytree(example_widget_application, Path(cls.temp_dir) / "analogclock")
        ).resolve()

    def setUp(self):
        os.chdir(self.temp_example)
        self.config_file = self.temp_example / "pysidedeploy.spec"
        self.buildozer_config = self.temp_example / "buildozer.spec"

    @patch("deploy_lib.android.android_config.AndroidConfig._find_local_libs")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_dry_run(self, mock_qtlibs, mock_extraqtmodules, mock_local_libs, mock_extract_jar):
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        dependent_plugins = ["platforms_qtforandroid",
                             "platforminputcontexts_qtvirtualkeyboardplugin",
                             "iconengines_qsvgicon"]
        mock_local_libs.return_value = [], dependent_plugins
        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 dry_run=True, force=True)

        self.assertEqual(mock_extract_jar.call_count, 0)
        self.assertEqual(mock_qtlibs.call_count, 1)
        self.assertEqual(mock_extraqtmodules.call_count, 1)
        self.assertEqual(mock_local_libs.call_count, 1)

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_config(self, mock_qtlibs, mock_extraqtmodules, mock_recipes_exist, mock_find_jars,
                    mock_extract_jar):
        jar_dir = "tmp/jar/PySide6/jar"
        mock_extract_jar.return_value = Path(jar_dir)
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        mock_recipes_exist.return_value = True
        jars, init_classes = ["/tmp/jar/PySide6/jar/Qt6Android.jar",
                              "/tmp/jar/PySide6/jar/Qt6AndroidBindings.jar"], []
        mock_find_jars.return_value = jars, init_classes

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 init=True, force=True, keep_deployment_files=True)

        self.assertEqual(mock_extract_jar.call_count, 1)
        self.assertEqual(mock_qtlibs.call_count, 1)
        self.assertEqual(mock_extraqtmodules.call_count, 1)
        self.assertEqual(mock_recipes_exist.call_count, 1)
        self.assertEqual(mock_find_jars.call_count, 1)
        self.assertTrue(self.config_file.exists())
        self.assertTrue(self.buildozer_config.exists())

        # test config file contents
        config_obj = self.deploy_lib.BaseConfig(config_file=self.config_file)
        self.assertTrue(config_obj.get_value("app", "input_file").endswith("main.py"))
        self.assertEqual(config_obj.get_value("python", "android_packages"),
                         "buildozer==1.6.0,cython==0.29.33")
        self.assertEqual(config_obj.get_value("android", "wheel_pyside"),
                         str(self.pyside_wheel.resolve()))
        self.assertEqual(config_obj.get_value("android", "wheel_shiboken"),
                         str(self.shiboken_wheel.resolve()))
        self.assertEqual(config_obj.get_value("buildozer", "mode"), "debug")
        self.assertEqual(config_obj.get_value("buildozer", "recipe_dir"),
                         '')
        self.assertEqual(config_obj.get_value("buildozer", "jars_dir"),
                         str(self.temp_example / jar_dir))
        self.assertIn(str(self.ndk_path), config_obj.get_value("buildozer", "ndk_path"))
        self.assertEqual(config_obj.get_value("buildozer", "sdk_path"), '')
        expected_modules = {"Core", "Gui"}
        obtained_modules = set(config_obj.get_value("qt", "modules").split(","))
        self.assertEqual(obtained_modules, expected_modules)
        expected_local_libs = ""
        self.assertEqual(config_obj.get_value("buildozer", "local_libs"),
                         expected_local_libs)
        self.assertEqual(config_obj.get_value("buildozer", "arch"), "x86_64")

        # test buildozer config file contents
        buildozer_config_obj = self.deploy_lib.BaseConfig(config_file=self.buildozer_config)
        obtained_jars = set(buildozer_config_obj.get_value("app", "android.add_jars").split(','))
        expected_jars = set(jars)
        self.assertEqual(obtained_jars, expected_jars)
        obtained_extra_args = buildozer_config_obj.get_value("app", "p4a.extra_args")
        extra_args_patrn = re.compile("--qt-libs=(?P<modules>.*) --load-local-libs="
                                      "(?P<local_libs>.*) --init-classes=(?P<init_classes>.*)")
        match = extra_args_patrn.search(obtained_extra_args)
        obtained_modules = match.group("modules").split(',')
        obtained_local_libs = match.group("local_libs")
        obtained_init_classes = match.group("init_classes")
        self.assertEqual(set(obtained_modules), expected_modules)
        self.assertEqual(obtained_local_libs, expected_local_libs)
        self.assertEqual(obtained_init_classes, '')
        expected_include_exts = "py,png,jpg,kv,atlas,qml,js"
        obtained_include_exts = buildozer_config_obj.get_value("app", "source.include_exts")
        self.assertEqual(expected_include_exts, obtained_include_exts)

        self.config_file.unlink()
        self.buildozer_config.unlink()

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_pyside_only_module_excluded_from_qt_libs(self, mock_qtlibs, mock_extraqtmodules,
                                                      mock_recipes_exist, mock_find_jars,
                                                      mock_extract_jar):
        """A module with no Qt library, such as QtQmlFeatures, must not be
        passed to p4a's --qt-libs. p4a's QtLoader eagerly loads every entry
        there as libQt6<name>_<arch>.so, and there is no such file for a
        PySide-only module, so the app crashes on startup with 'Can't find
        libQt6QmlFeatures_<arch>.so'. The module still belongs in
        pysidedeploy.spec's own qt.modules, since the app genuinely uses it -
        only the p4a-facing --qt-libs argument must exclude it."""
        jar_dir = "tmp/jar/PySide6/jar"
        mock_extract_jar.return_value = Path(jar_dir)
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules) + ["QmlFeatures"]
        mock_recipes_exist.return_value = True
        mock_find_jars.return_value = [], []

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 init=True, force=True, keep_deployment_files=True)

        config_obj = self.deploy_lib.BaseConfig(config_file=self.config_file)
        obtained_modules = set(config_obj.get_value("qt", "modules").split(","))
        self.assertIn("QmlFeatures", obtained_modules)

        buildozer_config_obj = self.deploy_lib.BaseConfig(config_file=self.buildozer_config)
        extra_args = buildozer_config_obj.get_value("app", "p4a.extra_args")
        qt_libs = re.search(r"--qt-libs=(?P<modules>[^ ]*)", extra_args).group("modules")
        self.assertNotIn("QmlFeatures", qt_libs.split(","))

        self.config_file.unlink()
        self.buildozer_config.unlink()

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_p4a_pinned_to_commit(self, mock_qtlibs, mock_extraqtmodules, mock_recipes_exist,
                                  mock_find_jars, mock_extract_jar):
        mock_extract_jar.return_value = Path("tmp/jar/PySide6/jar")
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        mock_recipes_exist.return_value = True
        mock_find_jars.return_value = [], []

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 init=True, force=True, keep_deployment_files=True)

        buildozer_config_obj = self.deploy_lib.BaseConfig(config_file=self.buildozer_config)
        self.assertEqual(buildozer_config_obj.get_value("app", "p4a.branch"), "master")
        self.assertEqual(buildozer_config_obj.get_value("app", "p4a.commit"),
                         "58d21141f17c889bf8585f5665921d72028f8831")

        self.config_file.unlink()
        self.buildozer_config.unlink()

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_android_api_levels_are_explicit(self, mock_qtlibs, mock_extraqtmodules,
                                             mock_recipes_exist, mock_find_jars,
                                             mock_extract_jar):
        mock_extract_jar.return_value = Path("tmp/jar/PySide6/jar")
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        mock_recipes_exist.return_value = True
        mock_find_jars.return_value = [], []

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 init=True, force=True, keep_deployment_files=True)

        buildozer_config_obj = self.deploy_lib.BaseConfig(config_file=self.buildozer_config)
        self.assertEqual(buildozer_config_obj.get_value("app", "android.api"), "35")
        self.assertEqual(buildozer_config_obj.get_value("app", "android.minapi"), "28")
        self.assertEqual(buildozer_config_obj.get_value("app", "android.ndk_api"), "28")

        self.config_file.unlink()
        self.buildozer_config.unlink()

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_spec_round_trips_through_buildozer_parser(self, mock_qtlibs, mock_extraqtmodules,
                                                       mock_recipes_exist, mock_find_jars,
                                                       mock_extract_jar):
        try:
            from buildozer.specparser import SpecParser
        except ImportError:
            self.skipTest("buildozer 1.6.0 not installed")

        mock_extract_jar.return_value = Path("tmp/jar/PySide6/jar")
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        mock_recipes_exist.return_value = True
        mock_find_jars.return_value = [], []

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 init=True, force=True, keep_deployment_files=True)

        # SpecParser forces allow_no_value=True itself, so it must not be
        # passed in here.
        parser = SpecParser()
        parser.read(str(self.buildozer_config))
        for key in ("p4a.bootstrap", "p4a.local_recipes", "p4a.branch",
                    "p4a.commit", "p4a.extra_args", "android.archs",
                    "android.api", "android.minapi", "android.ndk_api",
                    "requirements"):
            self.assertTrue(parser.has_option("app", key),
                            f"buildozer's parser lost key {key}")

        self.config_file.unlink()
        self.buildozer_config.unlink()

    @patch("deploy_lib.android.android_config.find_lib_dependencies")
    @patch("deploy_lib.android.android_config.get_llvm_readobj")
    def test_pyside_only_module_is_skipped(self, mock_readobj, mock_find_deps, mock_extract_jar):
        """PySide6 modules without a Qt library, such as QtQmlFeatures, have
        no libQt6<name> to read dependencies from and must not be treated as
        a missing library."""
        import types
        import zipfile as zf
        android_config = importlib.import_module("deploy_lib.android.android_config")

        tmpdir = Path(tempfile.mkdtemp())
        # A fake wheel holding one real Qt library and nothing for QmlFeatures.
        wheel = tmpdir / "pyside6-fake-android_aarch64.whl"
        with zf.ZipFile(wheel, "w") as archive:
            archive.writestr("PySide6/Qt/lib/libQt6Core_arm64-v8a.so", b"")
        # get_llvm_readobj is mocked, so any existing file will do.
        mock_readobj.return_value = wheel
        mock_find_deps.return_value = None

        stub = types.SimpleNamespace(arch="arm64-v8a", ndk_path=tmpdir, dry_run=False,
                                     wheel_pyside=wheel,
                                     qt_libs_path=zf.Path(wheel) / "PySide6/Qt/lib")

        result = android_config.AndroidConfig._order_qt_modules(
            stub, ["Core", "QmlFeatures"])

        self.assertEqual(result, ["QmlFeatures"])
        # Only the module that has a Qt library was inspected.
        self.assertEqual(mock_find_deps.call_count, 1)
        inspected = Path(mock_find_deps.call_args.kwargs["lib_path"]).name
        self.assertEqual(inspected, "libQt6Core_arm64-v8a.so")

    def test_legacy_sdk_tools_path(self, mock_extract_jar):
        """buildozer looks for sdkmanager, and python-for-android for
        avdmanager, in the retired SDK Tools location. Both have to be
        reachable under 'tools/bin'."""
        ensure_legacy_sdk_tools_path = importlib.import_module(
            "deploy_lib.android.android_helper").ensure_legacy_sdk_tools_path

        # A current SDK: the tools live only under cmdline-tools.
        sdk = Path(tempfile.mkdtemp()) / "android-sdk"
        (sdk / "cmdline-tools" / "bin").mkdir(parents=True)
        (sdk / "cmdline-tools" / "lib").mkdir()
        for tool in ("sdkmanager", "avdmanager"):
            (sdk / "cmdline-tools" / "bin" / tool).touch()
        (sdk / "cmdline-tools" / "lib" / "sdkmanager-classpath.jar").touch()

        ensure_legacy_sdk_tools_path(sdk)
        # The launchers locate their jars next to the bin directory.
        self.assertTrue((sdk / "tools" / "lib" / "sdkmanager-classpath.jar").exists(),
                        "the class path directory was not made reachable")
        self.assertTrue((sdk / "tools" / "bin" / "sdkmanager").exists(),
                        "buildozer's sdkmanager path was not made reachable")
        self.assertTrue((sdk / "tools" / "bin" / "avdmanager").exists(),
                        "python-for-android's avdmanager path was not made reachable")
        # 'tools' itself must stay a plain directory, so that the package.xml
        # in cmdline-tools is not exposed a second time.
        self.assertFalse((sdk / "tools").is_symlink())

        # Running twice must not fail.
        ensure_legacy_sdk_tools_path(sdk)

        # An SDK that already has a real 'tools' directory must be left alone.
        legacy_sdk = Path(tempfile.mkdtemp()) / "android-sdk"
        (legacy_sdk / "cmdline-tools" / "bin").mkdir(parents=True)
        (legacy_sdk / "cmdline-tools" / "bin" / "sdkmanager").touch()
        (legacy_sdk / "tools" / "bin").mkdir(parents=True)
        (legacy_sdk / "tools" / "bin" / "sdkmanager").write_text("original")

        ensure_legacy_sdk_tools_path(legacy_sdk)
        self.assertFalse((legacy_sdk / "tools").is_symlink())
        self.assertEqual((legacy_sdk / "tools" / "bin" / "sdkmanager").read_text(), "original")

    @unittest.skipUnless(sys.platform == "darwin", "the Jdk check only applies to macOS")
    def test_jdk_version_check(self, mock_extract_jar):
        """A Jdk other than the one python-for-android accepts has to be
        reported here, because p4a itself stops without printing a reason."""
        android_helper = importlib.import_module("deploy_lib.android.android_helper")
        required = android_helper.P4A_REQUIRED_JDK_VERSION

        def fake_jdk(version: str) -> Path:
            jdk = Path(tempfile.mkdtemp()) / "jdk"
            (jdk / "bin").mkdir(parents=True)
            javac = jdk / "bin" / "javac"
            javac.write_text(f'#!/bin/sh\necho "javac {version}"\n')
            javac.chmod(0o755)
            return jdk

        # A supported Jdk passes.
        with mock.patch.dict(os.environ, {"JAVA_HOME": str(fake_jdk(f"{required}.0.2"))}):
            android_helper.check_jdk_version()

        # An unsupported one fails with a message naming the version and the fix.
        with mock.patch.dict(os.environ, {"JAVA_HOME": str(fake_jdk("26"))}):
            with self.assertRaises(RuntimeError) as context:
                android_helper.check_jdk_version()
        message = str(context.exception)
        self.assertIn(f"requires Jdk {required}", message)
        self.assertIn("JAVA_HOME", message)

    def test_errors(self, mock_extract_jar):
        # test when no shiboken wheel is passed
        with self.assertRaises(RuntimeError) as context:
            self.android_deploy.main(name="android_app", pyside_wheel=self.pyside_wheel,
                                     ndk_path=self.ndk_path, force=True)
        self.assertTrue("Unable to find shiboken6 Android wheel" in str(context.exception))

        # test when no PySide wheel is passed
        with self.assertRaises(RuntimeError) as context:
            self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                     ndk_path=self.ndk_path, force=True)
        self.assertTrue("Unable to find PySide6 Android wheel" in str(context.exception))

        # test if wheel name is correct
        pyside_wheel_temp = Path("/tmp/"
                                 "PySide6-6.8.0.1+commercial-6.8.0.1-cp311-cp311-android_fake.whl")
        with self.assertRaises(RuntimeError) as context:
            self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                     pyside_wheel=pyside_wheel_temp, ndk_path=self.ndk_path,
                                     force=True)
        self.assertTrue("PySide wheel corrupted" in str(context.exception))

        # test when cwd() is not project_dir
        os.chdir(self.current_dir)
        with self.assertRaises(RuntimeError) as context:
            self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                     pyside_wheel=self.pyside_wheel, init=True, force=True)
        self.assertTrue("For Android deployment to work" in str(context.exception))

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    @patch("deploy_lib.android.android_config.download_android_ndk")
    def test_no_ndk_passed(self, mock_ndk, mock_qtlibs, mock_extraqtmodules, mock_recipes_exist,
                           mock_find_jars, mock_extract_jar):
        jar_dir = "tmp/jar/PySide6/jar"
        mock_extract_jar.return_value = Path(jar_dir)
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        mock_recipes_exist.return_value = True
        jars, init_classes = ["/tmp/jar/PySide6/jar/Qt6Android.jar",
                              "/tmp/jar/PySide6/jar/Qt6AndroidBindings.jar"], []
        mock_find_jars.return_value = jars, init_classes
        mock_ndk.return_value = Path("/tmp/android_ndk")

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel,
                                 init=True, force=True,
                                 keep_deployment_files=True)

        # test config file contents
        config_obj = self.deploy_lib.BaseConfig(config_file=self.config_file)
        self.assertEqual(config_obj.get_value("buildozer", "sdk_path"), '')
        # Compare resolved paths: on macOS /tmp is a symlink to /private/tmp,
        # and the config stores the resolved path.
        self.assertEqual(Path(config_obj.get_value("buildozer", "ndk_path")),
                         Path("/tmp/android_ndk").resolve())

    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    @patch("deploy_lib.android.android_config.download_android_ndk")
    def test_ndk_resolved_with_existing_config_file(self, mock_ndk, mock_qtlibs,
                                                    mock_extraqtmodules, mock_recipes_exist,
                                                    mock_find_jars, mock_extract_jar):
        """The Ndk has to be resolved even when a pysidedeploy.spec already
        exists, otherwise every run after the first one fails."""
        mock_extract_jar.return_value = Path("tmp/jar/PySide6/jar")
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = lambda modules: list(modules)
        mock_recipes_exist.return_value = True
        mock_find_jars.return_value = [], []
        mock_ndk.return_value = Path("/tmp/android_ndk")

        # First run creates pysidedeploy.spec.
        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, init=True, force=True,
                                 keep_deployment_files=True)
        self.assertTrue(self.config_file.exists())

        # Clear the value the first run wrote, so the Ndk has to be found
        # again. This is the state left behind when the first run fails
        # before it gets as far as resolving the Ndk.
        config_obj = self.deploy_lib.BaseConfig(config_file=self.config_file)
        config_obj.set_value("buildozer", "ndk_path", "")
        config_obj.update_config()

        # Second run passes the existing config file.
        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel,
                                 config_file=self.config_file, init=True, force=True,
                                 keep_deployment_files=True)

        config_obj = self.deploy_lib.BaseConfig(config_file=self.config_file)
        self.assertEqual(Path(config_obj.get_value("buildozer", "ndk_path")),
                         Path("/tmp/android_ndk").resolve())

        self.config_file.unlink()
        self.buildozer_config.unlink()


@patch("deploy_lib.config.run_qmlimportscanner")
@patch("deploy_lib.android.android_config.extract_and_copy_jar")
class TestPySide6AndroidDeployQml(DeployTestBase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # setting up example
        example_qml_application = cls.example_root / "quick" / "models" / "stringlistmodel"
        cls.temp_qml_example = Path(
            shutil.copytree(example_qml_application, Path(cls.temp_dir) / "stringlistmodel")
        ).resolve()

    def setUp(self):
        os.chdir(self.temp_qml_example)
        self.config_file = self.temp_qml_example / "pysidedeploy.spec"
        self.buildozer_config_file = self.temp_qml_example / "buildozer.spec"
        (self.temp_qml_example / "stringlistmodel.py").rename(self.temp_qml_example / "main.py")
        (self.temp_qml_example / "pyproject.toml").unlink()

    @patch("deploy_lib.android.android_config.AndroidConfig._find_local_libs")
    @patch("deploy_lib.android.buildozer.BuildozerConfig._BuildozerConfig__find_jars")
    @patch("deploy_lib.android.android_config.AndroidConfig.recipes_exist")
    @patch("deploy_lib.android.android_config.AndroidConfig._order_qt_modules")
    @patch("deploy_lib.android.android_config.find_qtlibs_in_wheel")
    def test_config_with_Qml(self, mock_qtlibs, mock_extraqtmodules, mock_recipes_exist,
                             mock_find_jars, mock_local_libs, mock_extract_jar,
                             mock_qmlimportscanner):
        # setting up mocks
        jar_dir = "tmp/jar/PySide6/jar"
        mock_extract_jar.return_value = Path(jar_dir)
        mock_qtlibs.return_value = self.pyside_wheel / "PySide6/Qt/lib"
        mock_extraqtmodules.side_effect = (
            lambda modules: list(modules) + ['Qml', 'Network', 'QmlModels', 'OpenGL'])
        mock_recipes_exist.return_value = True
        jars, init_classes = ["/tmp/jar/PySide6/jar/Qt6Android.jar",
                              "/tmp/jar/PySide6/jar/Qt6AndroidBindings.jar",
                              "/tmp/jar/PySide6/jar/Qt6AndroidNetworkInformationBackend.jar",
                              "/tmp/jar/PySide6/jar/Qt6AndroidNetwork.jar"], []
        mock_find_jars.return_value = jars, init_classes
        dependent_plugins = ["platforms_qtforandroid",
                             "platforminputcontexts_qtvirtualkeyboardplugin",
                             "iconengines_qsvgicon"]
        mock_local_libs.return_value = [], dependent_plugins
        mock_qmlimportscanner.return_value = ["QtQuick"]

        self.android_deploy.main(name="android_app", shiboken_wheel=self.shiboken_wheel,
                                 pyside_wheel=self.pyside_wheel, ndk_path=self.ndk_path,
                                 init=True, force=True, keep_deployment_files=True)

        self.assertEqual(mock_extract_jar.call_count, 1)
        self.assertEqual(mock_qtlibs.call_count, 1)
        self.assertEqual(mock_extraqtmodules.call_count, 1)
        self.assertEqual(mock_recipes_exist.call_count, 1)
        self.assertEqual(mock_find_jars.call_count, 1)
        self.assertEqual(mock_qmlimportscanner.call_count, 1)
        self.assertTrue(self.config_file.exists())
        self.assertTrue(self.buildozer_config_file.exists())

        config_obj = self.deploy_lib.BaseConfig(config_file=self.config_file)
        expected_modules = {"Quick", "Core", "Gui", "Network", "Qml", "QmlModels", "OpenGL"}
        obtained_modules = set(config_obj.get_value("qt", "modules").split(","))
        self.assertEqual(obtained_modules, expected_modules)
        expected_local_libs = ""
        self.assertEqual(config_obj.get_value("buildozer", "local_libs"),
                         expected_local_libs)
        expected_qt_plugins = set(dependent_plugins)
        obtained_qt_plugins = set(config_obj.get_value("android", "plugins").split(","))
        self.assertEqual(expected_qt_plugins, obtained_qt_plugins)

        # test buildozer config file contents
        buildozer_config_obj = self.deploy_lib.BaseConfig(config_file=self.buildozer_config_file)
        obtained_jars = set(buildozer_config_obj.get_value("app", "android.add_jars").split(','))
        expected_jars = set(jars)
        self.assertEqual(obtained_jars, expected_jars)
        obtained_extra_args = buildozer_config_obj.get_value("app", "p4a.extra_args")
        extra_args_patrn = re.compile("--qt-libs=(?P<modules>.*) --load-local-libs="
                                      "(?P<local_libs>.*) --init-classes=(?P<init_classes>.*)")
        match = extra_args_patrn.search(obtained_extra_args)
        obtained_modules = match.group("modules").split(',')
        obtained_local_libs = match.group("local_libs")
        obtained_init_classes = match.group("init_classes")
        self.assertEqual(set(obtained_modules), expected_modules)
        self.assertEqual(obtained_local_libs, expected_local_libs)
        self.assertEqual(obtained_init_classes, '')

        self.config_file.unlink()
        self.buildozer_config_file.unlink()


class TestAndroidQtLibLoadOrder(unittest.TestCase):
    """The Android QtLoader loads the Qt libraries in the order of
    --qt-libs. A Qt library whose dependencies are not loaded yet crashes in
    its JNI_OnLoad, so that order has to follow the library dependencies."""

    ARCH = "arm64-v8a"
    # The Qt libraries each Qt library needs directly. Core is deliberately
    # missing from the lists of the upper modules, so that it is only found by
    # following the dependencies of their dependencies.
    NEEDED = {
        "Core": [],
        "Gui": ["Core"],
        "Network": ["Core"],
        "Qml": ["Network", "Gui"],
        "QmlModels": ["Qml"],
        "Quick": ["Qml", "QmlModels", "Gui"],
        "QuickTemplates2": ["Quick"],
        "QuickControls2": ["QuickTemplates2"],
    }
    # QmlModels and QuickTemplates2 have no PySide module.
    PYSIDE_MODULES = ["Core", "Gui", "Network", "Qml", "Quick", "QuickControls2"]

    @classmethod
    def setUpClass(cls):
        pyside_tools = Path(__file__).parents[5].resolve() / "sources" / "pyside-tools"
        sys.path.append(str(pyside_tools))
        cls.android_helper = importlib.import_module("deploy_lib.android.android_helper")
        cls.android_config = importlib.import_module("deploy_lib.android.android_config")

    def _lib(self, module):
        return f"libQt6{module}_{self.ARCH}.so"

    def _run_command(self, command, dry_run, fetch_output=False):
        """Fake llvm-readobj --needed-libs"""
        module = re.fullmatch(rf"libQt6(.*)_{self.ARCH}\.so", Path(command[-1]).name).group(1)
        needed = ["libc.so"] + [self._lib(dep) for dep in self.NEEDED[module]] + ["libm.so"]
        lines = ["NeededLibraries ["] + [f"  {lib}" for lib in needed] + ["]"]
        return None, "\n".join(lines).encode("utf-8")

    def _all_dependencies(self, module):
        dependencies = set()
        for dependency in self.NEEDED[module]:
            dependencies |= {dependency} | self._all_dependencies(dependency)
        return dependencies

    def _assert_dependencies_first(self, libs):
        """Check each library comes after all the libraries it depends on, as far as
        both are in libs."""
        for module in self.NEEDED:
            if self._lib(module) not in libs:
                continue
            for dependency in self._all_dependencies(module):
                if self._lib(dependency) in libs:
                    self.assertLess(libs.index(self._lib(dependency)),
                                    libs.index(self._lib(module)),
                                    f"{dependency} must be loaded before {module}: {libs}")

    def test_find_lib_dependencies_follows_transitive_dependencies(self):
        libs = []
        with patch.object(self.android_helper, "run_command", self._run_command):
            self.android_helper.find_lib_dependencies(
                llvm_readobj=Path("llvm-readobj"), lib_path=Path(self._lib("QuickControls2")),
                used_dependencies=libs)
        self.assertEqual(set(libs), {self._lib(module) for module in self.NEEDED})
        self._assert_dependencies_first(libs)

    def test_order_qt_modules(self):
        tmpdir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmpdir)
        wheel = tmpdir / "pyside6-fake-android_aarch64.whl"
        with zipfile.ZipFile(wheel, "w") as archive:
            for module in self.NEEDED:
                archive.writestr(f"PySide6/Qt/lib/{self._lib(module)}", b"")
        stub = types.SimpleNamespace(arch=self.ARCH, ndk_path=tmpdir, dry_run=False,
                                     wheel_pyside=wheel,
                                     qt_libs_path=zipfile.Path(wheel) / "PySide6/Qt/lib")

        with (patch.object(self.android_helper, "run_command", self._run_command),
              patch.object(self.android_config, "get_llvm_readobj", return_value=wheel),
              patch.object(self.android_config, "get_all_pyside_modules",
                           return_value=self.PYSIDE_MODULES)):
            # Neither the order of the modules nor duplicates may matter.
            for modules in (["QuickControls2", "Core", "Quick", "Core"],
                            ["Core", "Quick", "QuickControls2"],
                            ["Quick", "QuickControls2", "Core", "QmlFeatures"]):
                with self.subTest(modules=modules):
                    result = self.android_config.AndroidConfig._order_qt_modules(stub, modules)
                    libs = [self._lib(module) for module in result if module in self.NEEDED]
                    self._assert_dependencies_first(libs)
                    # Dependencies that have a PySide module are added, the ones
                    # that have none are not.
                    self.assertEqual(set(result) - {"QmlFeatures"},
                                     {"Core", "Gui", "Network", "Qml", "Quick", "QuickControls2"})
                    self.assertEqual(len(result), len(set(result)))
                    self.assertEqual("QmlFeatures" in result, "QmlFeatures" in modules)


if __name__ == "__main__":
    unittest.main()
