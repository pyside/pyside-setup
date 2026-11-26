# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
# Qt-Security score:significant reason:build-tool

import plistlib

from .ios_config import IOSConfig
from .ios_helper import IOS_PERMISSIONS


def generate(cfg: IOSConfig) -> bytes:
    plist = {
        "CFBundleDisplayName": cfg.name,
        "CFBundleExecutable": "$(EXECUTABLE_NAME)",
        "CFBundleIdentifier": cfg.bundle_id,
        "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleName": cfg.name,
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": cfg.version,
        "CFBundleVersion": "1",
        "LSRequiresIPhoneOS": True,
        "UIApplicationSceneManifest": {
            "UIApplicationIsSceneMultitasking": True,
            "UISceneConfigurations": {
                "UIWindowSceneSessionRoleApplication": [
                    {"UISceneConfigurationName": "Default"},
                ],
            },
        },
        "UILaunchScreen": {},
        "UIRequiredDeviceCapabilities": ["arm64"],
        "UISupportedInterfaceOrientations": [
            "UIInterfaceOrientationPortrait",
            "UIInterfaceOrientationLandscapeLeft",
            "UIInterfaceOrientationLandscapeRight",
        ],
    }
    for permission in cfg.permissions:
        key, used = IOS_PERMISSIONS[permission]
        plist[key] = f"{cfg.name} uses {used}."
    return plistlib.dumps(plist)
