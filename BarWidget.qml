// Omarchy Hangman — bar widget launcher.
//
// Launches scripts/launch.sh with the configured category and difficulty
// settings. Uses readable contrast styling for Omarchy panels.
import QtQuick
import Quickshell

Item {
    id: root
    property var settings: ({})

    implicitWidth: pill.implicitWidth
    implicitHeight: 28

    Rectangle {
        id: pill
        anchors.fill: parent
        implicitWidth: label.implicitWidth + 18
        radius: 6
        color: mouseArea.containsMouse ? "#313244" : "transparent"

        Text {
            id: label
            anchors.centerIn: parent
            text: "Hangman"
            color: "#cdd6f4"
            font.pixelSize: 13
            font.bold: mouseArea.containsMouse
        }

        MouseArea {
            id: mouseArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                var cat = (root.settings && root.settings.category) ? String(root.settings.category) : "any"
                var diff = (root.settings && root.settings.difficulty) ? String(root.settings.difficulty) : "medium"
                Quickshell.execDetached([
                    "bash", "-lc",
                    "exec \"$HOME/.config/omarchy/plugins/io.github.sumoward.hangman/scripts/launch.sh\" --category \"$1\" --difficulty \"$2\"",
                    "--", cat, diff
                ])
            }
        }
    }
}
