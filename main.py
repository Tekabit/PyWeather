import sys

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine


def main():
    app = QGuiApplication(sys.argv)

    engine = QQmlApplicationEngine()
    # connect the UI layers quit function with the app's main quit function, so that both close properly when the user quits the application
    engine.quit.connect(app.quit)
    # load the QML code
    engine.load('main.qml')

    # app.exec() returns the exit code to the calling process in case of errors
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
