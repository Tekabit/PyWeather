import QtQuick
import QtQuick.Controls
import QtQuick.Effects

ApplicationWindow {
    // windows are hidden by default
    visible: true
    width: 600
    height: 500
    title: "PyWeather"

    // background image
    background: Image {
        source: "../images/clouds_and_sky.jpg"
        fillMode: Image.PreserveAspectCrop
    }
    // // blurred background image
    // Image {
    //     id: bg
    //     anchors.fill: parent
    //     source: "../images/clouds_and_sky.jpg"
    //     fillMode: Image.PreserveAspectCrop
    //     visible: false
    // }
    // MultiEffect {
    //     anchors.fill: bg
    //     source: bg
    //     blurEnabled: true
    //     blur: 1
    //     blurMax: 20
    //     autoPaddingEnabled: false
    // }

    // makes all label text white
    palette.windowText: "white"

    Tile {
        anchors.centerIn: parent

        Column {
            padding: 20
            anchors.centerIn: parent
            width: 360
            spacing: 12


            Label {
                text: "Current weather"
                font.pixelSize: 24
            }

            Row {
                spacing: 8
                width: parent.width

                TextField {
                    id: locationInput
                    width: parent.width - searchButton.width - parent.spacing
                    placeholderText: "Enter a city or town"
                    onAccepted: weather.fetchWeather(text)
                }

                Button {
                    id: searchButton
                    text: "Search"
                    onClicked: weather.fetchWeather(locationInput.text)
                }
            }

            Label {
                width: parent.width
                text: weather.message
                wrapMode: Text.Wrap
            }
        }
    }
}
