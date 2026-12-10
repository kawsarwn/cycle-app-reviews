"""Apps, stores and scope, as decided in PLAN.md."""

APPS = {
    "oura": {"apple": "1043837948", "play": "com.ouraring.oura"},
    "natural_cycles": {"apple": "765535549", "play": "com.naturalcycles.cordova"},
    "clue": {"apple": "657189652", "play": "com.clue.android"},
    "flo": {"apple": "1038369065", "play": "org.iggymedia.periodtracker"},
    "whoop": {"apple": "933944389", "play": "com.whoop.android"},
    "lively": {"apple": "6447674634", "play": "com.app.lively_app"},
}

COUNTRIES = ["us", "ca"]  # App Store: one feed per country
# Google Play returned identical English reviews for us and ca (probe, 2026-12-10),
# so it is collected once and labelled as not separable.
PLAY_QUERY_COUNTRY = "us"
PLAY_COUNTRY_LABEL = "us+ca"
WINDOW_DAYS = 365  # "last 12 months"

# The only fields kept from either store. Reviewer names are never written.
FIELDS = ["review_id", "app", "store", "country", "date", "rating", "title", "text"]

RAW_DIR = "data/raw"
