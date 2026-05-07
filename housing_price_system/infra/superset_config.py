import os


SECRET_KEY = os.environ.get(
    "SUPERSET_SECRET_KEY",
    "housing-price-system-local-dev-secret-key-change-before-production-2026",
)

FEATURE_FLAGS = {
    "ENABLE_TEMPLATE_PROCESSING": True,
}

