import pandas as pd
import mlflow
import mlflow.sklearn

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import numpy as np

# Configuration MLflow
mlflow.set_tracking_uri("file:/app/data/ml/mlruns")
mlflow.set_experiment("PFA_Smart_Pricing")

# Lecture Gold
df = pd.read_parquet("/app/data/gold/fact_orders")

# Features temporelles
df["order_date"] = pd.to_datetime(df["order_date"])
df["month"] = df["order_date"].dt.month
df["dayofweek"] = df["order_date"].dt.dayofweek

# Variables ML
features = ["product", "country", "quantity", "month", "dayofweek"]
target = "price"

df = df.dropna(subset=features + [target])

X = df[features]
y = df[target]

categorical_features = ["product", "country"]
numeric_features = ["quantity", "month", "dayofweek"]

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ("num", "passthrough", numeric_features)
    ]
)

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    max_depth=10
)

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

with mlflow.start_run(run_name="RandomForest_Smart_Pricing"):
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    mlflow.log_param("model", "RandomForestRegressor")
    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 10)

    mlflow.log_metric("RMSE", rmse)
    mlflow.log_metric("MAE", mae)
    mlflow.log_metric("R2", r2)

    mlflow.sklearn.log_model(pipeline, "smart_pricing_model")

    results = X_test.copy()
    results["real_price"] = y_test.values
    results["predicted_price"] = predictions
    results["error"] = results["real_price"] - results["predicted_price"]

    results.to_parquet("/app/data/ml/predictions", index=False)

    print("✅ Smart Pricing terminé avec succès")
    print(f"RMSE : {rmse}")
    print(f"MAE  : {mae}")
    print(f"R2   : {r2}")