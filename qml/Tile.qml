import QtQuick
import QtQuick.Controls
import QtQuick.Effects

// Reusable QML object for content tiles
Pane {
    id: root

    property real radius: 16
    property color tintColor: Qt.alpha("grey", 0.8) // 20% transparent

    padding: 16

    background: Rectangle {
        id: bgRect
        radius: root.radius
        color: root.tintColor

        // Drop shadow
        layer.enabled: true
        layer.effect: MultiEffect {
            shadowEnabled: true
            shadowColor: "#99000000"
            shadowBlur: 0.8
            shadowVerticalOffset: 6
            shadowHorizontalOffset: 0
        }
    }
}
