"""
Resume Screening Engine
───────────────────────────────────────────────
Multi-signal scoring: skill match, experience,
education alignment, and keyword depth analysis.
"""

import re
from collections import Counter

# ── Stop-words ─────────────────────────────────────────────────────────
STOPWORDS = frozenset(
    "a an the and or but for nor so yet at by from in into of on to up "
    "with is am are was were be been being have has had do does did will "
    "would shall should may might can could that this these those it its "
    "we our you your they them their he she his her i me my about after "
    "also as between both each during how more most other over same than "
    "very just because not all any if then what when where which while who "
    "able work working worked using used use make made making per role "
    "responsibilities required requirements looking ideal must strong plus "
    "including includes prefer preferred minimum years experience "
    # Job-posting boilerplate
    "job title position company team join apply hiring candidate resume "
    "location remote hybrid onsite office wfh based city state country "
    "noida bengaluru bangalore hyderabad pune mumbai delhi chennai gurugram "
    "new york san francisco london berlin singapore toronto "
    # Generic filler
    "good well like need needs needed knowledge understanding familiar "
    "ability skills skill set environment ensure best practices open "
    "full time part contract permanent salary benefits description "
    "overview summary profile objective details such related relevant "
    "develop developing developed development build building built "
    "create creating created manage managing managed lead leading "
    "support supporting supported maintain maintaining maintained "
    "year month day date current present ongoing".split()
)

# Words that are never valid skills on their own
NOISE_WORDS = frozenset(
    "ob job full stack developer engineer senior junior mid lead "
    "level intern entry associate principal staff manager director "
    "head team member individual contributor role type mode".split()
)

def _is_noise(token: str) -> bool:
    """Filter out numeric-only, too-short, and known noise tokens."""
    if len(token) < 3:
        return True
    if token.isdigit():
        return True
    if token in NOISE_WORDS:
        return True
    # Filter year-like numbers (2020-2030)
    if token.isdigit() or (len(token) == 4 and token.startswith("20")):
        return True
    return False

# ── Skill aliases ──────────────────────────────────────────────────────
SKILL_ALIASES = {
    "js": "javascript", "ts": "typescript", "py": "python",
    "ml": "machine learning", "ai": "artificial intelligence",
    "dl": "deep learning", "nlp": "natural language processing",
    "cv": "computer vision", "db": "database", "sql": "sql",
    "nosql": "nosql", "k8s": "kubernetes", "aws": "amazon web services",
    "gcp": "google cloud platform", "ci/cd": "continuous integration",
    "ui": "user interface", "ux": "user experience",
    "qa": "quality assurance", "pm": "project management",
    "hr": "human resources", "crm": "customer relationship management",
    "erp": "enterprise resource planning", "bi": "business intelligence",
    "etl": "extract transform load", "api": "api",
    "rest": "rest", "graphql": "graphql", "devops": "devops",
    "swe": "software engineer", "sde": "software development engineer",
}

# ── Education tiers ────────────────────────────────────────────────────
EDUCATION_KEYWORDS = {
    "phd": 4, "doctorate": 4, "doctoral": 4,
    "masters": 3, "master": 3, "mba": 3, "msc": 3, "mtech": 3, "ms ": 3,
    "bachelors": 2, "bachelor": 2, "btech": 2, "bsc": 2, "degree": 2, "bs ": 2,
    "diploma": 1, "certification": 1, "certificate": 1, "certified": 1,
}

EXPERIENCE_PATTERN = re.compile(
    r'(\d{1,2})\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)?',
    re.IGNORECASE,
)


# ── Text Processing ───────────────────────────────────────────────────

