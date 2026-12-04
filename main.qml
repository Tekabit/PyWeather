import QtQuick
import QtQuick.Controls

ApplicationWindow {
    // windows are hidden by default
    visible: true
    width: 600
    height: 500
    title: "PyWeather"

    Text {
        anchors.centerIn: parent
        text: "Hello World"
        color: "white"
        font.pixelSize: 24
    }

}
