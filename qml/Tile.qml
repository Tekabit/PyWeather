import QtQuick
import QtQuick.Controls
import QtQuick.Effects

// Reusable QML object for content tiles
Pane {
    id: root

    property real radius: 16
    property color color: Qt.alpha("dimgrey", 0.9) // 20% transparent

    padding: 16

    background: Rectangle {
        id: bgRect
        radius: root.radius
        color: root.color

        // Drop shadow
        layer.enabled: true
        layer.effect: MultiEffect {
            shadowBlur: 1.0
            shadowEnabled: true
            shadowColor: Qt.alpha("black", 0.8)
            shadowVerticalOffset: 6
        }
    }
}
