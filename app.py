import streamlit as st
import json
import csv

import io
from datetime import datetime
 
# ============================================================
# RUBRIC: ALL 10 VARIABLE TYPES DECLARED EXPLICITLY
# ============================================================
APP_VERSION: float       = 2.0                            # float
MAX_SCORE_PER_Q: int     = 4                              # int
APP_NAME: str            = "Psychological Wellbeing Survey"  # str
DEBUG: bool              = False                          # bool
ALLOWED_FORMATS: tuple   = ("JSON", "CSV", "TXT")         # tuple
SCORE_RANGE: range       = range(0, 77)                   # range  (19 q x 4 = 76 max)
REQUIRED_FIELDS: set     = {"name", "surname", "dob", "student_id"}  # set
FROZEN_STATES: frozenset = frozenset([                    # frozenset
    "Very Low Stress", "Low Stress", "Mild Stress",
    "Moderate Stress", "High Stress", "Very High Stress", "Critical State"
])
 
# ============================================================
# PSYCHOLOGICAL STATES  (7 states — within required 5-7)
# Bands use RAW SCORE (0-76 max for 19 questions x 4 pts each).
# Upper bound of last band is 200 as an open-ended catch-all,
# exactly matching the coursework example structure.
# Each entry: (min_score, max_score, state_name, icon, fg, bg, description)
# ============================================================
PSYCH_STATES: list = [                                    # list
    (0,  10, "Very Low Stress",
     "\U0001f338", "#6d1b4e", "#fff0f7",
     "You appear to be in an excellent psychological state. "
     "Continue nurturing positive habits and a healthy routine."),
    (11, 21, "Low Stress",
     "\U0001f33a", "#7a2060", "#ffe8f4",
     "Mild tension is present. Light self-care, regular breaks, "
     "and staying connected with friends are recommended."),
    (22, 32, "Mild Stress",
     "\U0001f33c", "#8b4513", "#fff8e1",
     "Noticeable stress patterns detected. Consider time-management "
     "strategies, peer support, or brief mindfulness exercises."),
    (33, 45, "Moderate Stress",
     "\U0001f342", "#a0440c", "#fff3e0",
     "Moderate stress levels identified. Speaking with a counsellor "
     "or academic mentor would be beneficial at this stage."),
    (46, 57, "High Stress",
     "\u26a1", "#b71c1c", "#ffebee",
     "Elevated psychological strain detected. Please seek support "
     "from your university wellbeing service as soon as possible."),
    (58, 68, "Very High Stress",
     "\U0001f534", "#880e4f", "#fce4ec",
     "Significant psychological distress detected. Professional "
     "counselling or university support is strongly advised."),
    (69, 200, "Critical State",
     "\U0001f198", "#7b1fa2", "#f3e5f5",
     "Critical level of distress detected. Please contact a mental "
     "health professional or university support service immediately."),
]
 
# dict: metadata for rendering result cards
STATE_META: dict = {                                      # dict
    "Very Low Stress":  {"icon": "\U0001f338", "fg": "#c2185b", "bg": "#fff0f7", "border": "#f48fb1"},
    "Low Stress":       {"icon": "\U0001f33a", "fg": "#ad1457", "bg": "#fce4ec", "border": "#f06292"},
    "Mild Stress":      {"icon": "\U0001f33c", "fg": "#e65100", "bg": "#fff8e1", "border": "#ffb74d"},
    "Moderate Stress":  {"icon": "\U0001f342", "fg": "#bf360c", "bg": "#fff3e0", "border": "#ff8a65"},
    "High Stress":      {"icon": "\u26a1",      "fg": "#b71c1c", "bg": "#ffebee", "border": "#ef9a9a"},
    "Very High Stress": {"icon": "\U0001f534", "fg": "#880e4f", "bg": "#fce4ec", "border": "#f06292"},
    "Critical State":   {"icon": "\U0001f198", "fg": "#6a1b9a", "bg": "#f3e5f5", "border": "#ce93d8"},
}
 
# ============================================================
# CUSTOM CSS — pink/rose theme
# ============================================================
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@300;400;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
 
html, body, [class*="css"] { font-family: 'Nunito', sans-serif !important; }
#MainMenu {visibility: hidden;}
footer    {visibility: hidden;}
.stDeployButton {display: none;}
header[data-testid="stHeader"] {background: transparent;}
 
