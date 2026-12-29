def predict_failure(quality, security, source):
    """
    Demonstration prediction score based on transparent heuristics.
    This is a baseline risk estimator, not a validated production ML model.
    """
    risk = 0.0
    risk += max(0, 100 - quality["score"]) * 0.35
    risk += quality["critical"] * 18
    risk += quality["medium"] * 7
    risk += security["critical"] * 22
    risk += security["high"] * 12
    risk += security["medium"] * 5
    if len(source.splitlines()) > 500:
        risk += 8
    probability = max(0.02, min(0.98, risk / 100))
    label = "High" if probability >= 0.60 else ("Medium" if probability >= 0.30 else "Low")
    return {"probability":round(probability*100, 1),"label":label,"method":"Explainable baseline heuristic","note":"For demonstration only; train and validate on real project history before production use."}
