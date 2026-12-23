"""Turn the trained Keras model into a small numpy file, so the server does not need TensorFlow (run after retraining)."""
import json
import pickle

import h5py
import numpy as np

D = "disease-prediction-service/data/models"
weights = {}
with h5py.File(f"{D}/disease_prediction_model.h5") as f:
    def visit(name, item):
        if isinstance(item, h5py.Dataset):
            layer, kind = name.split("/")[-2:]
            weights[f"{layer}.{kind.split(':')[0]}"] = item[()].astype("float32")
    f["model_weights"].visititems(visit)
layers = sorted({k.split(".")[0] for k in weights}, key=lambda n: (len(n), n))
assert len(layers) == 3, layers
np.savez("deploy/model.npz", **{f"{p}{i}": weights[f"{l}.{k}"] for i, l in enumerate(layers) for p, k in (("w", "kernel"), ("b", "bias"))})
classes = pickle.load(open(f"{D}/disease_map.pkl", "rb"))
classes = [classes[i] for i in range(len(classes))]
json.dump({"symptoms": [str(s) for s in pickle.load(open(f"{D}/mlb.pkl", "rb")).classes_], "diseases": [str(c) for c in classes]}, open("deploy/labels.json", "w"))
