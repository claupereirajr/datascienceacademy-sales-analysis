import unittest
import pandas as pd
import numpy as np
import sys
import os

# Add src to the path so we can import dashboard_utils
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import dashboard_utils

class TestDashboardUtils(unittest.TestCase):
    
    def setUp(self):
        # Create a sample dataframe that mimics the dataset structure
        self.raw_data = pd.DataFrame({
            'ID_Pedido': ['CA-2012-1', 'SG-2013-2', 'IN-2011-3', 'IN-2012-4'],
            'Data_Pedido': ['31-07-2012', '05-11-2013', '07-11-2011', '14-04-2012'],
            'Segmento': ['Consumidor', 'Consumidor', 'Corporativo', 'Home Office'],
            'Pais': ['United States', 'Senegal', 'New Zealand', 'New Zealand'],
            'Categoria': ['Tecnologia', 'Tecnologia', 'Moveis', 'Moveis'],
            'SubCategoria': ['Accessories', 'Copiers', 'Chairs', 'Tables'],
            'Total_Vendas': ['2309,65', '2832,96', '1822,08', '5244,84'],
            'Quantidade': [7, 8, 4, 6],
            'Desconto': ['0,1', '0', '0,2', '0,35'],
            'Lucro': ['762,18', '311,52', '564,84', '-96,54'],
            'Prioridade': ['Critico', 'Critico', 'Alto', 'Alto']
        })

    def test_clean_data(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        
        # Test numerical columns cleaning
        self.assertEqual(cleaned.loc[0, 'Total_Vendas'], 2309.65)
        self.assertEqual(cleaned.loc[1, 'Desconto'], 0.0)
        self.assertEqual(cleaned.loc[2, 'Desconto'], 0.2)
        self.assertEqual(cleaned.loc[3, 'Lucro'], -96.54)
        
        # Test date and year parsing
        self.assertEqual(cleaned.loc[0, 'Ano'], 2012)
        self.assertEqual(cleaned.loc[1, 'Ano'], 2013)
        self.assertEqual(cleaned.loc[2, 'Ano'], 2011)

    def test_filter_data(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        
        # Test filtering by year
        filt_year = dashboard_utils.filter_data(cleaned, year=2012)
        self.assertEqual(len(filt_year), 2)
        self.assertTrue((filt_year['Ano'] == 2012).all())
        
        # Test filtering by segment
        filt_seg = dashboard_utils.filter_data(cleaned, segment='Consumidor')
        self.assertEqual(len(filt_seg), 2)
        self.assertTrue((filt_seg['Segmento'] == 'Consumidor').all())
        
        # Test filtering by country
        filt_country = dashboard_utils.filter_data(cleaned, country='New Zealand')
        self.assertEqual(len(filt_country), 2)
        self.assertTrue((filt_country['Pais'] == 'New Zealand').all())
        
        # Test combined filtering
        filt_comb = dashboard_utils.filter_data(cleaned, year=2012, country='New Zealand')
        self.assertEqual(len(filt_comb), 1)
        self.assertEqual(filt_comb.iloc[0]['ID_Pedido'], 'IN-2012-4')
        
        # Test bypass filters (All / Todos / None)
        filt_all = dashboard_utils.filter_data(cleaned, year='All', segment='Todos', country=None)
        self.assertEqual(len(filt_all), 4)

    def test_get_total_sales(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        total = dashboard_utils.get_total_sales(cleaned)
        expected = 2309.65 + 2832.96 + 1822.08 + 5244.84
        self.assertAlmostEqual(total, expected)

    def test_get_sales_by_category(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        res = dashboard_utils.get_sales_by_category(cleaned)
        
        # We expect 2 categories with count 2 each
        self.assertEqual(len(res), 2)
        self.assertTrue('Tecnologia' in res['Categoria'].values)
        self.assertTrue('Moveis' in res['Categoria'].values)
        self.assertEqual(res[res['Categoria'] == 'Tecnologia']['Vendas'].values[0], 2)
        self.assertEqual(res[res['Categoria'] == 'Moveis']['Vendas'].values[0], 2)

    def test_get_sales_by_country_priority(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        res = dashboard_utils.get_sales_by_country_priority(cleaned)
        
        # New Zealand has 2 sales (both Alto priority)
        nz_alto = res[(res['Pais'] == 'New Zealand') & (res['Prioridade'] == 'Alto')]['Vendas'].values[0]
        self.assertEqual(nz_alto, 2)
        
        # United States has 1 sale (Critico priority)
        us_crit = res[(res['Pais'] == 'United States') & (res['Prioridade'] == 'Critico')]['Vendas'].values[0]
        self.assertEqual(us_crit, 1)

    def test_get_avg_discount_by_subcategory(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        res = dashboard_utils.get_avg_discount_by_subcategory(cleaned)
        
        # Tables avg discount is 0.35
        tables_disc = res[res['SubCategoria'] == 'Tables']['Desconto_Medio'].values[0]
        self.assertAlmostEqual(tables_disc, 0.35)
        
        # Accessories avg discount is 0.1
        acc_disc = res[res['SubCategoria'] == 'Accessories']['Desconto_Medio'].values[0]
        self.assertAlmostEqual(acc_disc, 0.1)

    def test_get_avg_sales_by_country(self):
        cleaned = dashboard_utils.clean_data(self.raw_data)
        res = dashboard_utils.get_avg_sales_by_country(cleaned)
        
        # New Zealand sales average: (1822.08 + 5244.84) / 2 = 3533.46
        nz_avg = res[res['Pais'] == 'New Zealand']['Vendas_Media'].values[0]
        self.assertAlmostEqual(nz_avg, 3533.46)

if __name__ == '__main__':
    unittest.main()
