import QtQuick
import QtQuick.Controls

ApplicationWindow {
    // windows are hidden by default
    visible: true
    width: 1000
    height: 600
    // minimum window size = tile column size + 16px margin
    minimumWidth: content.width + 2 * 16
    minimumHeight: content.height + 2 * 16
    title: "PyWeather"

    // background image
    background: Image {
        source: "../images/clouds_and_sky.jpg"
        fillMode: Image.PreserveAspectCrop
    }

    // makes all label text white
    palette.windowText: "white"

    Column {
        id: content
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
                width: (parent.width - parent.spacing) / 3
                // Height of weather text plus margin
                height: weatherInfo.height + 2 * 16

                Column {
                    id: weatherInfo
                    width: parent.width
                    spacing: 16

                    Label {
                        width: parent.width
                        text: weather.locationName
                        font.pixelSize: 24
                        wrapMode: Text.Wrap
                    }

                    Label {
                        text: weather.temperature
                        font.pixelSize: 20
                    }

                    Label {
                        text: weather.weatherDescription
                        font.pixelSize: 20
                    }

                    Label {
                        width: parent.width
                        text: weather.message
                        wrapMode: Text.Wrap
                    }
                }
            }

            Tile {
                width: weatherTile.width * 2
                height: weatherTile.height
            }
        }
    }
}
