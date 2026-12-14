"""Ejecutar con PYTHONPATH apuntando a JMR-valuation y a la raíz de la app."""
import unittest
from unittest.mock import patch
from scripts import screener_mundial as s


class Mercado(unittest.TestCase):
    def setUp(self):
        self.item = ['ABC.L','ABC','LSE','GBP','Industrials','UK']
        values = dict(revenue=1000,ebit=200,da=30,diluted_shares_avg=100,long_term_debt=100,
                      cash=50,equity=400,net_income=150,operating_cash_flow=200,capex=-50,
                      tax_expense=40,pretax_income=190)
        self.rows = {f'{y}-12-31':{k:(v*1000000,'GBP') for k,v in values.items()} for y in range(2020,2026)}

    def test_complete(self):
        chart = dict(meta=dict(currency='GBp',regularMarketTime=1780000000,regularMarketPrice=1200),
                     timestamp=[1780000000],indicators=dict(quote=[dict(close=[1200])]))
        with patch.object(s,'annual',return_value=self.rows),patch.object(s,'fetch',return_value={'chart':{'result':[chart]}}):
            r=s.evaluate(self.item)
        self.assertEqual(r['valuation']['price'],12)
        self.assertEqual(r['valuation']['pe'],8)
        self.assertEqual(r['metrics']['fcf_positive_last_5y'],5)
        self.assertEqual(r['metrics']['years'],6)

    def test_incomplete(self):
        self.rows.pop('2021-12-31')
        with patch.object(s,'annual',return_value=self.rows):
            self.assertEqual(s.evaluate(self.item)['tier'],'Historia insuficiente')

    def test_share_units(self):
        for row in self.rows.values():
            row["diluted_shares_avg"]=(100,"GBP")
        chart = dict(meta=dict(currency="GBP"))
        with patch.object(s,"annual",return_value=self.rows),patch.object(s,"fetch",return_value={"chart":{"result":[chart]}}):
            self.assertIn("escala",s.evaluate(self.item)["error"])

    def test_currency(self):
        with self.assertRaises(ValueError):
            s.series_for('AAA','A',self.rows,'USD')

if __name__ == "__main__":
    unittest.main()