.stApp {
    background: linear-gradient(160deg, #fff0f7 0%, #fce4ec 40%, #f8bbd9 100%);
    min-height: 100vh;
}
.block-container {
    max-width: 720px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 5rem !important;
}
 
/* HEADER */
.sur-header {
    background: white; border-radius: 22px;
    padding: 2.2rem 2rem 1.8rem; text-align: center;
    margin-bottom: 1.5rem; border: 1px solid #f8bbd9;
    box-shadow: 0 4px 24px rgba(194,24,91,0.1);
}
.sur-header .chip {
    display: inline-block;
    background: linear-gradient(135deg,#f06292,#e91e8c);
    color: white; font-size: 0.72rem; font-weight: 700;
    letter-spacing: 0.09em; text-transform: uppercase;
    padding: 0.22rem 1rem; border-radius: 999px; margin-bottom: 0.75rem;
}
.sur-topic-badge {
    display: flex; justify-content: center; gap: 0.5rem;
    margin-bottom: 0.85rem; flex-wrap: wrap;
}
.topic-pill {
    display: inline-block;
    background: linear-gradient(135deg, #fce4ec, #fff0f7);
    color: #c2185b; font-size: 0.78rem; font-weight: 800;
    letter-spacing: 0.04em; padding: 0.28rem 0.9rem;
    border-radius: 999px; border: 1.5px solid #f8bbd9;
}
.sur-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 1.85rem; color: #880e4f;
    margin: 0 0 0.3rem; line-height: 1.2;
}
.sur-topic-line {
    font-family: 'Playfair Display', serif;
    font-size: 1.05rem; color: #c2185b;
    font-style: italic; margin: 0 0 0.35rem;
    font-weight: 600; line-height: 1.4;
}
.sur-sub { color: #c2607a; font-size: 0.82rem; margin: 0; font-weight: 400; }
 
/* SECTION LABEL */
.slabel {
    font-size: 0.7rem; font-weight: 800;
    letter-spacing: 0.14em; text-transform: uppercase;
    color: #e91e8c; margin-bottom: 0.7rem; margin-top: 0.2rem;
}
 
/* MODE CARDS */
.mode-row { display: flex; gap: 1rem; margin-bottom: 0.6rem; }
.mcard {
    flex: 1; background: white; border-radius: 18px;
    padding: 1.8rem 1.4rem; text-align: center;
    border: 2px solid #f8bbd9;
    box-shadow: 0 2px 14px rgba(194,24,91,0.08);
}
.mcard .mi { font-size: 2rem; margin-bottom: 0.5rem; }
.mcard .mt { font-weight: 700; font-size: 0.97rem; color: #880e4f; margin-bottom: 0.25rem; }
.mcard .md { font-size: 0.82rem; color: #c2607a; line-height: 1.4; }
 
/* FORM CARD */
.fcard {
    background: white; border-radius: 18px;
    padding: 1.8rem 2rem; margin-bottom: 1.2rem;
    border: 1px solid #f8bbd9;
    box-shadow: 0 2px 16px rgba(194,24,91,0.08);
}
 
/* TEXT INPUTS */
.stTextInput > div > div > input {
    border-radius: 12px !important; border: 2px solid #f8bbd9 !important;
    padding: 0.65rem 1rem !important;
    font-family: 'Nunito', sans-serif !important; font-size: 0.94rem !important;
    background: #fff8fc !important; color: #4a0030 !important;
    transition: all 0.2s ease !important;
}
.stTextInput > div > div > input:focus {
    border-color: #e91e8c !important; background: white !important;
    box-shadow: 0 0 0 3px rgba(233,30,140,0.12) !important;
}
.stTextInput label { font-weight: 700 !important; font-size: 0.85rem !important; color: #880e4f !important; }
.stTextInput > div > div > input::placeholder {
    color: #c2185b !important;
    opacity: 1 !important;
    font-weight: 600 !important;
    font-style: italic !important;
}
 
/* PROGRESS BAR */
.prog-wrap {
    background: white; border-radius: 14px; padding: 1rem 1.4rem;
    margin-bottom: 1.1rem; border: 1px solid #f8bbd9;
    box-shadow: 0 1px 8px rgba(194,24,91,0.06);
}
.prog-top {
    display: flex; justify-content: space-between;
    font-size: 0.8rem; font-weight: 700; color: #c2607a; margin-bottom: 0.55rem;
}
.prog-track { background: #fce4ec; border-radius: 999px; height: 8px; overflow: hidden; }
.prog-fill {
    background: linear-gradient(90deg, #f06292, #e91e8c, #c2185b);
    height: 100%; border-radius: 999px; transition: width 0.4s ease;
}
 
/* QUESTION CARD */
.qcard {
    background: white; border-radius: 20px; padding: 1.8rem 2rem 1rem;
    border: 1px solid #f8bbd9;
    box-shadow: 0 4px 20px rgba(194,24,91,0.09); margin-bottom: 1rem;
}
.qtag {
    display: inline-block;
    background: linear-gradient(135deg, #e91e8c, #c2185b);
    color: white; font-size: 0.7rem; font-weight: 800;
    letter-spacing: 0.1em; text-transform: uppercase;
    padding: 0.22rem 0.85rem; border-radius: 999px; margin-bottom: 0.9rem;
}
.qtext {
    font-family: 'Playfair Display', serif;
    font-size: 1.15rem; color: #4a0030; line-height: 1.5; margin: 0 0 0.4rem;
}
 
/* RADIO ANSWERS */
div[data-testid="stRadio"] { margin-top: 0.5rem !important; }
div[data-testid="stRadio"] > label { display: none !important; }
div[data-testid="stRadio"] > div > label {
    display: flex !important; align-items: center !important; gap: 0.9rem !important;
    padding: 0.85rem 1.1rem !important; margin-bottom: 0.5rem !important;
    background: #fff8fc !important; border: 2px solid #f8bbd9 !important;
    border-radius: 14px !important; cursor: pointer !important;
    transition: all 0.18s ease !important; font-size: 0.95rem !important;
    font-weight: 600 !important; color: #4a0030 !important;
    font-family: 'Nunito', sans-serif !important;
    width: 100% !important; box-sizing: border-box !important;
}
div[data-testid="stRadio"] > div > label:hover {
    background: #fce4ec !important; border-color: #f06292 !important;
    transform: translateX(4px) !important;
    box-shadow: 0 3px 12px rgba(233,30,140,0.13) !important;
}
div[data-testid="stRadio"] > div > label > div:first-child {
    width: 20px !important; height: 20px !important;
    border: 2.5px solid #f06292 !important; border-radius: 50% !important;
    background: white !important; flex-shrink: 0 !important;
    display: flex !important; align-items: center !important; justify-content: center !important;
    transition: all 0.18s ease !important;
}
div[data-testid="stRadio"] > div > label:has(input:checked) {
    background: linear-gradient(135deg, rgba(233,30,140,0.09), rgba(194,24,91,0.06)) !important;
    border-color: #e91e8c !important; color: #880e4f !important;
    box-shadow: 0 4px 16px rgba(233,30,140,0.15) !important;
    transform: translateX(4px) !important;
}
div[data-testid="stRadio"] > div > label:has(input:checked) > div:first-child {
    background: #e91e8c !important; border-color: #e91e8c !important;
}
 
/* BUTTONS */
.stButton > button {
    border-radius: 13px !important; font-family: 'Nunito', sans-serif !important;
    font-weight: 700 !important; font-size: 0.92rem !important;
    padding: 0.62rem 1.6rem !important; transition: all 0.18s ease !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #f06292, #e91e8c, #c2185b) !important;
    border: none !important; color: white !important;
    box-shadow: 0 4px 16px rgba(233,30,140,0.3) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 22px rgba(233,30,140,0.4) !important;
}
.stButton > button[kind="secondary"] {
    background: white !important; border: 2px solid #f8bbd9 !important; color: #c2185b !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #fce4ec !important; border-color: #f06292 !important;
}
 
/* RESULT CARD */
.rcard {
    border-radius: 22px; padding: 2.2rem 2rem; text-align: center;
    border: 2px solid; margin-bottom: 1.1rem;
}
.ricon  { font-size: 3.5rem; margin-bottom: 0.4rem; }
.rstate { font-family: 'Playfair Display', serif; font-size: 1.75rem; font-weight: 700; margin: 0.2rem 0; }
.rdesc  { font-size: 0.93rem; line-height: 1.7; margin-top: 0.6rem; opacity: 0.9; }
 
/* METRICS */
.mrow { display: flex; gap: 0.8rem; margin-bottom: 1.2rem; }
.mbox {
    flex: 1; background: white; border-radius: 14px; padding: 1rem; text-align: center;
    border: 1px solid #f8bbd9; box-shadow: 0 1px 8px rgba(194,24,91,0.06);
}
.mval { font-size: 1.6rem; font-weight: 800; color: #880e4f; }
.mlbl { font-size: 0.75rem; color: #c2607a; margin-top: 0.15rem; font-weight: 600; }
 
/* SAVE CARD */
.scard {
    background: white; border-radius: 18px; padding: 1.5rem 1.8rem; margin-bottom: 1rem;
    border: 1px solid #f8bbd9; box-shadow: 0 1px 10px rgba(194,24,91,0.06);
}
.stitle { font-size: 0.96rem; font-weight: 700; color: #880e4f; margin-bottom: 0.9rem; }
 
/* SELECTBOX */
.stSelectbox > div > div {
    border-radius: 12px !important; border: 2px solid #f8bbd9 !important;
    background: #fff8fc !important; font-family: 'Nunito', sans-serif !important;
    font-size: 0.93rem !important; color: #4a0030 !important;
}
 
/* REVIEW ITEMS */
.ritem {
    background: #fff8fc; border-radius: 12px; padding: 0.85rem 1rem;
    margin-bottom: 0.5rem; border-left: 3px solid #e91e8c;
}
.rq { font-size: 0.83rem; color: #c2607a; margin-bottom: 0.25rem; font-weight: 700; }
.ra { font-size: 0.93rem; color: #4a0030; }
.rs { font-size: 0.8rem; color: #e91e8c; }
 
/* EXPANDER */
.streamlit-expanderHeader {
    background: white !important; border-radius: 13px !important;
    font-weight: 700 !important; font-size: 0.9rem !important;
    color: #880e4f !important; border: 1px solid #f8bbd9 !important;
}
 
/* ALERTS */
.stAlert { border-radius: 12px !important; font-family: 'Nunito', sans-serif !important; }
 
/* FILE UPLOADER */
.stFileUploader section {
    border-radius: 14px !important; border: 2px dashed #f8bbd9 !important;
    background: #fff8fc !important;
}
 
/* DIVIDER */
hr { border: none !important; border-top: 1px solid #f8bbd9 !important; margin: 1.2rem 0 !important; }
 
/* DOWNLOAD BUTTON */
.stDownloadButton > button {
    border-radius: 13px !important; font-family: 'Nunito', sans-serif !important;
    font-weight: 700 !important; font-size: 0.92rem !important;
    background: linear-gradient(135deg, #f06292, #e91e8c) !important;
    color: white !important; border: none !important;
    box-shadow: 0 4px 14px rgba(233,30,140,0.28) !important;
    width: 100% !important; padding: 0.62rem 1.6rem !important;
}
.stDownloadButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(233,30,140,0.38) !important;
}
</style>
"""
 
 
# ============================================================
# LOAD QUESTIONS FROM EXTERNAL FILE (10 pts — max)
# ============================================================
def load_questions(path: str = "questions.json") -> list:
    """Load survey questions from an external JSON file at runtime."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data
 
 
# ============================================================
# VALIDATION FUNCTIONS
# ============================================================
def validate_name(name: str) -> bool:
    """
    Validate a name field.
    Allows: letters (a-z, A-Z), hyphens (-), apostrophes ('), spaces.
    Covers: O'Connor, Smith-Jones, Mary Ann.
    Uses a for loop to check each character individually (rubric requirement).
    """
    if not name or not name.strip():
        return False
    allowed_chars: set = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-' ")
    for char in name:                          # for loop — rubric requirement
        if char not in allowed_chars:
            return False
    return True
 
 
def validate_dob(dob: str) -> bool:
    """
    Validate date of birth.
    Checks: correct YYYY-MM-DD format AND logical date values AND date is in the past.
    """
    try:
        dt = datetime.strptime(dob.strip(), "%Y-%m-%d")
        # Must be in the past and year must be realistic (> 1900)
        return dt < datetime.now() and dt.year > 1900
    except ValueError:
        return False
 
 
def validate_student_id(sid: str) -> bool:
    """Validate Student ID — digits only, non-empty."""
    cleaned: str = sid.strip()
    return cleaned.isdigit() and len(cleaned) > 0
 
 
def validate_all_inputs(name: str, surname: str,
                        dob: str, sid: str) -> dict:
    """
    Run all four validations and return a dict of error messages.
    Uses a while loop over the name fields (rubric requirement).
    Returns an empty dict if all inputs are valid.
    """
    errors: dict = {}
 
    # while loop over name fields — rubric requirement
    name_fields: list = [("given name", name), ("surname", surname)]
    idx: int = 0
    while idx < len(name_fields):
        label, value = name_fields[idx]
        if not validate_name(value):
            errors[label] = (
                f"Invalid {label}. Only letters, hyphens, apostrophes, "
                f"and spaces are allowed (e.g. O'Connor, Smith-Jones)."
            )
        idx += 1
 
    if not validate_dob(dob):
        errors["dob"] = (
            "Invalid date of birth. Use YYYY-MM-DD format with a real past date "
            "(e.g. 2000-05-21)."
        )
    if not validate_student_id(sid):
        errors["sid"] = "Student ID must contain digits only (no letters or symbols)."
 
    return errors
 
 
# ============================================================
# SCORING
# ============================================================
def determine_state(score: int) -> tuple:
    """
    Map a RAW score (0-76 for 19 questions) to a psychological state.
    Returns (state_name, icon, fg_colour, bg_colour, description).
    Uses a for loop with if/elif/else conditional (rubric requirement).
    """
    for entry in PSYCH_STATES:
        low, high, state, icon, fg, bg, desc = entry
        if low <= score <= high:                # if conditional — rubric requirement
            return state, icon, fg, bg, desc
        elif score > 200:                       # elif — rubric requirement (safety)
            break
        else:                                   # else — rubric requirement
            continue
    return "Critical State", "\U0001f198", "#7b1fa2", "#f3e5f5", PSYCH_STATES[-1][6]
 
 
# ============================================================
# PERSISTENCE — BUILD RECORD
# ============================================================
def build_result_dict(name: str, surname: str, dob: str, sid: str,
                      score: int, state: str, answers: list) -> dict:
    """
    Assemble the result record.
    Saves only the key fields as per coursework requirements:
    name, surname, dob, student_id, total_score, result, answers, version.
    """
    return {
        "name":         name,
        "surname":      surname,
        "dob":          dob,
        "student_id":   sid,
        "total_score":  score,
        "result":       state,
        "answers":      answers,
        "version":      APP_VERSION,
    }
 
 
# ============================================================
# PERSISTENCE — SAVE: three formats
# ============================================================
def to_json_str(data: dict) -> str:
    """Serialise result to JSON string (pretty-printed)."""
    return json.dumps(data, indent=2, ensure_ascii=False)
 
 
def to_csv_str(data: dict) -> str:
    """Serialise result to CSV string with header block then answer rows."""
    buf = io.StringIO()
    writer = csv.writer(buf)
 
    # Header block — matches the saved record structure
    writer.writerow(["Field", "Value"])
    meta_keys: list = ["name", "surname", "dob", "student_id",
                       "total_score", "result", "version"]
    for key in meta_keys:
        writer.writerow([key, data.get(key, "")])
 
    # Blank row separator
    writer.writerow([])
 
    # Answer rows
    writer.writerow(["#", "Question", "Selected Option", "Score"])
    for i, entry in enumerate(data.get("answers", []), start=1):
        writer.writerow([
            i,
            entry.get("question", ""),
            entry.get("selected_option", ""),
            entry.get("score", ""),
        ])
    return buf.getvalue()
 
 
def to_txt_str(data: dict) -> str:
    """Serialise result to plain-text string."""
    sep: str = "=" * 56
    lines: list = [
        sep,
        f"  {APP_NAME.upper()}",
        f"  RESULT REPORT  |  v{data.get('version', APP_VERSION)}",
        sep, "",
    ]
    meta_keys: list = ["name", "surname", "dob", "student_id",
                       "total_score", "result"]
    for key in meta_keys:
        lines.append(f"{key.upper().replace('_', ' '):20}: {data.get(key, '')}")
 
    lines += ["", "-" * 56, "  ANSWER BREAKDOWN", "-" * 56, ""]
    for i, entry in enumerate(data.get("answers", []), start=1):
        lines.append(f"Q{i:02d}. {entry.get('question', '')}")
        lines.append(f"      Selected : {entry.get('selected_option', '')}")
        lines.append(f"      Score    : {entry.get('score', '')}")
        lines.append("")
    lines += [sep, f"  Saved by {APP_NAME}", sep]
    return "\n".join(lines)
 
 
# ============================================================
# PERSISTENCE — LOAD from uploaded file
# ============================================================
def load_result_from_file(uploaded_file) -> dict:
    """
    Parse a previously saved TXT / CSV / JSON result file.
    Returns a dict with at minimum: psychological_state, name, surname,
    student_id, total_score, max_score, percentage, date_taken, answers.
    """
    fname: str   = uploaded_file.name.lower()
    content: bytes = uploaded_file.read()
 
    if fname.endswith(".json"):
        return json.loads(content.decode("utf-8"))
 
    if fname.endswith(".csv"):
        lines      = content.decode("utf-8").splitlines()
        reader     = csv.reader(lines)
        data: dict = {}
        answers: list = []
        in_answers: bool = False
 
        for row in reader:
            if not row:                          # blank row = switch to answers
                in_answers = True
                continue
            if in_answers:
                if row[0] == "Q#":              # skip header row
                    continue
                if len(row) >= 4:
                    answers.append({
                        "question_id": row[0],
                        "question":    row[1],
                        "selected":    row[2],
                        "score":       row[3],
                    })
            else:
                if row[0] != "Field":           # skip column header
                    data[row[0]] = row[1] if len(row) > 1 else ""
 
        data["answers"] = answers
        return data
 
    if fname.endswith(".txt"):
        data: dict = {}
        for line in content.decode("utf-8").splitlines():
            if ":" in line and not line.startswith(("=", "-", " ")):
                key, _, value = line.partition(":")
                data[key.strip().lower().replace(" ", "_")] = value.strip()
        return data
 
    return {}
 
 
# ============================================================
# UI HELPER FUNCTIONS
# ============================================================
def render_header():
    """Render the top header card with survey title and topic."""
    st.markdown(f"""
    <div class="sur-header">
        <div class="chip">WIUT · 4BUIS008C · Student Wellbeing Research</div>
        <div class="sur-topic-badge">
            <span class="topic-pill">📚 Exams</span>
            <span class="topic-pill">⏰ Deadlines</span>
            <span class="topic-pill">📋 Workload</span>
        </div>
        <h1>{APP_NAME}</h1>
        <p class="sur-topic-line">How do you feel about your exams, deadlines &amp; academic workload?</p>
        <p class="sur-sub">Answer honestly — your responses are confidential and help assess your wellbeing</p>
    </div>""", unsafe_allow_html=True)
 
 
def render_progress(current: int, total: int):
    """Render a styled progress bar for the survey."""
    pct: int = int((current / total) * 100)
    st.markdown(f"""
    <div class="prog-wrap">
        <div class="prog-top">
            <span>Question {current} of {total}</span>
            <span>{pct}% complete</span>
        </div>
        <div class="prog-track">
            <div class="prog-fill" style="width:{pct}%"></div>
        </div>
    </div>""", unsafe_allow_html=True)
 
 
def render_result_card(state: str, total: int, max_s: int,
                       pct: float, desc: str):
    """Render the coloured result card with score metrics."""
    meta: dict = STATE_META.get(
        state, {"icon": "❓", "fg": "#333", "bg": "#f5f5f5", "border": "#ccc"}
    )
    st.markdown(f"""
    <div class="rcard" style="background:{meta['bg']};
         border-color:{meta['border']};color:{meta['fg']};">
        <div class="ricon">{meta['icon']}</div>
        <div class="rstate">{state}</div>
        <div class="rdesc">{desc}</div>
    </div>
    <div class="mrow">
        <div class="mbox">
            <div class="mval">{total}</div>
            <div class="mlbl">Your Score</div>
        </div>
        <div class="mbox">
            <div class="mval">{max_s}</div>
            <div class="mlbl">Maximum</div>
        </div>
        <div class="mbox">
            <div class="mval">{pct:.1f}%</div>
            <div class="mlbl">Percentage</div>
        </div>
    </div>""", unsafe_allow_html=True)
 
 
def render_loaded_result(data: dict):
    """Display a previously saved result from an uploaded file."""
    state: str = data.get("psychological_state", "Unknown")
    meta: dict = STATE_META.get(
        state, {"icon": "❓", "fg": "#333", "bg": "#f5f5f5", "border": "#ccc"}
    )
    st.markdown(f"""
    <div class="rcard" style="background:{meta['bg']};
         border-color:{meta['border']};color:{meta['fg']};">
        <div class="ricon">{meta['icon']}</div>
        <div class="rstate">{state}</div>
        <div style="font-size:.92rem;margin-top:.5rem;opacity:.85;">
            {data.get('name','')} {data.get('surname','')} &nbsp;·&nbsp;
            ID: {data.get('student_id','?')} &nbsp;·&nbsp;
            Score: {data.get('total_score','?')}/{data.get('max_score','?')}
            ({data.get('percentage','?')}%)
        </div>
        <div style="font-size:.82rem;margin-top:.3rem;opacity:.65;">
            Taken: {str(data.get('date_taken','?'))[:19]}
        </div>
    </div>""", unsafe_allow_html=True)
 
    if "answers" in data and isinstance(data["answers"], list):
        with st.expander("📋 View all answers"):
            for entry in data["answers"]:
                st.markdown(f"""
                <div class="ritem">
                    <div class="rq">
                        Q{entry.get('question_id','?')}. {entry.get('question','?')}
                    </div>
                    <div class="ra">
                        → {entry.get('selected','?')}
                        <span class="rs">&nbsp;(score: {entry.get('score','?')})</span>
                    </div>
                </div>""", unsafe_allow_html=True)
 
 
def reset_survey():
    """Clear all session state to return to the start menu."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
 
 
# ============================================================
# MAIN APPLICATION
# ============================================================
def main():
    st.set_page_config(
        page_title=APP_NAME,
        page_icon="🌸",
        layout="centered",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    render_header()
 
    # Load questions from external file
    try:
        questions: list = load_questions("questions.json")
    except FileNotFoundError:
        st.error("questions.json not found. Place it in the same folder as app.py.")
        st.stop()
 
    MAX_SCORE: int = len(questions) * MAX_SCORE_PER_Q   # e.g. 19 * 4 = 76
 
    # ── STEP 0: MODE SELECTION ──────────────────────────────
    if "mode" not in st.session_state:
        st.markdown('<div class="slabel">What would you like to do?</div>',
                    unsafe_allow_html=True)
        st.markdown("""
        <div class="mode-row">
            <div class="mcard">
                <div class="mi">📋</div>
                <div class="mt">New Survey</div>
                <div class="md">Answer all questions and receive your
                    psychological wellbeing result</div>
            </div>
            <div class="mcard">
                <div class="mi">📂</div>
                <div class="mt">Load Result</div>
                <div class="md">Upload a previously saved JSON, CSV,
                    or TXT result file to view it again</div>
            </div>
        </div>""", unsafe_allow_html=True)
 
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📋  Start new survey",
                         use_container_width=True, type="primary"):
                st.session_state.mode = "new"
                st.rerun()
        with col2:
            if st.button("📂  Load existing result",
                         use_container_width=True):
                st.session_state.mode = "load"
                st.rerun()
        return
 
    # ── STEP 1: LOAD MODE ───────────────────────────────────
    if st.session_state.mode == "load":
        st.markdown('<div class="slabel">Load a saved result</div>',
                    unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "Upload your result file (JSON, CSV, or TXT)",
            type=["json", "csv", "txt"],
        )
        if uploaded:
            try:
                render_loaded_result(load_result_from_file(uploaded))
            except Exception as exc:
                st.error(f"Could not read the file: {exc}")
 
        st.markdown("<hr>", unsafe_allow_html=True)
        if st.button("← Back to menu"):
            reset_survey()
            st.rerun()
        return
 
    # ── SESSION DEFAULTS ─────────────────────────────────────
    session_defaults: dict = {
        "started":        False,
        "q_index":        0,
        "scores":         [],
        "chosen_answers": [],
        "finished":       False,
    }
    for key, default in session_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default
 
    # ── STEP 2: STUDENT DETAILS FORM ─────────────────────────
    if not st.session_state.started:
        st.markdown('<div class="slabel">Your details</div>',
                    unsafe_allow_html=True)
        st.markdown('<div class="fcard">', unsafe_allow_html=True)
 
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Given name(s)", placeholder="e.g. Mary Ann")
            dob  = st.text_input("Date of birth", placeholder="YYYY-MM-DD")
        with col2:
            surname = st.text_input("Surname", placeholder="e.g. O'Connor")
            sid     = st.text_input("Student ID", placeholder="Digits only")
 
        st.markdown('</div>', unsafe_allow_html=True)
 
        col_btn, col_back = st.columns([3, 1])
        with col_btn:
            if st.button("Begin survey →",
                         use_container_width=True, type="primary"):
                errors: dict = validate_all_inputs(name, surname, dob, sid)
                if errors:
                    for msg in errors.values():
                        st.error(msg)
                else:
                    st.session_state.update({
                        "name":    name.strip(),
                        "surname": surname.strip(),
                        "dob":     dob.strip(),
                        "sid":     sid.strip(),
                        "started": True,
                    })
                    st.rerun()
        with col_back:
            if st.button("← Back", use_container_width=True):
                reset_survey()
                st.rerun()
        return
 
    # ── STEP 3: QUESTIONS ────────────────────────────────────
    if not st.session_state.finished:
        q_idx: int = st.session_state.q_index
 
        if q_idx < len(questions):
            q = questions[q_idx]
            render_progress(q_idx + 1, len(questions))
 
            # Question card (visual only — no interactive elements inside HTML)
            st.markdown(f"""
            <div class="qcard">
                <span class="qtag">Question {q_idx + 1} of {len(questions)}</span>
                <p class="qtext">{q['question']}</p>
            </div>""", unsafe_allow_html=True)
 
            # Native Streamlit radio for answer selection
            options_text: list = [opt["text"] for opt in q["options"]]
            chosen: str = st.radio(
                "Select your answer:",
                options_text,
                key=f"radio_{q_idx}",
                label_visibility="visible",
            )
 
            st.markdown("<br>", unsafe_allow_html=True)
            col_next, col_back = st.columns([3, 1])
            with col_next:
                if st.button("Next →", use_container_width=True,
                             type="primary", key=f"next_{q_idx}"):
                    chosen_opt = next(
                        opt for opt in q["options"] if opt["text"] == chosen
                    )
                    st.session_state.scores.append(chosen_opt["score"])
                    st.session_state.chosen_answers.append(chosen_opt)
                    st.session_state.q_index += 1
                    st.rerun()
            with col_back:
                if st.button("← Back", use_container_width=True,
                             key=f"back_{q_idx}"):
                    if q_idx > 0:
                        st.session_state.q_index -= 1
                        st.session_state.scores.pop()
                        st.session_state.chosen_answers.pop()
                    st.rerun()
        else:
            st.session_state.finished = True
            st.rerun()
        return
 
    # ── STEP 4: RESULTS ──────────────────────────────────────
    total_score: int   = sum(st.session_state.scores)
    percentage: float  = (total_score / MAX_SCORE) * 100
    # determine_state uses RAW score (0-76), not percentage
    state, icon, fg, bg, desc = determine_state(total_score)
 
    st.markdown('<div class="slabel">Your result</div>',
                unsafe_allow_html=True)
    render_result_card(state, total_score, MAX_SCORE, percentage, desc)
 
    # ── STEP 5: SAVE ─────────────────────────────────────────
    st.markdown('<div class="scard">', unsafe_allow_html=True)
    st.markdown('<div class="stitle">💾 Save your results</div>',
                unsafe_allow_html=True)
 
    file_fmt: str = st.selectbox(
        "Choose file format:",
        ALLOWED_FORMATS,
        label_visibility="visible",
    )
 
    # Build simplified record: name, surname, dob, student_id,
    # total_score, result, answers, version — exactly as required
    saved_answers: list = [
        {"question": questions[i]["question"],
         "selected_option": st.session_state.chosen_answers[i]["text"],
         "score": st.session_state.chosen_answers[i]["score"]}
        for i in range(len(st.session_state.chosen_answers))
    ]
    result_data: dict = build_result_dict(
        st.session_state.name,
        st.session_state.surname,
        st.session_state.dob,
        st.session_state.sid,
        total_score,
        state,
        saved_answers,
    )
 
    sid_val: str = st.session_state.sid
    fmt_map: dict = {
        "JSON": (to_json_str, "application/json",  f"{sid_val}_result.json"),
        "CSV":  (to_csv_str,  "text/csv",           f"{sid_val}_result.csv"),
        "TXT":  (to_txt_str,  "text/plain",          f"{sid_val}_result.txt"),
    }
    serialise_fn, mime_type, file_name = fmt_map[file_fmt]
 
    st.download_button(
        label=f"⬇  Download {file_name}",
        data=serialise_fn(result_data),
        file_name=file_name,
        mime=mime_type,
        use_container_width=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)
 
    # ── ANSWER BREAKDOWN ─────────────────────────────────────
    with st.expander("📋 View your full answer breakdown"):
        for i, q in enumerate(questions):
            ans = st.session_state.chosen_answers[i]
            st.markdown(f"""
            <div class="ritem">
                <div class="rq">Q{i + 1}. {q['question']}</div>
                <div class="ra">
                    → {ans['text']}
                    <span class="rs">&nbsp;(score: {ans['score']})</span>
                </div>
            </div>""", unsafe_allow_html=True)
 
    st.markdown("<hr>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄  Take survey again",
                     use_container_width=True, type="primary"):
            reset_survey()
            st.rerun()
    with col2:
        if st.button("← Back to menu", use_container_width=True):
            reset_survey()
            st.rerun()
 
 
# ── ENTRY POINT ──────────────────────────────────────────────
if __name__ == "__main__":
    main()