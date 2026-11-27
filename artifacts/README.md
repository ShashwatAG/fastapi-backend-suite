# Model artifact

`insurance_premium_model.pkl` is the model file supplied with the original project files. The pickle metadata identifies scikit-learn 1.6.1, so `requirements.txt` pins that version.

The API expects these model input columns: `bmi`, `age_group`, `lifestyle_risk`, `city_tier`, `income_lpa`, and `occupation`.

**Security:** Python pickle files can execute code when loaded. Only load this artifact if you trust its source. Do not load arbitrary `.pkl` files from the internet. The project tests use a small fake model and do not unpickle the artifact.

The model's training dataset, evaluation metrics, and predictive performance were not included in the supplied files, so this repository does not make accuracy or performance claims.
