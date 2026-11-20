// Copyright (C) 2026 The Qt Company Ltd.
// SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import PydanticAIChat

ApplicationWindow {
    id: window

    width: 480
    height: 640
    visible: true
    title: qsTr("Pydantic AI Chat")

    ChatModel {
        id: chatModel
    }

    Connections {
        target: chatModel

        function onBusyChanged() {
            if (chatModel && !chatModel.busy)
                input.forceActiveFocus()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 8

        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 8
            model: chatModel
            onContentHeightChanged: positionViewAtEnd()

            delegate: Control {
                id: row

                required property string text
                required property bool fromUser
                required property bool isError

                width: ListView.view.width
                height: bubble.height

                Rectangle {
                    id: bubble

                    x: row.fromUser ? row.width - width : 0
                    width: label.width + 24
                    height: label.height + 16
                    radius: 8
                    color: row.isError ? "#b3261e"
                                       : row.fromUser ? row.palette.highlight
                                                      : row.palette.button

                    Label {
                        id: label

                        x: 12
                        y: 8
                        width: Math.min(implicitWidth, row.width * 0.8 - 24)
                        text: row.text
                        wrapMode: Text.Wrap
                        color: row.isError ? "white"
                                           : row.fromUser ? row.palette.highlightedText
                                                          : row.palette.buttonText
                    }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8

            TextField {
                id: input

                Layout.fillWidth: true
                placeholderText: qsTr("Ask something")
                enabled: Boolean(chatModel) && !chatModel.busy
                onAccepted: sendButton.clicked()
            }

            Button {
                id: sendButton

                text: chatModel && chatModel.busy ? qsTr("Cancel") : qsTr("Send")
                onClicked: {
                    if (!chatModel)
                        return
                    if (chatModel.busy) {
                        chatModel.cancel()
                    } else {
                        chatModel.send(input.text)
                        input.clear()
                    }
                }
            }
        }
    }
}
