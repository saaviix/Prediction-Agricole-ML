import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import xgboost as xgb

class OrangePredictor:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None

    def train(self, features_path='data/processed/features.csv'):
        df = pd.read_csv(features_path)
        X = df.drop(['year', 'production_t_ha'], axis=1)
        y = df['production_t_ha']
        self.feature_names = X.columns.tolist()

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        self.model = xgb.XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42)
        self.model.fit(X_train_scaled, y_train)

        r2 = self.model.score(X_test_scaled, y_test)
        print(f"✅ Modèle entraîné, R² test = {r2:.3f}")
        self.save()
        return self

    def save(self, path='data/models/'):
        os.makedirs(path, exist_ok=True)
        joblib.dump(self.model, f'{path}/xgboost_model.pkl')
        joblib.dump(self.scaler, f'{path}/scaler.pkl')
        joblib.dump(self.feature_names, f'{path}/features.pkl')
        print("✅ Modèle sauvegardé dans data/models/")

    def load(self, path='data/models/'):
        self.model = joblib.load(f'{path}/xgboost_model.pkl')
        self.scaler = joblib.load(f'{path}/scaler.pkl')
        self.feature_names = joblib.load(f'{path}/features.pkl')
        print("✅ Modèle chargé")
        return self

    def predict(self, input_dict):
        if self.model is None:
            self.load()
        input_df = pd.DataFrame([input_dict])[self.feature_names]
        input_scaled = self.scaler.transform(input_df)
        return self.model.predict(input_scaled)[0]