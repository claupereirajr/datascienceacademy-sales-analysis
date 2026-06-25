import pandas as pd
import numpy as np

def clean_numerical_column(series):
    """
    Cleans a pandas Series representing numeric values formatted as strings with commas.
    """
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    return series.astype(str).str.replace(',', '.').astype(float)

def clean_data(df):
    """
    Loads and cleans the dataset:
    - Replaces comma decimals with dots and parses numeric fields
    - Converts Data_Pedido to datetime and extracts Ano
    """
    df = df.copy()
    
    # Clean numeric columns
    for col in ['Total_Vendas', 'Desconto', 'Lucro']:
        if col in df.columns:
            df[col] = clean_numerical_column(df[col])
            
    # Parse date and extract year
    if 'Data_Pedido' in df.columns:
        df['Data_Pedido'] = pd.to_datetime(df['Data_Pedido'], format='%d-%m-%Y', errors='coerce')
        df['Ano'] = df['Data_Pedido'].dt.year
        
    return df

def filter_data(df, year=None, segment=None, country=None):
    """
    Filters the DataFrame based on Year, Segment, and Country.
    Values like 'All', 'Todos', or None bypass the respective filter.
    """
    filtered = df.copy()
    
    # Filter by Year
    if year is not None:
        year_str = str(year).strip().lower()
        if year_str not in ['all', 'todos', '']:
            try:
                # support both string and numeric year comparison
                filtered = filtered[filtered['Ano'] == int(float(year))]
            except ValueError:
                pass
                
    # Filter by Segment
    if segment is not None:
        segment_str = str(segment).strip().lower()
        if segment_str not in ['all', 'todos', '']:
            filtered = filtered[filtered['Segmento'].str.strip().str.lower() == segment_str]
            
    # Filter by Country
    if country is not None:
        country_str = str(country).strip().lower()
        if country_str not in ['all', 'todos', '']:
            filtered = filtered[filtered['Pais'].str.strip().str.lower() == country_str]
            
    return filtered

def get_total_sales(df):
    """
    Pergunta 1: Qual o valor total vendido?
    """
    if 'Total_Vendas' not in df.columns or df.empty:
        return 0.0
    return float(df['Total_Vendas'].sum())

def get_sales_by_category(df):
    """
    Pergunta 2: Quantas vendas foram realizadas por categoria de produto?
    """
    if df.empty or 'Categoria' not in df.columns:
        return pd.DataFrame(columns=['Categoria', 'Vendas'])
    
    res = df.groupby('Categoria').size().reset_index(name='Vendas')
    return res.sort_values(by='Vendas', ascending=False)

def get_sales_by_country_priority(df):
    """
    Pergunta 3: Quantas vendas foram realizadas por país considerando a prioridade de entrega?
    """
    if df.empty or 'Pais' not in df.columns or 'Prioridade' not in df.columns:
        return pd.DataFrame(columns=['Pais', 'Prioridade', 'Vendas'])
    
    res = df.groupby(['Pais', 'Prioridade']).size().reset_index(name='Vendas')
    return res.sort_values(by=['Pais', 'Vendas'], ascending=[True, False])

def get_avg_discount_by_subcategory(df):
    """
    Pergunta 4: Qual foi a média de desconto nas vendas por subcategoria de produto?
    """
    if df.empty or 'SubCategoria' not in df.columns or 'Desconto' not in df.columns:
        return pd.DataFrame(columns=['SubCategoria', 'Desconto_Medio'])
    
    res = df.groupby('SubCategoria')['Desconto'].mean().reset_index(name='Desconto_Medio')
    return res.sort_values(by='Desconto_Medio', ascending=False)

def get_avg_sales_by_country(df):
    """
    Pergunta 5: Quais países tiveram maior média de valor de venda?
    """
    if df.empty or 'Pais' not in df.columns or 'Total_Vendas' not in df.columns:
        return pd.DataFrame(columns=['Pais', 'Vendas_Media'])
    
    res = df.groupby('Pais')['Total_Vendas'].mean().reset_index(name='Vendas_Media')
    return res.sort_values(by='Vendas_Media', ascending=False)