def normalise(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s/\-\+\#\.]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def tokenise(text: str) -> list[str]:
    return normalise(text).split()


def expand_aliases(tokens: list[str]) -> list[str]:
    expanded = []
    for t in tokens:
        expanded.append(t)
        if t in SKILL_ALIASES:
            expanded.append(SKILL_ALIASES[t])
    return expanded


def extract_keywords(text: str, min_len: int = 3) -> list[str]:
    tokens = tokenise(text)
    tokens = expand_aliases(tokens)
    keywords = [t for t in tokens if t not in STOPWORDS and not _is_noise(t) and len(t) >= min_len]
    seen = set()
    unique = []
    for k in keywords:
        if k not in seen:
            seen.add(k)
            unique.append(k)
    return unique


def extract_ngrams(text: str, n: int = 2) -> list[str]:
    tokens = tokenise(text)
    return [' '.join(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]


def extract_experience_years(text: str) -> int | None:
    matches = EXPERIENCE_PATTERN.findall(text)
    if matches:
        return max(int(m) for m in matches)
    return None


def detect_education_level(text: str) -> tuple[str, int]:
    text_lower = text.lower()
    best_label, best_tier = "Not detected", 0
    for keyword, tier in EDUCATION_KEYWORDS.items():
        if keyword in text_lower and tier > best_tier:
            best_label = keyword.strip().title()
            best_tier = tier
    tier_labels = {4: "PhD / Doctorate", 3: "Master's", 2: "Bachelor's", 1: "Diploma / Certificate"}
    return tier_labels.get(best_tier, best_label), best_tier


# ── Scoring Signals ───────────────────────────────────────────────────

def _skill_match_score(resume_norm: str, jd_keywords: list[str]) -> dict:
    resume_tokens = set(tokenise(resume_norm))
    resume_bigrams = set(extract_ngrams(resume_norm, 2))
    resume_trigrams = set(extract_ngrams(resume_norm, 3))
    resume_all = resume_tokens | resume_bigrams | resume_trigrams

    matched, partial, missing = [], [], []

    for kw in jd_keywords:
        if kw in resume_all or kw in resume_norm:
            matched.append(kw)
        elif any(kw in tok or tok in kw for tok in resume_tokens if len(tok) > 3):
            partial.append(kw)
        else:
            missing.append(kw)

    total = max(len(jd_keywords), 1)
    score = ((len(matched) + 0.4 * len(partial)) / total) * 100
    return {"score": min(round(score, 1), 100), "matched": matched, "partial": partial, "missing": missing}


def _experience_score(resume_text: str, jd_text: str) -> dict:
    resume_yrs = extract_experience_years(resume_text)
    jd_yrs = extract_experience_years(jd_text)

    if resume_yrs is None:
        return {"score": 50, "resume_years": None, "jd_years": jd_yrs, "note": "Not clearly stated"}
    if jd_yrs is None:
        return {"score": 70, "resume_years": resume_yrs, "jd_years": None, "note": "JD unspecified"}

    if resume_yrs >= jd_yrs:
        return {"score": 100, "resume_years": resume_yrs, "jd_years": jd_yrs, "note": "Meets requirement"}
    elif resume_yrs >= jd_yrs * 0.7:
        return {"score": 70, "resume_years": resume_yrs, "jd_years": jd_yrs, "note": "Slightly under"}
    else:
        sc = max(30, int((resume_yrs / max(jd_yrs, 1)) * 100))
        return {"score": sc, "resume_years": resume_yrs, "jd_years": jd_yrs, "note": "Below requirement"}


def _education_score(resume_text: str, jd_text: str) -> dict:
    r_label, r_tier = detect_education_level(resume_text)
    j_label, j_tier = detect_education_level(jd_text)

    if j_tier == 0:
        return {"score": 70, "resume_edu": r_label, "jd_edu": "Not specified", "note": "JD unspecified"}
    if r_tier >= j_tier:
        return {"score": 100, "resume_edu": r_label, "jd_edu": j_label, "note": "Meets requirement"}
    if r_tier == j_tier - 1:
        return {"score": 60, "resume_edu": r_label, "jd_edu": j_label, "note": "One tier below"}
    return {"score": 30, "resume_edu": r_label, "jd_edu": j_label, "note": "Below requirement"}


def _depth_score(resume_text: str, matched_keywords: list[str]) -> dict:
    counts = Counter(tokenise(resume_text))
    if not matched_keywords:
        return {"score": 0, "detail": {}}
    depth_vals = {kw: min(counts.get(kw, 0), 5) for kw in matched_keywords}
    avg_depth = sum(depth_vals.values()) / len(depth_vals)
    score = min(round((avg_depth / 3) * 100, 1), 100)
    return {"score": score, "detail": depth_vals}


# ── Composite Evaluator ───────────────────────────────────────────────

WEIGHTS = {"skills": 0.50, "experience": 0.20, "education": 0.10, "depth": 0.20}


def evaluate_resume(resume_text: str, jd: str) -> dict:
    resume_norm = normalise(resume_text)
    jd_norm = normalise(jd)
    jd_keywords = extract_keywords(jd)

    skill = _skill_match_score(resume_norm, jd_keywords)
    exp = _experience_score(resume_text, jd)
    edu = _education_score(resume_text, jd)
    depth = _depth_score(resume_norm, skill["matched"])

    composite = (
        skill["score"] * WEIGHTS["skills"]
        + exp["score"] * WEIGHTS["experience"]
        + edu["score"] * WEIGHTS["education"]
        + depth["score"] * WEIGHTS["depth"]
    )
    composite = min(round(composite, 1), 100)

    if composite >= 78:
        recommendation, tier = "Strong Fit", "strong"
    elif composite >= 60:
        recommendation, tier = "Good Fit", "good"
    elif composite >= 45:
        recommendation, tier = "Moderate Fit", "moderate"
    elif composite >= 30:
        recommendation, tier = "Weak Fit", "weak"
    else:
        recommendation, tier = "Not Recommended", "poor"

    return {
        "score": composite,
        "recommendation": recommendation,
        "tier": tier,
        "strengths": skill["matched"][:8],
        "gaps": skill["missing"][:8],
        "partial_matches": skill["partial"][:5],
        "breakdown": {
            "skills": {"score": skill["score"], "weight": WEIGHTS["skills"]},
            "experience": {"score": exp["score"], "weight": WEIGHTS["experience"]},
            "education": {"score": edu["score"], "weight": WEIGHTS["education"]},
            "depth": {"score": depth["score"], "weight": WEIGHTS["depth"]},
        },
        "experience": exp,
        "education": edu,
        "keyword_depth": depth["detail"],
    }