"""
Curated preventive health, medication adherence, and SDG 3 knowledge base
for the MedPulse AI NLP Health Assistant and Resource Recommender.
"""

KNOWLEDGE_BASE = [
    {
        "id": "missed_dose_general",
        "category": "Medication Adherence",
        "keywords": "missed dose forgot pill late medication skip double dose",
        "question": "What should I do if I miss a scheduled medication dose?",
        "answer": (
            "If you miss a dose, take it as soon as you remember—unless it is almost time for your next "
            "scheduled dose. In that case, skip the missed dose and resume your regular schedule. "
            "Never take a double dose to make up for a forgotten one, as this can cause toxicity or sharp drops "
            "in blood pressure or blood sugar. If you miss doses frequently, try linking your pill time to a daily "
            "habit like brushing your teeth or morning tea."
        ),
        "recommendation": "Enable smart reminders 15 minutes before mealtime doses."
    },
    {
        "id": "hypertension_bp",
        "category": "Cardiovascular Health",
        "keywords": "blood pressure hypertension high bp systolic diastolic reading headache",
        "question": "What is a healthy blood pressure range and how can I manage high BP?",
        "answer": (
            "A normal blood pressure reading is below 120/80 mmHg. Readings between 120-129/<80 are elevated, "
            "and 130/80 mmHg or higher indicates hypertension. To manage BP effectively: take prescribed "
            "antihypertensives at the same time daily, reduce sodium intake below 2,300 mg/day, aim for 150 minutes "
            "of moderate weekly exercise, and monitor readings seated after 5 minutes of rest. Seek urgent medical "
            "care if BP exceeds 180/120 mmHg or is accompanied by chest pain, shortness of breath, or vision changes."
        ),
        "recommendation": "Track morning and evening BP readings for 7 days before clinic visits."
    },
    {
        "id": "diabetes_glucose",
        "category": "Metabolic Health",
        "keywords": "blood sugar glucose diabetes metformin insulin fasting postprandial",
        "question": "How do I keep my blood glucose levels stable?",
        "answer": (
            "Typical fasting blood glucose targets are 70-99 mg/dL (normal) or 80-130 mg/dL for many adults "
            "managing diabetes. Take diabetes medications (such as Metformin) with meals to reduce stomach upset "
            "and improve absorption. Pair complex carbohydrates with fiber and protein to avoid sharp glucose spikes, "
            "stay hydrated, and walk for 10-15 minutes after meals. Seek immediate care for severe hypoglycemia "
            "(below 54 mg/dL) or confusion."
        ),
        "recommendation": "Log fasting glucose alongside meal timings to spot patterns."
    },
    {
        "id": "polypharmacy_timing",
        "category": "Medication Safety",
        "keywords": "multiple pills interaction timing food empty stomach morning night",
        "question": "How should I space multiple medications safely?",
        "answer": (
            "Some medications work best on an empty stomach (e.g., levothyroxine, 30-60 minutes before breakfast), "
            "while others should be taken with food to prevent gastric irritation (e.g., NSAIDs, Metformin). "
            "Statins for cholesterol are often recommended in the evening, while diuretics ('water pills') are best "
            "taken in the morning to avoid nighttime trips to the bathroom. Always keep an updated medication list "
            "and review potential interactions with your pharmacist."
        ),
        "recommendation": "Group daily medications into Morning, Afternoon, and Bedtime blocks."
    },
    {
        "id": "sleep_stress_heart",
        "category": "Preventive Wellness",
        "keywords": "sleep insomnia stress heart rate resting pulse anxiety fatigue",
        "question": "How do sleep and stress affect my heart rate and overall health?",
        "answer": (
            "Adults need 7-9 hours of quality sleep per night. Chronic sleep deprivation (<6 hours) elevates cortisol, "
            "increases resting heart rate, and raises blood pressure and insulin resistance. A normal resting heart rate "
            "for adults is 60-100 bpm. Practice 4-7-8 breathing, limit caffeine after 2 PM, and maintain a consistent "
            "sleep schedule to support cardiovascular recovery."
        ),
        "recommendation": "Aim for 7-8 hours of sleep and log resting heart rate each morning."
    },
    {
        "id": "emergency_red_flags",
        "category": "Urgent Care",
        "keywords": "chest pain dizzy fainting breathing emergency stroke numbness urgent",
        "question": "When should I seek emergency medical attention?",
        "answer": (
            "Seek immediate emergency medical help (call local emergency services) if you experience: "
            "crushing chest pain or pressure, sudden shortness of breath, facial drooping, arm weakness, "
            "slurred speech (FAST signs of stroke), fainting, or a blood pressure reading above 180/120 mmHg "
            "with symptoms. MedPulse AI is a preventive tracking assistant and does not replace emergency care."
        ),
        "recommendation": "Keep emergency contacts and your current medication list accessible."
    },
    {
        "id": "sdg3_preventive_lifestyle",
        "category": "SDG 3 Preventive Care",
        "keywords": "diet exercise preventive health wellness lifestyle hydration",
        "question": "What daily habits best support long-term well-being under SDG 3?",
        "answer": (
            "WHO guidelines for preventing non-communicable diseases emphasize four pillars: "
            "(1) Balanced nutrition rich in vegetables, whole grains, and low sodium; "
            "(2) At least 150 minutes of moderate aerobic activity per week; "
            "(3) Consistent medication adherence for diagnosed conditions; and "
            "(4) Regular preventive screenings for blood pressure, blood glucose, and cholesterol."
        ),
        "recommendation": "Set a daily 30-minute brisk walk goal and track adherence weekly."
    },
    {
        "id": "side_effects_reporting",
        "category": "Medication Safety",
        "keywords": "side effect nausea dizziness cough rash reaction stop medicine",
        "question": "What if I experience mild side effects from my medication?",
        "answer": (
            "Do not abruptly stop taking prescribed blood pressure, heart, or diabetes medications without "
            "consulting your doctor, as sudden discontinuation can trigger rebound spikes. Track when the "
            "side effect occurs relative to your dose and share that log with your clinician—often a simple "
            "dose timing adjustment or alternative medicine resolves it. Seek urgent care for allergic reactions "
            "such as swelling, hives, or difficulty breathing."
        ),
        "recommendation": "Note any new symptoms in your daily vitals log for your doctor."
    }
]

RESOURCES = [
    {
        "title": "WHO – Adherence to Long-Term Therapies",
        "category": "Global Guidelines",
        "description": "Evidence-based strategies for improving medication adherence in chronic conditions.",
        "url": "https://www.who.int/publications/i/item/9241545992",
        "tag": "SDG 3.4"
    },
    {
        "title": "UN SDG 3: Good Health and Well-Being",
        "category": "SDG Framework",
        "description": "Official targets and indicators for global health coverage and NCD reduction.",
        "url": "https://sdgs.un.org/goals/goal3",
        "tag": "UN SDG 3"
    },
    {
        "title": "WHO – Hypertension Fact Sheet & Management",
        "category": "Cardiovascular",
        "description": "Practical guidance on blood pressure thresholds, lifestyle changes, and screening.",
        "url": "https://www.who.int/news-room/fact-sheets/detail/hypertension",
        "tag": "BP Care"
    },
    {
        "title": "WHO – Diabetes Prevention & Care",
        "category": "Metabolic Health",
        "description": "Clinical overview of blood glucose targets, nutrition, and early risk detection.",
        "url": "https://www.who.int/news-room/fact-sheets/detail/diabetes",
        "tag": "Glucose Care"
    }
]
