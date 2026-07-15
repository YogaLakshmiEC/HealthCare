from app.ml.predict import predict_risk


def test_predict_low_category():
    assert predict_risk(90, 14.5, 160)["risk_category"] == "Low"


def test_predict_high_category():
    assert predict_risk(250, 7.0, 320)["risk_category"] == "High"

