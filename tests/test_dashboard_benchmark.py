import unittest
from app import app, ROOT
from evaluation.backtest import load_prices
from evaluation.walk_forward import walk_forward


class DashboardBenchmarkTests(unittest.TestCase):
    def test_independent_benchmark_is_rendered(self):
        benchmark = walk_forward(load_prices(ROOT / "data/demo_prices.csv"))
        with app.test_client() as client:
            for window in (2, 3, 5):
                response = client.get("/", query_string={"window": window})
                self.assertEqual(response.status_code, 200)
                page = response.get_data(as_text=True)
                self.assertIn("Independent regression benchmark (synthetic)", page)
                self.assertIn(f"Window {benchmark['window']} selected using validation MAE only", page)
                self.assertIn("linear regression", page)
                self.assertIn(f"{benchmark['metrics']['linear_regression']['mae']:.3f}", page)

    def test_invalid_window_does_not_render_benchmark(self):
        with app.test_client() as client:
            response = client.get("/?window=99")
            self.assertEqual(response.status_code, 400)
            self.assertNotIn("Independent regression benchmark", response.get_data(as_text=True))
