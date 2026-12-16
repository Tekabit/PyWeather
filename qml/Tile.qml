import QtQuick
import QtQuick.Controls
import QtQuick.Effects

Pane {
    id: root

    property real radius: 16
    property color tintColor: Qt.alpha("dimgrey", 0.9) // 10% transparent
    property color borderColor: "#26ffffff"

    padding: 16

    background: Rectangle {
        id: bgRect
        radius: root.radius
        color: root.tintColor
        border.color: root.borderColor
        border.width: 1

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
