
import re


RISK_RULES = [
    {
        "name": "Unlimited Liability",
        "keywords": ["unlimited liability", "without limitation"],
        "level": "High",
        "recommendation": "Consider adding a reasonable liability cap."
    },
    {
        "name": "Unilateral Termination",
        "keywords": ["sole discretion", "without prior notice"],
        "level": "High",
        "recommendation": "Include fair termination conditions and notice periods."
    },
    {
        "name": "Penalty Clause",
        "keywords": ["penalty", "punitive damages"],
        "level": "High",
        "recommendation": "Review whether the penalty is proportionate and enforceable."
    },
    {
        "name": "Confidentiality Risk",
        "keywords": ["disclose confidential", "share confidential"],
        "level": "Medium",
        "recommendation": "Clarify confidentiality obligations and permitted disclosures."
    },
    {
        "name": "Payment Ambiguity",
        "keywords": ["payment at any time", "as determined by the company"],
        "level": "Medium",
        "recommendation": "Specify payment amount, due date and payment conditions."
    },
    {
        "name": "Automatic Renewal",
        "keywords": ["automatically renew", "automatic renewal"],
        "level": "Medium",
        "recommendation": "Clearly specify renewal and cancellation procedures."
    }
]


REQUIRED_CLAUSES = {
    "Termination": ["termination", "terminate"],
    "Confidentiality": ["confidentiality", "confidential information"],
    "Payment": ["payment", "compensation", "fee"],
    "Liability": ["liability", "liable"],
    "Dispute Resolution": ["dispute resolution", "arbitration", "jurisdiction"]
}


def analyze_contract(text):

    sentences = re.split(r'(?<=[.!?])\s+|\n+', text)

    risks = []
    clauses = []

    for sentence in sentences:

        sentence = sentence.strip()

        if len(sentence) < 20:
            continue

        matched = False

        for rule in RISK_RULES:

            for keyword in rule["keywords"]:

                if keyword.lower() in sentence.lower():

                    risks.append({
                        "clause": sentence,
                        "risk": rule["name"],
                        "level": rule["level"],
                        "recommendation": rule["recommendation"]
                    })

                    matched = True
                    break

            if matched:
                break

        if matched:
            category = "Risk Identified"
        else:
            category = "General Clause"

        clauses.append({
            "text": sentence,
            "category": category
        })

    missing = []

    for name, keywords in REQUIRED_CLAUSES.items():

        if not any(
            keyword in text.lower()
            for keyword in keywords
        ):
            missing.append(name)

    weights = {
        "High": 30,
        "Medium": 15,
        "Low": 5
    }

    score = min(
        100,
        sum(weights[r["level"]] for r in risks)
    )

    if score >= 50:
        overall = "High"
    elif score >= 20:
        overall = "Medium"
    else:
        overall = "Low"

    return {
        "clauses": clauses,
        "risks": risks,
        "missing": missing,
        "score": score,
        "overall": overall
    }
