from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
WHO_PDF_PATH = BASE_DIR / "data" / "raw" / "who_2020_guidelines.pdf"
ODS_HTML_DIR = BASE_DIR / "data" / "raw" / "ods_html"
CHROMA_DIR = BASE_DIR / "chroma_db"
EVAL_QUESTIONS_PATH = BASE_DIR / "data" / "eval_questions.json"
RESULTS_DIR = BASE_DIR / "results"

COLLECTION_NAME = "fitness_evidence_v1"

# Local CPU embeddings (free, no API key, no rate limits)
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# Leave temperature, top_p, and top_k unset when calling this model
LLM_MODEL = "gemini-3.5-flash-lite"

# Baseline chunking settings — change these later when running experiments
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

# 17 NIH ODS fact sheets (beginner = consumer, clinical = health professional)
ODS_FACT_SHEETS = [
    {
        "slug": "exercise_performance_consumer",
        "topic_id": "exercise_athletic_performance",
        "title": "NIH ODS: Exercise & Athletic Performance (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/ExerciseAndAthleticPerformance-Consumer/",
    },
    {
        "slug": "exercise_performance_pro",
        "topic_id": "exercise_athletic_performance",
        "title": "NIH ODS: Exercise & Athletic Performance (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/ExerciseAndAthleticPerformance-HealthProfessional/",
    },
    {
        "slug": "vitamin_d_pro",
        "topic_id": "vitamin_d",
        "title": "NIH ODS: Vitamin D (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/VitaminD-HealthProfessional/",
    },
    {
        "slug": "magnesium_consumer",
        "topic_id": "magnesium",
        "title": "NIH ODS: Magnesium (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/Magnesium-Consumer/",
    },
    {
        "slug": "magnesium_pro",
        "topic_id": "magnesium",
        "title": "NIH ODS: Magnesium (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/Magnesium-HealthProfessional/",
    },
    {
        "slug": "iron_consumer",
        "topic_id": "iron",
        "title": "NIH ODS: Iron (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/Iron-Consumer/",
    },
    {
        "slug": "zinc_consumer",
        "topic_id": "zinc",
        "title": "NIH ODS: Zinc (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/Zinc-Consumer/",
    },
    {
        "slug": "zinc_pro",
        "topic_id": "zinc",
        "title": "NIH ODS: Zinc (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/Zinc-HealthProfessional/",
    },
    {
        "slug": "calcium_consumer",
        "topic_id": "calcium",
        "title": "NIH ODS: Calcium (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/Calcium-Consumer/",
    },
    {
        "slug": "calcium_pro",
        "topic_id": "calcium",
        "title": "NIH ODS: Calcium (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/Calcium-HealthProfessional/",
    },
    {
        "slug": "vitamin_b12_consumer",
        "topic_id": "vitamin_b12",
        "title": "NIH ODS: Vitamin B12 (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/VitaminB12-Consumer/",
    },
    {
        "slug": "vitamin_b12_pro",
        "topic_id": "vitamin_b12",
        "title": "NIH ODS: Vitamin B12 (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/VitaminB12-HealthProfessional/",
    },
    {
        "slug": "probiotics_consumer",
        "topic_id": "probiotics",
        "title": "NIH ODS: Probiotics (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/Probiotics-Consumer/",
    },
    {
        "slug": "probiotics_pro",
        "topic_id": "probiotics",
        "title": "NIH ODS: Probiotics (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/Probiotics-HealthProfessional/",
    },
    {
        "slug": "omega3_consumer",
        "topic_id": "omega_3",
        "title": "NIH ODS: Omega-3 Fatty Acids (Consumer)",
        "topic": "supplement",
        "reading_level": "beginner",
        "url": "https://ods.od.nih.gov/factsheets/Omega3FattyAcids-Consumer/",
    },
    {
        "slug": "omega3_pro",
        "topic_id": "omega_3",
        "title": "NIH ODS: Omega-3 Fatty Acids (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/Omega3FattyAcids-HealthProfessional/",
    },
    {
        "slug": "weight_loss_pro",
        "topic_id": "weight_loss",
        "title": "NIH ODS: Weight-Loss Supplements (Health Professional)",
        "topic": "supplement",
        "reading_level": "clinical",
        "url": "https://ods.od.nih.gov/factsheets/WeightLoss-HealthProfessional/",
    },
]