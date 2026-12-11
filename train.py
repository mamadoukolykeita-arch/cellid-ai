"""Entraîne et évalue le module IA. Usage : python train.py"""
import json, time
import numpy as np, joblib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, classification_report
from cellid.loci import model_frequencies
from cellid.simulate import CLASSES, make_dataset, sim_a, sim_b, perturbed_population
from cellid.features import featurize, FEATURES
from cellid.analysis import rule_class

t0 = time.time()
F = model_frequencies()                                   # fréquences de référence utilisées par l'analyse
rngp = np.random.default_rng(11); FB = perturbed_population(F, rngp)   # population "réelle" du simulateur B
N = 1500
print("Génération des jeux de données…")
Xa, ya, ra = featurize(make_dataset(sim_a, F, N, 1), F)            # entraînement A
Xat, yat, rat = featurize(make_dataset(sim_a, F, 300, 2), F)       # test interne A
Xbt, ybt, rbt = featurize(make_dataset(sim_b, FB, 300, 3), F)      # test EXTERNE B (autre population, autre modèle)
Xbtr, ybtr, _ = featurize(make_dataset(sim_b, FB, N, 4), F)        # entraînement B (pour comparaison)
print(f"  prêt en {time.time()-t0:.0f} s")

def models():
    return {"Régression logistique": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
            "Forêt aléatoire": RandomForestClassifier(300, random_state=0, n_jobs=-1)}

def ev(y, p): return {"accuracy": round(accuracy_score(y, p), 4), "macro_f1": round(f1_score(y, p, average="macro"), 4)}

out = {"règles": {"test_A": ev(yat, [rule_class(r) for r in rat]), "test_B": ev(ybt, [rule_class(r) for r in rbt])}}
cv = StratifiedKFold(5, shuffle=True, random_state=0)
fitted = {}
for name, m in models().items():
    cvs = cross_val_score(m, Xa, ya, cv=cv, scoring="accuracy")
    m.fit(Xa, ya); fitted[name] = m
    out[name] = {"validation_croisée_A": {"moyenne": round(cvs.mean(), 4), "écart_type": round(cvs.std(), 4)},
                 "test_A": ev(yat, m.predict(Xat)), "test_B_externe": ev(ybt, m.predict(Xbt))}
    mb = models()[name].fit(np.vstack([Xa, Xbtr]), np.concatenate([ya, ybtr]))
    out[name]["entraîné_A+B → test_B"] = ev(ybt, mb.predict(Xbt))
rf = fitted["Forêt aléatoire"]
out["rapport_RF_test_B"] = classification_report(ybt, rf.predict(Xbt), output_dict=True, zero_division=0)
json.dump(out, open("results/metrics.json", "w"), ensure_ascii=False, indent=1)
joblib.dump({"model": rf, "features": FEATURES, "classes": list(rf.classes_)}, "results/model_rf.joblib")

# Figures
SHORT = {'same':'Identique','degraded':'Dégradé','mutation':'Mutation','different':'Différent','parent_child':'Parent-enfant','contaminated':'Contaminé'}
fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
for a, (X, y, t) in zip(ax, [(Xat, yat, "Test interne (simulateur A)"), (Xbt, ybt, "Test externe (simulateur B)")]):
    cm = confusion_matrix(y, rf.predict(X), labels=CLASSES); cmn = cm / cm.sum(1, keepdims=True)
    a.imshow(cmn, cmap="Greens", vmin=0, vmax=1); a.set_title(t + "\nForêt aléatoire")
    a.set_xticks(range(6)); a.set_yticks(range(6)); a.set_xticklabels([SHORT[c] for c in CLASSES], rotation=40, ha="right", fontsize=8)
    a.set_yticklabels([SHORT[c] for c in CLASSES], fontsize=8); a.set_xlabel("Prédit"); a.set_ylabel("Réel")
    for i in range(6):
        for j in range(6): a.text(j, i, f"{cmn[i,j]*100:.0f}", ha="center", va="center", fontsize=8, color="white" if cmn[i, j] > .6 else "black")
plt.tight_layout(); plt.savefig("results/confusion_matrices.png", dpi=130); plt.close()
imp = rf.feature_importances_; o = np.argsort(imp)
plt.figure(figsize=(7, 4.5)); plt.barh(np.array(FEATURES)[o], imp[o], color="#0f7b5f"); plt.title("Importance des variables (forêt aléatoire)")
plt.tight_layout(); plt.savefig("results/feature_importance.png", dpi=130); plt.close()
print(json.dumps({k: v for k, v in out.items() if k != "rapport_RF_test_B"}, ensure_ascii=False, indent=1))
print(f"Terminé en {time.time()-t0:.0f} s")
