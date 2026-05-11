import pandas as pd
import numpy as np
import os

file_path = 'data/Database.xlsx'

# Lire tout le fichier sans en-tête
df_raw = pd.read_excel(file_path, header=None)

# Trouver la ligne qui contient "PRECTOTCORR" (premier paramètre)
start_idx = None
for i, row in df_raw.iterrows():
    if row.astype(str).str.contains('PRECTOTCORR').any():
        start_idx = i
        break

if start_idx is None:
    raise ValueError("Impossible de trouver les données climatiques")

# Paramètres d'intérêt
params = ['PRECTOTCORR', 'T2M', 'RH2M', 'T2M_MAX']
data_rows = []

for i in range(start_idx, len(df_raw)):
    row = df_raw.iloc[i]
    first_cell = str(row[0]).strip()
    if first_cell in params:
        # Prendre les 14 premières colonnes (PARAMETER, YEAR, JAN..DEC)
        values = []
        for j in range(14):  # indices 0 à 13
            val = row[j]
            if j >= 2:  # mois → convertir en float
                try:
                    val = float(val)
                except:
                    val = np.nan
            values.append(val)
        data_rows.append(values)

# Créer DataFrame avec 14 colonnes
columns = ['PARAMETER', 'YEAR', 'JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
df_clim = pd.DataFrame(data_rows, columns=columns)

print("Données climatiques chargées :", df_clim.shape)

# Pivoter les données
records = []
for param in params:
    sub = df_clim[df_clim['PARAMETER'] == param]
    for _, row in sub.iterrows():
        year = int(row['YEAR'])
        for month in columns[2:]:  # JAN, FEB, ..., DEC
            val = row[month]
            if pd.notna(val) and val != -999:
                records.append([year, month, param, val])

df_long = pd.DataFrame(records, columns=['year','month','parameter','value'])
df_wide = df_long.pivot_table(index=['year','month'], columns='parameter', values='value').reset_index()
df_wide.columns.name = None

# Conversion unités
df_wide['PRECTOTCORR'] = df_wide['PRECTOTCORR'] * 25.4 * 30
for col in ['T2M', 'T2M_MAX']:
    df_wide[col] = (df_wide[col] - 32) * 5 / 9

# Agrégation printemps/été
spring = df_wide[df_wide['month'].isin(['MAR','APR','MAY'])].groupby('year').agg(
    spring_temp=('T2M','mean'),
    spring_rain=('PRECTOTCORR','sum'),
    spring_hum=('RH2M','mean')
).reset_index()

summer = df_wide[df_wide['month'].isin(['JUN','JUL','AUG'])].groupby('year').agg(
    summer_temp_max=('T2M_MAX','max'),
    summer_heat_days=('T2M_MAX', lambda x: (x > 35).sum())
).reset_index()

clim_features = spring.merge(summer, on='year')

# NDVI
df_ndvi = pd.read_csv('data/NDVI_Sous massa - ndvi_souss_massa_1995_2025.csv')
ndvi_annual = df_ndvi.groupby('Année')['NDVI_moyen'].mean().reset_index()
ndvi_annual.columns = ['year', 'ndvi_mean']

# Production
df_prod = pd.read_csv('data/production_oranges_souss_massa.csv')
df_prod.columns = ['year', 'production_t_ha']

# Fusion finale
df_final = clim_features.merge(ndvi_annual, on='year', how='left')
df_final = df_final.merge(df_prod, on='year', how='inner')

os.makedirs('data/processed', exist_ok=True)
df_final.to_csv('data/processed/features.csv', index=False)
print("✅ features.csv créé avec succès")
print(f"Nombre d'années fusionnées : {len(df_final)}")