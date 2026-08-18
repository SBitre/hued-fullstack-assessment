import os


AUTH_SECRET = os.getenv("AUTH_SECRET", "local-assessment-secret")
AUTH_ISSUER = os.getenv("AUTH_ISSUER", "hued-assessment")

