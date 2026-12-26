"""Smoke-test Streamlit navigation without opening a browser."""
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

class AppTests(unittest.TestCase):
    def test_pages(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=45).run()
        self.assertFalse(app.exception)
        for page in ["Order and Revenue Analysis","Profitability Analysis","Customer Behaviour",
                     "Delivery Operations","Experiment Analysis","Executive Overview"]:
            app.radio[0].set_value(page).run()
            self.assertFalse(app.exception, str(app.exception))
        app.multiselect[0].set_value(["Hyderabad"]).run()
        app.multiselect[1].set_value([9]).run()
        app.multiselect[2].set_value(["00-03"]).run()
        app.multiselect[3].set_value(["Night"]).run()
        app.multiselect[4].set_value(["control"]).run()
        app.radio[0].set_value("Experiment Analysis").run()
        self.assertFalse(app.exception, str(app.exception))

if __name__ == "__main__":
    unittest.main()
