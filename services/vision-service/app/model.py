import torch
from torchvision import models
from torchvision.models import MobileNet_V3_Small_Weights

from .config import settings


class DummyModel:
    labels = ["dummy"]

    def predict(self, image):
        return [{"label": "dummy", "score": 1.0}]


def load_model():
    if settings.skip_model_load:
        return DummyModel()

    weights = MobileNet_V3_Small_Weights.DEFAULT
    model = models.mobilenet_v3_small(weights=weights)
    model.eval()
    preprocess = weights.transforms()
    labels = weights.meta["categories"]

    def predict(image):
        tensor = preprocess(image).unsqueeze(0)
        with torch.no_grad():
            outputs = model(tensor)
            probs = torch.nn.functional.softmax(outputs, dim=1)[0]
            top_probs, top_idxs = probs.topk(3)
        results = []
        for prob, idx in zip(top_probs.tolist(), top_idxs.tolist()):
            results.append({"label": labels[idx], "score": float(prob)})
        return results

    model.predict = predict
    model.labels = labels
    return model
