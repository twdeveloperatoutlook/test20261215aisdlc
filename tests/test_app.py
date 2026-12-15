import unittest

from app import app, bmi_guidance


class BmiAppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_initial_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("了解自己的<br><em>健康狀況。</em>", page)
        self.assertIn("計算你的 BMI", page)

    def test_calculation_and_advice(self):
        response = self.client.post("/", data={"height": "170", "weight": "65"})
        page = response.get_data(as_text=True)
        self.assertIn("22.5", page)
        self.assertIn("健康體位", page)
        self.assertIn("維持均衡飲食", page)
        self.assertIn('<h2 id="result-title">給你的健康建議</h2>', page)

    def test_personalized_advice_for_each_category(self):
        for weight, category, advice in [
            ("50", "體重過輕", "留意是否攝取足夠且均衡的營養"),
            ("65", "健康體位", "維持均衡飲食與規律運動"),
            ("75", "體重過重", "可從減少含糖飲料"),
            ("85", "肥胖", "建議與醫師或營養師討論"),
        ]:
            with self.subTest(category=category):
                response = self.client.post(
                    "/", data={"name": " 王小明 ", "height": "170", "weight": weight}
                )
                page = response.get_data(as_text=True)
                self.assertEqual(response.status_code, 200)
                self.assertIn('<h2 id="result-title">給王小明的健康建議</h2>', page)
                self.assertIn(f"<strong>{category}</strong>", page)
                self.assertIn(advice, page)

    def test_blank_name_uses_generic_advice(self):
        response = self.client.post(
            "/", data={"name": "   ", "height": "170", "weight": "65"}
        )
        page = response.get_data(as_text=True)
        self.assertIn('<h2 id="result-title">給你的健康建議</h2>', page)
        self.assertIn("維持均衡飲食", page)

    def test_name_in_advice_is_escaped(self):
        response = self.client.post(
            "/", data={"name": "<script>alert(1)</script>", "height": "170", "weight": "65"}
        )
        page = response.get_data(as_text=True)
        self.assertNotIn("<script>", page)
        self.assertIn(
            '<h2 id="result-title">給&lt;script&gt;alert(1)&lt;/script&gt;的健康建議</h2>',
            page,
        )

    def test_taiwan_adult_thresholds(self):
        for bmi, category in [
            (18.4, "體重過輕"),
            (18.5, "健康體位"),
            (23.9, "健康體位"),
            (24.0, "體重過重"),
            (26.9, "體重過重"),
            (27.0, "肥胖"),
        ]:
            with self.subTest(bmi=bmi):
                self.assertEqual(bmi_guidance(bmi)["label"], category)

    def test_invalid_fields_do_not_produce_result(self):
        for height, weight in [("", "65"), ("0", "65"), ("abc", "65"), ("170", "-2"), ("inf", "65"), ("170", "nan"), ("1e-300", "65"), ("1e308", "65"), ("1", "1e308")]:
            with self.subTest(height=height, weight=weight):
                response = self.client.post("/", data={"height": height, "weight": weight})
                page = response.get_data(as_text=True)
                self.assertEqual(response.status_code, 200)
                self.assertIn('aria-invalid="true"', page)
                self.assertNotIn("YOUR RESULT", page)
                self.assertNotIn('id="result-title"', page)

    def test_input_is_escaped(self):
        response = self.client.post("/", data={"height": '<script>alert(1)</script>', "weight": "65"})
        page = response.get_data(as_text=True)
        self.assertNotIn("<script>", page)
        self.assertIn("請輸入大於 0", page)


if __name__ == "__main__":
    unittest.main()
