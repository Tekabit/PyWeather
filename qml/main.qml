import QtQuick
import QtQuick.Controls

ApplicationWindow {
    // windows are hidden by default
    visible: true
    width: 1000
    height: 700
    title: "PyWeather"

    // background image
    background: Image {
        source: "../images/clouds_and_sky.jpg"
        fillMode: Image.PreserveAspectCrop
    }

    // makes all label text white
    palette.windowText: "white"

    Column {
        anchors.centerIn: parent
        width: 800
        spacing: 16

        Tile {
            id: searchTile
            width: parent.width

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
                    anchors.verticalCenter: locationInput.verticalCenter
                    text: "Search"
                    onClicked: weather.fetchWeather(locationInput.text)
                }
            }
        }

        Row {
            width: parent.width
            spacing: 16

            Tile {
                id: weatherTile
                width: (parent.width - parent.spacing) / 2
                height: 260

                Column {
                    width: parent.width
                    spacing: 12

                    Label {
                        text: weather.locationName || "--"
                        font.pixelSize: 24
                    }

                    Label {
                        text: `Temperature: ${weather.temperature || "--"}`
                    }

                    Label {
                        text: `Conditions: ${weather.weatherDescription || "--"}`
                    }

                    Label {
                        width: parent.width
                        text: weather.message
                        wrapMode: Text.Wrap
                    }
                }
            }

            Tile {
                width: weatherTile.width
                height: weatherTile.height
            }
        }
    }
}
