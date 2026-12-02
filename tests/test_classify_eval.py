from pathlib import Path

from app.eval.classify_eval import (
    LABELS,
    classification_metrics,
    confusion_matrix,
    load_goldens,
)

INC = "likely_incident"
FP = "likely_false_positive"
UNK = "inconclusive"


def test_perfect_prediction():
    y = [INC, FP, UNK, INC]
    report = classification_metrics(y, y)
    assert report["accuracy"] == 1.0
    assert report["macro_f1"] == 1.0
    assert report["per_class"][INC]["f1"] == 1.0


def test_confusion_matrix_counts():
    y_true = [INC, INC, FP]
    y_pred = [INC, FP, FP]
    cm = confusion_matrix(y_true, y_pred)
    assert cm[INC][INC] == 1
    assert cm[INC][FP] == 1
    assert cm[FP][FP] == 1


def test_precision_recall_on_mix():
    # 2 incidents: one correct, one predicted FP. 1 FP predicted correctly, plus a stray
    # FP prediction -> precision(FP)=1/2, recall(incident)=1/2.
    y_true = [INC, INC, FP]
    y_pred = [INC, FP, FP]
    report = classification_metrics(y_true, y_pred)
    assert report["per_class"][INC]["recall"] == 0.5
    assert report["per_class"][FP]["precision"] == 0.5
    assert report["accuracy"] == round(2 / 3, 4)


def test_abstention_rate():
    y_true = [INC, INC, FP, FP]
    y_pred = [UNK, INC, UNK, FP]
    report = classification_metrics(y_true, y_pred)
    assert report["abstention_rate"] == 0.5


def test_goldens_file_is_valid():
    goldens = load_goldens()
    assert len(goldens) >= 8
    files = {g["file"] for g in goldens}
    # every golden points to a real fixture and uses a known label
    for g in goldens:
        assert (Path("fixtures/alerts") / g["file"]).exists()
        assert g["expected_decision"] in LABELS
    # at least two classes represented so the confusion matrix is meaningful
    assert len({g["expected_decision"] for g in goldens}) >= 2
    assert len(files) == len(goldens)  # no duplicates
