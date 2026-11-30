pragma Singleton
import QtQuick

QtObject {
    property bool confirmations: true

    signal confirmRequested(string title, string text, string okLabel, bool danger, var callback)
    signal promptRequested(string title, string placeholder, string initial, var callback)

    function confirm(title, text, okLabel, danger, callback) {
        if (!confirmations) {
            if (callback)
                callback()
            return
        }
        confirmRequested(title, text, okLabel, danger, callback)
    }

    function prompt(title, placeholder, initial, callback) {
        promptRequested(title, placeholder, initial, callback)
    }
}
