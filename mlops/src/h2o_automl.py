"""TP 6 - etape 2 : AutoML H2O (regression) puis enregistrement du meilleur modele dans MLflow."""
import h2o
import mlflow
import mlflow.h2o
import pandas as pd
from h2o.automl import H2OAutoML
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

from config import CIBLE, FICHIER_DONNEES, URI

h2o.init(url="http://127.0.0.1:54321")                       # la plateforme du terminal 1
df = pd.read_csv(FICHIER_DONNEES)
tr, te = train_test_split(df, test_size=0.25, random_state=42)   # meme decoupage que les TP 1 a 5
htr = h2o.H2OFrame(tr, destination_frame="prix_train")
hte = h2o.H2OFrame(te, destination_frame="prix_test")
for f in (htr, hte):
    for c in ("product", "country"):
        f[c] = f[c].asfactor()                               # variables categorielles
aml = H2OAutoML(max_models=10, seed=42,                      # budget en modeles : reproductible
                exclude_algos=["DeepLearning"],              # non reproductible par defaut
                sort_metric="RMSE")                          # regression : on trie sur l'erreur
aml.train(y=CIBLE, training_frame=htr)
print("projet AutoML :", aml.project_name)                   # pour le retrouver dans H2O Flow
lb = aml.leaderboard.as_data_frame()
print(lb[["model_id", "rmse", "mae"]].head(8).to_string(index=False))
pred = aml.leader.predict(hte).as_data_frame()["predict"]
r2, mae = r2_score(te[CIBLE], pred), mean_absolute_error(te[CIBLE], pred)
print("modele retenu :", aml.leader.model_id, "| R2 test =", round(r2, 4), "| MAE =", round(mae, 2))

mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tp6-automl-deploiement")
with mlflow.start_run(run_name="h2o-automl-10-modeles"):
    mlflow.log_params({"outil": "h2o", "max_models": 10, "modele": aml.leader.model_id})
    mlflow.log_metrics({"r2": r2, "mae": mae})
    mlflow.h2o.log_model(aml.leader, name="model", input_example=te.drop(columns=CIBLE).head(3),
                         registered_model_name="prix-h2o")
