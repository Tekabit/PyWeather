import QtQuick
import QtQuick.Controls

ApplicationWindow {
    // Windows are hidden by default
    visible: true
    width: 1010
    height: 600
    // Keep an 800 px minimum content width with 16 px margins
    minimumWidth: 800 + 2 * 16
    // Content height plus margins
    minimumHeight: content.height + 2 * 16
    title: "PyWeather"

    // Background image
    background: Image {
        source: "../images/clouds_and_sky.jpg"
        fillMode: Image.PreserveAspectCrop
    }

    // Makes all label text white
    palette.windowText: "white"

    Column {
        id: content
        anchors.centerIn: parent
        width: parent.width - 2 * 16
        spacing: 16

        Tile {
            id: searchTile
            width: parent.width

            Row {
                spacing: 8
                width: parent.width

                TextField {
                    id: locationInput
                    anchors.verticalCenter: searchButton.verticalCenter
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
        }

        Row {
            width: parent.width
            spacing: 16
            visible: weather.message == "Enter a location." ? false : true

            Tile {
                id: weatherTile
                width: (parent.width - parent.spacing) / 4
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
                        font.pixelSize: 24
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
                id: forecastTile
                width: weatherTile.width * 3

                Column {
                    width: parent.width
                    spacing: 12

                    Label {
                        text: "7-Day Forecast"
                        font.pixelSize: 20
                    }

                    Row {
                        id: dailyForecast
                        spacing: 12
                        width: parent.width

                        Repeater {
                            id: dailyForecastRepeater
                            model: weather.forecast

                            Tile {
                                // 'modelData' holds the forecast data for each repeated item
                                required property var modelData

                                width: (dailyForecast.width
                                    - dailyForecast.spacing * (dailyForecastRepeater.count - 1))
                                    / dailyForecastRepeater.count
                                padding: 6
                                shadow: false
                                color: Qt.alpha("grey", 0.5)

                                Column {
                                    width: parent.width

                                    Label {
                                        width: parent.width
                                        height: 36
                                        text: modelData.weekday + "\n" + modelData.date
                                        font.bold: true
                                        horizontalAlignment: Text.AlignHCenter
                                        verticalAlignment: Text.AlignVCenter
                                    }

                                    Label {
                                        width: parent.width
                                        height: 46
                                        text: modelData.weatherDescription
                                        wrapMode: Text.Wrap
                                        horizontalAlignment: Text.AlignHCenter
                                        verticalAlignment: Text.AlignVCenter
                                    }

                                    Label {
                                        width: parent.width
                                        height: 46
                                        text: "Precipitation " + modelData.precipitationProbability
                                        wrapMode: Text.Wrap
                                        horizontalAlignment: Text.AlignHCenter
                                        verticalAlignment: Text.AlignVCenter
                                    }

                                    Label {
                                        width: parent.width
                                        height: 36
                                        text: modelData.maximum + " / " + modelData.minimum
                                        wrapMode: Text.Wrap
                                        horizontalAlignment: Text.AlignHCenter
                                        verticalAlignment: Text.AlignVCenter
                                        font.bold: true
                                        font.pixelSize: 16
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
