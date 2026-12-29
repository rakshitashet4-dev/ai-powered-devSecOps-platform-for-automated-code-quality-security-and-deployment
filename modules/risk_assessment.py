def calculate_risk(quality, security, prediction):
    # Higher quality score is better; findings and predicted failure increase risk.
    security_points = security["critical"]*25 + security["high"]*15 + security["medium"]*7 + security["low"]*2
    quality_points = max(0, 100-quality["score"]) * 0.25
    combined = round(min(100, quality_points + security_points + prediction["probability"]*0.45))
    level = "High" if combined >= 60 else ("Medium" if combined >= 30 else "Low")
    return {"risk_score":combined,"level":level,"components":{"quality_penalty":round(quality_points,1),"security_points":security_points,"failure_component":round(prediction["probability"]*0.45,1)}}
