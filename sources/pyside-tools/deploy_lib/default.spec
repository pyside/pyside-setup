[app]

# Title of your application
title = pyside_app_demo

# Project root directory. Default: The parent directory of input_file
project_dir =

# Source file entry point path. Default: main.py
input_file =

# Directory where the executable output is generated
exec_directory =

# Path to the project file relative to project_dir
project_file =

# Application icon
icon =

[python]

# Python packages to install
packages = Nuitka==4.1.1

# Buildozer: for deploying Android application
android_packages = buildozer==1.6.0,cython==0.29.33

[qt]

# Paths to required QML files. Comma separated
# Normally all the QML files required by the project are added automatically
# Design Studio projects include the QML files using Qt resources
qml_files =

# Excluded qml plugin binaries
excluded_qml_plugins =

# Qt modules used. Comma separated
modules =

# Qt plugins used by the application. Only relevant for desktop deployment
# For Qt plugins used in Android application see [android][plugins]
plugins =

[android]

# Path to PySide wheel
wheel_pyside =

# Path to Shiboken wheel
wheel_shiboken =

# Plugins to be copied to libs folder of the packaged application. Comma separated
plugins =

[ios]

# Path to PySide wheel
wheel_pyside =

# Path to Shiboken wheel
wheel_shiboken =

# Path to Python.xcframework
xcframework_path =

# Reverse-DNS bundle identifier, eg: com.example.myapp
# Default (like Xcode's own placeholder): com.example.<app name, alphanumeric only>
bundle_id =

# Apple Developer Team ID, used for code signing. Only required for device builds
team_id =

# App version (CFBundleShortVersionString)
version = 1.0

# Minimum iOS deployment target. Default: read from the PySide6 wheel's embedded
# Qt-for-iOS kit
deployment_target =

# Path to an .entitlements file, relative to project_dir
entitlements =

# Code signing style. Possible values: [Automatic, Manual]
signing_style = Automatic

# Python packages to install for the target and bundle with the app. Comma separated
packages =

# Extra header search paths, relative to project_dir. Comma separated
header_search_paths =

# Permissions the app requests. Each one links its Qt permission plugin and adds its
# usage description to Info.plist. The ones found as Q<Name>Permission imports in the
# app's Python files are always added. Comma separated
# Possible values: [Bluetooth, Calendar, Camera, Contacts, Location, Microphone]
permissions =

[nuitka]

# Usage description for permissions requested by the app as found in the Info.plist file
# of the app bundle. Comma separated
# eg: NSCameraUsageDescription:CameraAccess
macos.permissions =

# Mode of using Nuitka. Accepts standalone or onefile. Default: standalone
# standalone creates a folder with the executable and its dependencies.
# onefile creates a single executable that unpacks itself at every start.
mode = standalone

# Specify any extra nuitka arguments
# eg: extra_args = --show-modules --follow-stdlib
extra_args = --quiet --noinclude-qt-translations

[buildozer]

# Build mode
# Possible values: [release, debug]
# Release creates a .aab, while debug creates a .apk
mode = debug

# Path to PySide6 and shiboken6 recipe dir
recipe_dir =

# Path to extra Qt Android .jar files to be loaded by the application
jars_dir =

# If empty, uses default NDK path downloaded by buildozer
ndk_path =

# If empty, uses default SDK path downloaded by buildozer
sdk_path =

# Other libraries to be loaded at app startup. Comma separated.
local_libs =

# Architecture of deployed platform
# Possible values: ["aarch64", "x86_64"]
arch =
