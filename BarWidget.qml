// Omarchy Hangman — bar widget stub.
//
// The game itself is a terminal program (omarchy_hangman/ + scripts/launch.sh).
// This widget is only a launcher tile for the bar: clicking it should run
// scripts/launch.sh. Wire the click to your shell's process launcher if your
// Omarchy version needs a different call than Quickshell's execDetached.
import QtQuick
import Quickshell

Item {
    id: root
    implicitWidth: label.implicitWidth + 16
    implicitHeight: 28

    Text {
        id: label
        anchors.centerIn: parent
        text: "Hangman"
        color: "#1a1a1a"
    }

    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: Quickshell.execDetached(["bash", "-lc",
            "exec \"$HOME/.config/omarchy/plugins/io.github.sumoward.hangman/scripts/launch.sh\""])
    }
}
