from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GridSearchCV


def define_models(random_state=42, n_jobs=1):
    """
    Define los modelos de regresión y sus pipelines.
    """

    pipelines = {
        "Ridge": Pipeline([
            ("scaler", StandardScaler()),
            ("model", Ridge())
        ]),

        "Random Forest": Pipeline([
            ("model", RandomForestRegressor(
                random_state=random_state,
                n_jobs=n_jobs
            ))
        ]),

        "Extra Trees": Pipeline([
            ("model", ExtraTreesRegressor(
                random_state=random_state,
                n_jobs=n_jobs
            ))
        ])
    }

    param_grids = {
        "Ridge": {
            "model__alpha": [0.1, 1, 10, 100]
        },

        "Random Forest": {
            "model__n_estimators": [100, 200],
            "model__max_depth": [None, 20]
        },

        "Extra Trees": {
            "model__n_estimators": [100, 200],
            "model__max_depth": [None, 20]
        }
    }

    return pipelines, param_grids


def train_model(
    model,
    param_grid,
    X_train,
    y_train,
    groups_train,
    cv,
    scoring="neg_root_mean_squared_error"
):
    """
    Ejecuta GridSearchCV utilizando validación cruzada
    agrupada por scaffold.
    """

    search = GridSearchCV(
        estimator=model,
        param_grid=param_grid,
        scoring=scoring,
        cv=cv,
        n_jobs=1,
        refit=True,
        return_train_score=True
    )

    search.fit(
        X_train,
        y_train,
        groups=groups_train
    )

    return search
