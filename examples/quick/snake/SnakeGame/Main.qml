// Copyright (C) 2026 The Qt Company Ltd.
// SPDX-License-Identifier: LicenseRef-Qt-Commercial OR BSD-3-Clause

import QtQuick
import Snake

Rectangle {
    id: root

    // The size of a typical smartphone; everything below scales with it
    width: 360
    height: 720
    color: "#12151f"
    focus: true

    readonly property int padSize: Math.min(72, Math.floor(width / 5))
    readonly property int padGap: Math.round(padSize / 8)
    readonly property color textColor: "#e6e9f2"
    readonly property color dimColor: "#8b93ad"

    SnakeGame { id: game }

    // Arrow keys for the desktop
    Keys.onPressed: (event) => {
        switch (event.key) {
        case Qt.Key_Up: game.turn("up"); break
        case Qt.Key_Down: game.turn("down"); break
        case Qt.Key_Left: game.turn("left"); break
        case Qt.Key_Right: game.turn("right"); break
        case Qt.Key_Space: game.over ? game.restart() : game.togglePause(); break
        }
    }

    component PadButton: Rectangle {
        property alias label: text.text
        property color baseColor: "#262d45"
        signal activated

        width: root.padSize
        height: root.padSize
        radius: height / 2
        color: area.pressed ? Qt.lighter(baseColor, 1.5) : baseColor

        Text {
            id: text
            anchors.centerIn: parent
            color: root.textColor
            font.pixelSize: parent.height * 0.4
        }
        MouseArea {
            id: area
            anchors.fill: parent
            onPressed: parent.activated()
        }
    }

    component Stat: Column {
        property alias label: caption.text
        property alias value: number.text

        Text {
            id: caption
            anchors.horizontalCenter: parent.horizontalCenter
            color: root.dimColor
            font.pixelSize: 12
            font.letterSpacing: 2
        }
        Text {
            id: number
            anchors.horizontalCenter: parent.horizontalCenter
            color: root.textColor
            font.pixelSize: 34
            font.bold: true
        }
    }

    Row {
        id: header
        anchors {
            top: parent.top
            topMargin: 16 + root.SafeArea.margins.top
            horizontalCenter: parent.horizontalCenter
        }
        spacing: 48

        Stat {
            label: qsTr("SCORE")
            value: game.score
        }
        Stat {
            label: qsTr("BEST")
            value: game.best
        }
    }

    PadButton {
        anchors {
            left: parent.left
            leftMargin: 20
            verticalCenter: header.verticalCenter
        }
        width: 44
        height: 44
        label: "↻"
        onActivated: game.restart()
    }

    PadButton {
        anchors {
            right: parent.right
            rightMargin: 20
            verticalCenter: header.verticalCenter
        }
        width: 44
        height: 44
        label: game.paused ? "▶" : "❚❚"
        onActivated: game.togglePause()
    }

    // The board is centered in the space between the header and the D-pad
    Item {
        id: playArea
        anchors {
            top: header.bottom
            bottom: pad.top
            left: parent.left
            right: parent.right
        }

        Rectangle {
            id: board

            readonly property int cell: Math.floor(Math.min(playArea.width - 32, playArea.height)
                                                   / game.columns)

            anchors.centerIn: parent
            width: cell * game.columns
            height: cell * game.rows
            color: "#1b2033"
            radius: 10
            border {
                color: "#2c3453"
                width: 1
            }

            Repeater {
                model: game.columns * game.rows
                Rectangle {
                    required property int index
                    readonly property int column: index % game.columns
                    readonly property int row: Math.floor(index / game.columns)
                    x: column * board.cell
                    y: row * board.cell
                    width: board.cell
                    height: board.cell
                    color: (column + row) % 2 ? "#1f2539" : "transparent"
                }
            }

            // The snake is a chain of circles joined by connectors. It gets thinner towards
            // the tail, and its scales alternate in brightness.
            readonly property var body: game.snake

            function segSize(i) {
                return cell * (i === 0 ? 0.98 : 0.86 - 0.36 * i / body.length)
            }

            function segColor(i) {
                return Qt.hsla(0.36, 0.6, i === 0 ? 0.7
                                                  : 0.55 - 0.15 * i / body.length + (i % 2 ? 0.05 : 0), 1)
            }

            Repeater {
                model: board.body
                Item {
                    id: segment
                    required property var modelData
                    required property int index
                    // The next segment towards the tail (undefined for the tail itself)
                    readonly property var next: board.body[index + 1]
                    readonly property int dx: next ? next.x - modelData.x : 0
                    readonly property int dy: next ? next.y - modelData.y : 0
                    readonly property color shade: board.segColor(index)
                    x: modelData.x * board.cell
                    y: modelData.y * board.cell
                    width: board.cell
                    height: board.cell

                    // The joint to the next segment (not across the walls)
                    Rectangle {
                        readonly property real thickness: board.segSize(segment.index + 1)
                        visible: Math.abs(segment.dx) + Math.abs(segment.dy) === 1
                        x: segment.dx ? (segment.dx > 0 ? 1 : -1) * board.cell / 2
                                      : (board.cell - thickness) / 2
                        y: segment.dy ? (segment.dy > 0 ? 1 : -1) * board.cell / 2
                                      : (board.cell - thickness) / 2
                        width: segment.dx ? board.cell : thickness
                        height: segment.dy ? board.cell : thickness
                        color: segment.shade
                    }

                    Rectangle {
                        anchors.centerIn: parent
                        width: board.segSize(segment.index)
                        height: width
                        radius: width / 2
                        color: segment.shade
                    }
                }
            }

            // The eyes and the tongue of the head, turned in the direction of travel
            Item {
                id: head

                // Also correct when the snake has just come through a wall
                function direction(d) {
                    return d > 1 ? -1 : d < -1 ? 1 : d
                }

                x: board.body[0].x * board.cell
                y: board.body[0].y * board.cell
                width: board.cell
                height: board.cell
                rotation: Math.atan2(direction(board.body[0].y - board.body[1].y),
                                     direction(board.body[0].x - board.body[1].x)) * 180 / Math.PI

                Repeater {
                    model: [-1, 1]
                    Rectangle {
                        required property int modelData
                        x: board.cell * 0.52
                        y: board.cell * (0.5 + 0.22 * modelData) - height / 2
                        width: board.cell * 0.26
                        height: width
                        radius: width / 2
                        color: "white"

                        Rectangle {
                            x: parent.width * 0.4
                            y: (parent.height - height) / 2
                            width: parent.width * 0.5
                            height: width
                            radius: width / 2
                            color: "#12151f"
                        }
                    }
                }

                Item {
                    x: board.cell * 0.92
                    y: board.cell / 2
                    opacity: 0

                    // The tongue flicks out now and then
                    SequentialAnimation on opacity {
                        loops: Animation.Infinite
                        PauseAnimation { duration: 1600 }
                        NumberAnimation { to: 1; duration: 80 }
                        PauseAnimation { duration: 250 }
                        NumberAnimation { to: 0; duration: 80 }
                    }

                    Rectangle {
                        y: -1
                        width: board.cell * 0.4
                        height: 2
                        color: "#ff5c6c"
                    }
                    Rectangle {
                        x: board.cell * 0.4 - 1
                        y: -1
                        width: board.cell * 0.2
                        height: 2
                        color: "#ff5c6c"
                        transformOrigin: Item.Left
                        rotation: 30
                    }
                    Rectangle {
                        x: board.cell * 0.4 - 1
                        y: -1
                        width: board.cell * 0.2
                        height: 2
                        color: "#ff5c6c"
                        transformOrigin: Item.Left
                        rotation: -30
                    }
                }
            }

            Item {
                x: game.food.x * board.cell
                y: game.food.y * board.cell
                width: board.cell
                height: board.cell
                visible: game.food.x >= 0

                Rectangle {
                    anchors.centerIn: parent
                    width: board.cell - 6
                    height: width
                    radius: width / 2
                    color: "#ff5c6c"

                    SequentialAnimation on scale {
                        loops: Animation.Infinite
                        NumberAnimation { to: 0.8; duration: 500; easing.type: Easing.InOutSine }
                        NumberAnimation { to: 1.0; duration: 500; easing.type: Easing.InOutSine }
                    }
                }
            }

            Text {
                anchors {
                    bottom: parent.bottom
                    bottomMargin: 12
                    horizontalCenter: parent.horizontalCenter
                }
                visible: !game.playing && !game.over && !game.paused
                color: root.dimColor
                font.pixelSize: 16
                text: qsTr("Tap an arrow to start")
            }

            Rectangle {
                anchors.fill: parent
                radius: board.radius
                color: "#e612151f"
                visible: game.over || game.paused

                Column {
                    anchors.centerIn: parent
                    spacing: 16

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        color: root.textColor
                        font.pixelSize: 30
                        font.bold: true
                        text: game.won ? qsTr("You win!")
                                       : game.over ? qsTr("Game over") : qsTr("Paused")
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        color: root.dimColor
                        font.pixelSize: 18
                        text: qsTr("Score %1").arg(game.score)
                    }
                    PadButton {
                        anchors.horizontalCenter: parent.horizontalCenter
                        width: 148
                        height: 48
                        baseColor: "#3f9d5a"
                        visible: game.paused
                        label: qsTr("Continue")
                        onActivated: game.togglePause()
                    }
                    PadButton {
                        anchors.horizontalCenter: parent.horizontalCenter
                        width: 148
                        height: 48
                        baseColor: game.over ? "#3f9d5a" : "#262d45"
                        label: game.over ? qsTr("Play again") : qsTr("New game")
                        onActivated: game.restart()
                    }
                }
            }
        }
    }

    // On-screen D-pad for touch devices
    Item {
        id: pad
        anchors {
            bottom: parent.bottom
            bottomMargin: 24 + root.SafeArea.margins.bottom
            horizontalCenter: parent.horizontalCenter
        }
        width: 3 * root.padSize + 2 * root.padGap
        height: width

        PadButton {
            x: root.padSize + root.padGap
            label: "▲"
            onActivated: game.turn("up")
        }
        PadButton {
            y: root.padSize + root.padGap
            label: "◀"
            onActivated: game.turn("left")
        }
        PadButton {
            x: 2 * (root.padSize + root.padGap)
            y: root.padSize + root.padGap
            label: "▶"
            onActivated: game.turn("right")
        }
        PadButton {
            x: root.padSize + root.padGap
            y: 2 * (root.padSize + root.padGap)
            label: "▼"
            onActivated: game.turn("down")
        }
    }
}
