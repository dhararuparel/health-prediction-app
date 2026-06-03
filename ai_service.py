import time
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted, ServiceUnavailable
from config import GEMINI_API_KEY

MAX_RETRIES = 3
BACKOFF_BASE = 5
MODEL_NAME = "gemini-2.0-flash"

GLUCOSE_LOW = 70
GLUCOSE_HIGH = 100
HB_LOW_F = 12.0
HB_HIGH_M = 17.5
CHOLESTEROL_BORDER = 200
CHOLESTEROL_HIGH = 240


def get_health_prediction(full_name, dob, glucose, haemoglobin, cholesterol):
    if GEMINI_API_KEY:
        result = _call_gemini(full_name, dob, glucose, haemoglobin, cholesterol)
        if result is not None:
            return result
    return _rule_based_prediction(full_name, glucose, haemoglobin, cholesterol)


def _call_gemini(full_name, dob, glucose, haemoglobin, cholesterol):
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(MODEL_NAME)

    prompt = f"""
You are a medical assistant AI. Based on the following blood test results,
provide a brief health risk assessment (2-4 sentences). Mention possible
conditions the patient may be at risk for and one general lifestyle suggestion.
Do NOT provide a definitive diagnosis. Keep the tone professional and concise.

Patient: {full_name}
Date of Birth: {dob}

Blood Test Results:
- Glucose:      {glucose} mg/dL   (normal fasting: 70–100 mg/dL)
- Haemoglobin:  {haemoglobin} g/dL (normal: men 13.5–17.5, women 12–15.5 g/dL)
- Cholesterol:  {cholesterol} mg/dL (desirable: below 200 mg/dL)

Assessment:
""".strip()

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = model.generate_content(prompt)
            return response.text.strip()

        except (ResourceExhausted, Exception) as exc:
            err_str = str(exc)

            quota_exhausted = (
                "quota" in err_str.lower()
                and "free_tier" in err_str.lower()
                and "limit: 0" in err_str
            )

            if quota_exhausted:
                return None

            if "429" in err_str or isinstance(exc, (ResourceExhausted, ServiceUnavailable)):
                wait = BACKOFF_BASE * (2 ** (attempt - 1))
                if attempt < MAX_RETRIES:
                    time.sleep(wait)
                continue

            raise exc

    return None


def _rule_based_prediction(full_name, glucose, haemoglobin, cholesterol):
    findings = []
    risks = []
    suggestions = []

    if glucose > 126:
        findings.append(f"Glucose is <strong>{glucose} mg/dL</strong> — above the diabetic threshold (≥126 mg/dL).")
        risks.append("Possible risk of <strong>Diabetes Mellitus</strong>")
        suggestions.append("Reduce sugar and refined-carbohydrate intake")
        suggestions.append("Schedule a follow-up fasting glucose and HbA1c test")
    elif glucose > GLUCOSE_HIGH:
        findings.append(f"Glucose is <strong>{glucose} mg/dL</strong> — in the pre-diabetic range (101–125 mg/dL).")
        risks.append("Possible risk of <strong>Pre-diabetes</strong>")
        suggestions.append("Monitor blood sugar regularly and limit sugary foods")
    elif glucose < GLUCOSE_LOW:
        findings.append(f"Glucose is <strong>{glucose} mg/dL</strong> — below normal (70 mg/dL), indicating possible hypoglycaemia.")
        risks.append("Possible <strong>Hypoglycaemia</strong>")
        suggestions.append("Eat small, frequent balanced meals")
    else:
        findings.append(f"Glucose is <strong>{glucose} mg/dL</strong> — within the normal range.")

    if haemoglobin < HB_LOW_F:
        findings.append(f"Haemoglobin is <strong>{haemoglobin} g/dL</strong> — below the normal range.")
        risks.append("Possible <strong>Anaemia</strong>")
        suggestions.append("Increase iron-rich foods: leafy greens, legumes, lean meat")
        suggestions.append("Consult a doctor for further haemoglobin evaluation")
    elif haemoglobin > HB_HIGH_M:
        findings.append(f"Haemoglobin is <strong>{haemoglobin} g/dL</strong> — above the typical upper limit.")
        risks.append("Elevated haemoglobin — may warrant further investigation")
        suggestions.append("Stay well hydrated and discuss results with a physician")
    else:
        findings.append(f"Haemoglobin is <strong>{haemoglobin} g/dL</strong> — within the normal range.")

    if cholesterol >= CHOLESTEROL_HIGH:
        findings.append(f"Cholesterol is <strong>{cholesterol} mg/dL</strong> — high range (≥240 mg/dL).")
        risks.append("Elevated risk of <strong>Cardiovascular Disease</strong>")
        suggestions.append("Adopt a heart-healthy diet low in saturated fats")
        suggestions.append("Engage in regular aerobic exercise (30 min, 5×/week)")
    elif cholesterol >= CHOLESTEROL_BORDER:
        findings.append(f"Cholesterol is <strong>{cholesterol} mg/dL</strong> — borderline-high (200–239 mg/dL).")
        risks.append("Borderline risk of <strong>Cardiovascular Disease</strong>")
        suggestions.append("Monitor cholesterol levels and reduce saturated fat intake")
    else:
        findings.append(f"Cholesterol is <strong>{cholesterol} mg/dL</strong> — within the desirable range.")

    findings_html = "".join(f"<li>{f}</li>" for f in findings)
    risks_html = "".join(f"<li>{r}</li>" for r in risks) if risks else "<li>No significant risks identified.</li>"
    tips_html = "".join(f"<li>{s}</li>" for s in suggestions) if suggestions else "<li>Maintain current healthy habits.</li>"

    return (
        f'<div class="assessment-section mb-3">'
        f'<h6 class="text-uppercase fw-semibold text-muted mb-2">'
        f'<i class="bi bi-clipboard2-pulse me-1"></i>Findings</h6>'
        f'<ul class="mb-0">{findings_html}</ul></div>'

        f'<div class="assessment-section mb-3">'
        f'<h6 class="text-uppercase fw-semibold text-warning mb-2">'
        f'<i class="bi bi-exclamation-triangle me-1"></i>Possible Risks</h6>'
        f'<ul class="mb-0">{risks_html}</ul></div>'

        f'<div class="assessment-section mb-0">'
        f'<h6 class="text-uppercase fw-semibold text-success mb-2">'
        f'<i class="bi bi-lightbulb me-1"></i>Lifestyle Suggestions</h6>'
        f'<ul class="mb-0">{tips_html}</ul></div>'
    )
