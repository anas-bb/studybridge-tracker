from streamlit.testing.v1 import AppTest


def test_preview():
    app = AppTest.from_file("demo.py").run()
    assert not app.exception
    assert app.metric[0].value == "5 h 45 min"
    app.button[0].click().run()
    assert app.metric[0].value == "6 h 15 min"
    app.radio[1].set_value("Python").run()
    assert app.metric[0].value == "3 h"
    app.button[1].click().run()
    assert app.metric[1].value == "9"
    app.text_input[0].set_value("SQL")
    app.button[2].click().run()
    assert app.metric[1].value == "10"
    app.radio[0].set_value("EN").run()
    assert app.metric[1].label == "Sessions"
    assert not app.exception
    assert AppTest.from_file("demo.py").run().metric[1].value == "9"
