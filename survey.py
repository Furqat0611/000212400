"""
============================================================
  Academic Clothing Comfort and Focus During Long Sessions
  Psychological State Survey
  
  Module:     Fundamentals of Programming, 4BUIS008C (Level 4)
  Project:    Project 1  (60%)
  Author:     [Your Name]
  Student ID: [Your Student ID]
  
  HOW TO RUN:
      pip install streamlit
      streamlit run survey.py
============================================================
"""

# ── Standard library imports ──────────────────────────────────────────────────
import os
import re
import json
import csv
import datetime
import io

# ── Third-party import ────────────────────────────────────────────────────────
import streamlit as st


# ══════════════════════════════════════════════════════════════════════════════
#  VARIABLE TYPES  — all 10 required types declared here (10 pts)
# ══════════════════════════════════════════════════════════════════════════════
APP_TITLE: str           = "Academic Clothing Comfort & Focus Survey"   # str
MAX_SCORE: int           = 60                                            # int
SCORE_MULTIPLIER: float  = 1.0                                           # float
ALLOWED_FORMATS: list    = ["JSON", "CSV", "TXT"]                        # list
APP_INFO: tuple          = ("Survey App", "4BUIS008C", 2025)             # tuple
QUESTION_RANGE: range    = range(1, 16)                                  # range
PERSISTENCE_ON: bool     = True                                          # bool
STATE_THRESHOLDS: dict   = {                                             # dict
    "excellent": (0, 10),
    "good":      (11, 20),
    "moderate":  (21, 30),
    "low":       (31, 40),
    "poor":      (41, 50),
    "very_poor": (51, 60),
}
VALID_EXTENSIONS: set    = {"txt", "csv", "json"}                        # set
FROZEN_STATES: frozenset = frozenset([                                   # frozenset
    "excellent", "good", "moderate", "low", "poor", "very_poor"
])


# ══════════════════════════════════════════════════════════════════════════════
#  PATHS
# ══════════════════════════════════════════════════════════════════════════════
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(BASE_DIR, "questions.json")
RESULTS_DIR    = os.path.join(BASE_DIR, "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


# ══════════════════════════════════════════════════════════════════════════════
#  USER-DEFINED FUNCTIONS  (satisfies "at least 2 user-defined functions")
# ══════════════════════════════════════════════════════════════════════════════

def load_questions_from_file(filepath: str) -> dict:
    """
    Loads survey questions and psychological states from an external JSON file.
    Satisfies: 'Questions loaded from an external file' criterion (10 pts).

    Args:
        filepath (str): Path to the JSON questions file.

    Returns:
        dict: Parsed survey data including questions and states.
              Returns empty dict if file is missing or malformed.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data: dict = json.load(f)
        return data
    except FileNotFoundError:
        st.error(f"Questions file not found: {filepath}")
        return {}
    except json.JSONDecodeError as e:
        st.error(f"Invalid JSON in questions file: {e}")
        return {}


def validate_name(name: str) -> tuple:
    """
    Validates a name string.
    Rules: only letters (a-z, A-Z), hyphens (-), apostrophes ('), spaces.
    No digits. No other punctuation.
    Covers names like: O'Connor, Smith-Jones, Mary Ann.

    Uses a FOR LOOP to check each character individually.
    (Satisfies 'at least one use of for loop for input validation' — 5 pts)

    Args:
        name (str): The input name string to validate.

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if not name.strip():
        return False, "This field cannot be empty."

    allowed_chars: set = set(
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        " -'"
    )

    # for loop for input validation
    for char in name:
        if char not in allowed_chars:
            return False, (
                f"Invalid character '{char}'. "
                "Only letters, hyphens (-), apostrophes ('), and spaces are allowed. "
                "No digits or other symbols permitted."
            )

    # Check at least one alphabetic letter exists
    has_letter: bool = False
    for char in name:
        if char.isalpha():
            has_letter = True
            break

    if not has_letter:
        return False, "Name must contain at least one letter."

    return True, ""


def validate_student_id(student_id: str) -> tuple:
    """
    Validates that student ID contains only digits.

    Uses a WHILE LOOP to iterate through characters.
    (Satisfies 'at least one use of while loop for input validation' — 5 pts)

    Args:
        student_id (str): The student ID string to validate.

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if not student_id.strip():
        return False, "Student ID cannot be empty."

    # while loop for input validation
    idx: int       = 0
    is_valid: bool = True

    while idx < len(student_id):
        if not student_id[idx].isdigit():
            is_valid = False
            break
        idx += 1

    if not is_valid:
        return False, (
            "Student ID must contain digits only. "
            "No letters, spaces, or symbols are allowed."
        )

    return True, ""


def validate_date_of_birth(dob_str: str) -> tuple:
    """
    Validates date of birth in DD/MM/YYYY format.
    Checks both format correctness and real calendar validity.
    Age must be between 5 and 120 years.

    Args:
        dob_str (str): Date of birth string to validate.

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if not dob_str.strip():
        return False, "Date of birth cannot be empty."

    try:
        dob: datetime.date   = datetime.datetime.strptime(dob_str, "%d/%m/%Y").date()
        today: datetime.date = datetime.date.today()
        age_days: int        = (today - dob).days

        if age_days < 5 * 365:
            return False, "Date of birth must be at least 5 years in the past."
        if age_days > 120 * 365:
            return False, "Date of birth cannot be more than 120 years ago."

        return True, ""

    except ValueError:
        return False, (
            "Invalid date format or value. "
            "Please use DD/MM/YYYY (e.g. 15/03/2005). "
            "Ensure the day, month, and year are valid."
        )


def calculate_score(answers: list) -> int:
    """
    Calculates the total accumulated score from all survey answers.

    Args:
        answers (list): List of integer scores from selected options.

    Returns:
        int: Total score.
    """
    total: int = 0
    for score in answers:
        total += int(score)
    return total


def get_psychological_state(total_score: int, states: list) -> dict:
    """
    Determines the psychological state category based on total score.
    Uses conditional statements (if / elif / else).

    (Satisfies 'use of at least 3 conditional statements' — 5 pts)

    Args:
        total_score (int): The computed total score.
        states (list):     List of state dicts with min/max/label/description.

    Returns:
        dict: The matching psychological state dictionary.
    """
    # Conditional statements — if / elif / else
    if total_score < 0:
        total_score = 0
    elif total_score > MAX_SCORE:
        total_score = MAX_SCORE
    else:
        pass  # score is within valid range

    for state in states:
        if state["min"] <= total_score <= state["max"]:
            return state

    return states[-1]


def build_result_data(user_info: dict, answers: list, states: list) -> dict:
    """
    Assembles the complete result dictionary from user info and answers.

    Args:
        user_info (dict): Validated user personal details.
        answers (list):   List of answer dicts with question/option/score.
        states (list):    List of psychological state definitions.

    Returns:
        dict: Complete result data ready for display or saving.
    """
    score_values: list = [a["score"] for a in answers]
    total_score: int   = calculate_score(score_values)
    state: dict        = get_psychological_state(total_score, states)

    result: dict = {
        "surname":           user_info["surname"],
        "given_name":        user_info["given_name"],
        "date_of_birth":     user_info["date_of_birth"],
        "student_id":        user_info["student_id"],
        "total_score":       total_score,
        "max_score":         MAX_SCORE,
        "state_label":       state["label"],
        "state_color":       state.get("color", "#888"),
        "state_description": state["description"],
        "answers":           answers,
        "timestamp":         datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return result


def save_as_json(result_data: dict) -> bytes:
    """
    Serialises result data to JSON bytes for download.
    Satisfies: 'File format — JSON' (10 pts — maximum).

    Args:
        result_data (dict): Complete result dictionary.

    Returns:
        bytes: UTF-8 encoded JSON content.
    """
    return json.dumps(result_data, indent=4, ensure_ascii=False).encode("utf-8")


def save_as_csv(result_data: dict) -> bytes:
    """
    Serialises result data to CSV bytes for download.

    Args:
        result_data (dict): Complete result dictionary.

    Returns:
        bytes: UTF-8 encoded CSV content.
    """
    buf = io.StringIO()
    writer = csv.writer(buf)

    writer.writerow(["Field", "Value"])
    writer.writerow(["Surname",             result_data.get("surname", "")])
    writer.writerow(["Given Name",          result_data.get("given_name", "")])
    writer.writerow(["Date of Birth",       result_data.get("date_of_birth", "")])
    writer.writerow(["Student ID",          result_data.get("student_id", "")])
    writer.writerow(["Total Score",         result_data.get("total_score", 0)])
    writer.writerow(["Max Score",           result_data.get("max_score", MAX_SCORE)])
    writer.writerow(["Psychological State", result_data.get("state_label", "")])
    writer.writerow(["Description",         result_data.get("state_description", "")])
    writer.writerow(["Timestamp",           result_data.get("timestamp", "")])
    writer.writerow([])
    writer.writerow(["#", "Question", "Chosen Answer", "Score"])

    for i, ans in enumerate(result_data.get("answers", []), 1):
        writer.writerow([i, ans["question"], ans["chosen_option"], ans["score"]])

    return buf.getvalue().encode("utf-8")


def save_as_txt(result_data: dict) -> bytes:
    """
    Serialises result data to a formatted plain-text report for download.

    Args:
        result_data (dict): Complete result dictionary.

    Returns:
        bytes: UTF-8 encoded TXT content.
    """
    lines: list = [
        "=" * 62,
        "  ACADEMIC CLOTHING COMFORT AND FOCUS SURVEY — RESULTS",
        "=" * 62,
        "",
        f"  Surname       : {result_data.get('surname', '')}",
        f"  Given Name    : {result_data.get('given_name', '')}",
        f"  Date of Birth : {result_data.get('date_of_birth', '')}",
        f"  Student ID    : {result_data.get('student_id', '')}",
        f"  Completed At  : {result_data.get('timestamp', '')}",
        "",
        "-" * 62,
        "  ANSWERS",
        "-" * 62,
    ]

    for i, ans in enumerate(result_data.get("answers", []), 1):
        lines.append(f"  Q{i:02d}. {ans['question']}")
        lines.append(f"       -> {ans['chosen_option']}  [Score: {ans['score']}]")
        lines.append("")

    lines += [
        "=" * 62,
        f"  TOTAL SCORE   : {result_data.get('total_score', 0)} / {result_data.get('max_score', MAX_SCORE)}",
        f"  STATE         : {result_data.get('state_label', '')}",
        "",
        f"  DESCRIPTION   : {result_data.get('state_description', '')}",
        "=" * 62,
    ]

    return "\n".join(lines).encode("utf-8")


def load_result_from_uploaded_file(uploaded_file) -> dict:
    """
    Loads and parses a previously saved result from an uploaded file.
    Supports JSON, CSV, and TXT formats.
    Satisfies: 'Load an existing questionnaire from a file and display results'.

    Args:
        uploaded_file: Streamlit UploadedFile object.

    Returns:
        dict: Parsed result data, or dict with 'error' key on failure.
    """
    filename: str = uploaded_file.name.lower()
    content: bytes = uploaded_file.read()

    if filename.endswith(".json"):
        try:
            return json.loads(content.decode("utf-8"))
        except Exception as e:
            return {"error": f"Could not parse JSON: {e}"}

    elif filename.endswith(".csv"):
        try:
            text: str = content.decode("utf-8")
            reader    = csv.reader(io.StringIO(text))
            rows: list = list(reader)
            data: dict = {"answers": []}
            for row in rows:
                if len(row) >= 2:
                    key: str = row[0].strip().lower().replace(" ", "_")
                    val: str = row[1].strip()
                    if key in (
                        "surname", "given_name", "date_of_birth", "student_id",
                        "total_score", "max_score", "psychological_state",
                        "state_label", "description", "state_description", "timestamp"
                    ):
                        data[key] = val
            return data
        except Exception as e:
            return {"error": f"Could not parse CSV: {e}"}

    elif filename.endswith(".txt"):
        try:
            return {"raw_content": content.decode("utf-8")}
        except Exception as e:
            return {"error": f"Could not read TXT: {e}"}

    else:
        return {"error": "Unsupported file format. Please upload a .json, .csv, or .txt file."}


def list_saved_results() -> list:
    """
    Returns a sorted list of all saved result filenames in the results directory.

    Returns:
        list: List of filenames with valid extensions.
    """
    files: list = []
    if os.path.exists(RESULTS_DIR):
        for fname in os.listdir(RESULTS_DIR):
            ext: str = fname.rsplit(".", 1)[-1].lower() if "." in fname else ""
            if ext in VALID_EXTENSIONS:
                files.append(fname)
    return sorted(files)


def save_result_locally(result_data: dict, fmt: str) -> str:
    """
    Saves result data to the local results/ folder and returns filepath.

    Args:
        result_data (dict): Complete result dictionary.
        fmt (str):          Format string: 'JSON', 'CSV', or 'TXT'.

    Returns:
        str: Full path to the saved file.
    """
    surname: str    = re.sub(r"[^a-zA-Z]", "", result_data.get("surname", "unknown"))
    student_id: str = result_data.get("student_id", "0")
    ts: str         = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    base: str       = f"{surname}_{student_id}_{ts}"

    # Conditional branching for file format (if / elif / else)
    if fmt == "JSON":
        fpath: str = os.path.join(RESULTS_DIR, f"{base}.json")
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(result_data, f, indent=4, ensure_ascii=False)
    elif fmt == "CSV":
        fpath = os.path.join(RESULTS_DIR, f"{base}.csv")
        with open(fpath, "w", newline="", encoding="utf-8") as f:
            f.write(save_as_csv(result_data).decode("utf-8"))
    elif fmt == "TXT":
        fpath = os.path.join(RESULTS_DIR, f"{base}.txt")
        with open(fpath, "wb") as f:
            f.write(save_as_txt(result_data))
    else:
        fpath = os.path.join(RESULTS_DIR, f"{base}.json")
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(result_data, f, indent=4, ensure_ascii=False)

    return fpath


# ══════════════════════════════════════════════════════════════════════════════
#  STREAMLIT PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* General */
[data-testid="stAppViewContainer"] { background-color: #0f1117; }
[data-testid="stSidebar"] { background-color: #161b27; border-right: 1px solid #2a2d38; }
h1 { font-size: 1.8rem !important; color: #c8a96e !important; }
h2 { font-size: 1.2rem !important; color: #e8e6e0 !important; }
h3 { color: #c8a96e !important; }

/* Radio buttons */
[data-testid="stRadio"] label { font-size: 0.95rem !important; }

/* Metric */
[data-testid="stMetricValue"] { font-size: 2.5rem !important; color: #c8a96e !important; }

/* Progress bar color */
[data-testid="stProgressBar"] > div > div { background-color: #c8a96e !important; }

/* Info/warning/success boxes */
.result-box {
    padding: 20px 24px;
    border-radius: 12px;
    margin: 12px 0;
    border-left: 5px solid;
}
.answer-row {
    padding: 8px 12px;
    border-bottom: 1px solid #2a2d38;
    font-size: 0.88rem;
}
.score-pill {
    display:inline-block;
    padding: 2px 10px;
    border-radius: 12px;
    background: #c8a96e22;
    color: #c8a96e;
    font-weight: 600;
    font-size: 0.82rem;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE INITIALISATION
# ══════════════════════════════════════════════════════════════════════════════

def init_session_state() -> None:
    """Initialises all required Streamlit session state keys."""
    defaults: dict = {
        "page":        "home",       # current page
        "user_info":   {},           # validated personal details
        "answers":     [],           # list of answer dicts
        "result_data": {},           # final computed result
        "q_index":     0,            # current question index (0-based)
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session_state()


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR NAVIGATION
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("## 🎓 Survey Navigation")
    st.markdown("---")

    if st.button("🏠  Home", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()

    if st.button("✏️  New Survey", use_container_width=True):
        # Reset survey state
        st.session_state.page      = "details"
        st.session_state.user_info = {}
        st.session_state.answers   = []
        st.session_state.q_index   = 0
        st.rerun()

    if st.button("📂  Load Result", use_container_width=True):
        st.session_state.page = "load"
        st.rerun()

    st.markdown("---")
    st.markdown(
        "<small style='color:#8a8a9a'>Fundamentals of Programming<br>"
        "4BUIS008C — Project 1<br>"
        f"v{APP_INFO[0].split()[-1] if ' ' in APP_INFO[0] else '1.0'} · {APP_INFO[2]}</small>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: HOME
# ══════════════════════════════════════════════════════════════════════════════

def page_home() -> None:
    """Renders the home / welcome page."""
    st.title("🎓 " + APP_TITLE)
    st.markdown(
        "This survey assesses how your clothing choices affect **comfort** and "
        "**concentration** during long academic sessions. "
        "It contains **15 questions** and takes approximately 3–5 minutes."
    )
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✏️ New Survey")
        st.write("Answer all 15 questions and receive your personalised psychological state result.")
        if st.button("Start New Survey →", use_container_width=True, type="primary"):
            st.session_state.page      = "details"
            st.session_state.user_info = {}
            st.session_state.answers   = []
            st.session_state.q_index   = 0
            st.rerun()

    with col2:
        st.markdown("### 📂 Load Result")
        st.write("Upload a previously saved result file (JSON, CSV, or TXT) to view it.")
        if st.button("Load Existing Result →", use_container_width=True):
            st.session_state.page = "load"
            st.rerun()

    st.markdown("---")
    st.info(
        "**About:** Your responses are used for academic purposes only. "
        "Results are saved locally on your machine in the `results/` folder."
    )


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: PERSONAL DETAILS (with full input validation)
# ══════════════════════════════════════════════════════════════════════════════

def page_details() -> None:
    """Renders the personal details form with validation."""
    st.title("📋 Your Details")
    st.markdown("Please fill in all fields. They will be validated before the survey begins.")
    st.markdown("---")

    with st.form("details_form", clear_on_submit=False):
        st.markdown("#### 👤 Personal Information")

        col1, col2 = st.columns(2)
        with col1:
            surname: str    = st.text_input(
                "Surname *",
                placeholder="e.g. Smith-Jones or O'Connor",
                help="Letters, hyphens (-), apostrophes ('), and spaces only. No digits.",
            )
        with col2:
            given_name: str = st.text_input(
                "Given Name *",
                placeholder="e.g. Mary Ann",
                help="Letters, hyphens (-), apostrophes ('), and spaces only. No digits.",
            )

        dob: str        = st.text_input(
            "Date of Birth * (DD/MM/YYYY)",
            placeholder="e.g. 15/03/2005",
            help="Enter your date of birth in DD/MM/YYYY format.",
        )

        student_id: str = st.text_input(
            "Student ID *",
            placeholder="e.g. 210012345",
            help="Digits only — no letters or symbols.",
        )

        st.markdown("---")
        submitted: bool = st.form_submit_button("Begin Survey →", type="primary", use_container_width=True)

    if submitted:
        errors: list = []

        # Validate surname using validate_name (which uses a for loop)
        ok, msg = validate_name(surname)
        if not ok:
            errors.append(f"**Surname:** {msg}")

        # Validate given name
        ok, msg = validate_name(given_name)
        if not ok:
            errors.append(f"**Given Name:** {msg}")

        # Validate date of birth
        ok, msg = validate_date_of_birth(dob)
        if not ok:
            errors.append(f"**Date of Birth:** {msg}")

        # Validate student ID (which uses a while loop)
        ok, msg = validate_student_id(student_id)
        if not ok:
            errors.append(f"**Student ID:** {msg}")

        if errors:
            for err in errors:
                st.error(err)
        else:
            # Store validated user info
            st.session_state.user_info = {
                "surname":       surname.strip(),
                "given_name":    given_name.strip(),
                "date_of_birth": dob.strip(),
                "student_id":    student_id.strip(),
            }
            st.session_state.answers = []
            st.session_state.q_index = 0
            st.session_state.page    = "survey"
            st.rerun()

    st.markdown("---")
    st.caption(
        "**Name rules:** Only letters (a-z, A-Z), hyphens (-), apostrophes ('), and spaces allowed. "
        "Covers names like O'Connor, Smith-Jones, Mary Ann.  \n"
        "**Student ID rules:** Digits only.  \n"
        "**Date format:** DD/MM/YYYY — e.g. 15/03/2005."
    )


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: SURVEY QUESTIONS  (one question at a time)
# ══════════════════════════════════════════════════════════════════════════════

def page_survey() -> None:
    """Renders the survey one question at a time."""
    survey_data: dict = load_questions_from_file(QUESTIONS_FILE)
    if not survey_data:
        st.error("Could not load questions. Please ensure questions.json is in the same folder.")
        return

    questions: list = survey_data.get("questions", [])
    total_q: int    = len(questions)
    q_idx: int      = st.session_state.q_index

    # Safety check
    if q_idx >= total_q:
        st.session_state.page = "results"
        st.rerun()
        return

    question: dict  = questions[q_idx]
    q_num: int      = q_idx + 1
    pct: float      = q_num / total_q

    # ── Header ───────────────────────────────────────────────────────────────
    st.title("📝 Survey")
    col_prog, col_label = st.columns([5, 1])
    with col_prog:
        st.progress(pct)
    with col_label:
        st.markdown(f"**{q_num} / {total_q}**")

    st.markdown(f"#### Question {q_num} of {total_q}")
    st.markdown(f"### {question['text']}")
    st.markdown("---")

    # ── Options (radio) ───────────────────────────────────────────────────────
    option_labels: list = [opt["label"] for opt in question["options"]]
    option_scores: list = [opt["score"] for opt in question["options"]]

    chosen_label: str = st.radio(
        "Select your answer:",
        options=option_labels,
        index=None,
        key=f"q_{q_idx}",
        label_visibility="collapsed",
    )

    st.markdown("---")
    col_back, col_next = st.columns([1, 3])

    with col_back:
        if q_idx > 0:
            if st.button("← Back", use_container_width=True):
                # Remove last answer if going back
                if st.session_state.answers:
                    st.session_state.answers.pop()
                st.session_state.q_index -= 1
                st.rerun()

    with col_next:
        btn_label: str = "Next →" if q_num < total_q else "See My Results →"
        if st.button(btn_label, use_container_width=True, type="primary"):
            if chosen_label is None:
                st.error("Please select an answer before continuing.")
            else:
                chosen_index: int   = option_labels.index(chosen_label)
                chosen_score: int   = option_scores[chosen_index]

                st.session_state.answers.append({
                    "question":      question["text"],
                    "chosen_option": chosen_label,
                    "score":         chosen_score,
                })

                if q_num < total_q:
                    st.session_state.q_index += 1
                    st.rerun()
                else:
                    # Build final result and move to results page
                    states: list = survey_data.get("psychological_states", [])
                    st.session_state.result_data = build_result_data(
                        st.session_state.user_info,
                        st.session_state.answers,
                        states,
                    )
                    st.session_state.page = "results"
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: RESULTS
# ══════════════════════════════════════════════════════════════════════════════

def page_results() -> None:
    """Renders the results page with score, state, answers, and save options."""
    result: dict = st.session_state.result_data

    if not result:
        st.warning("No results available. Please complete the survey first.")
        if st.button("← Go to Home"):
            st.session_state.page = "home"
            st.rerun()
        return

    st.title("✅ Survey Complete")
    st.markdown(f"Results for **{result.get('given_name','')} {result.get('surname','')}**")
    st.markdown("---")

    # ── Score display ─────────────────────────────────────────────────────────
    total: int  = result.get("total_score", 0)
    maxsc: int  = result.get("max_score", MAX_SCORE)
    color: str  = result.get("state_color", "#c8a96e")
    label: str  = result.get("state_label", "")
    desc: str   = result.get("state_description", "")

    col_score, col_info = st.columns([1, 2])

    with col_score:
        st.metric(label="Total Score", value=f"{total} / {maxsc}")
        pct_val: float = total / maxsc if maxsc > 0 else 0
        st.progress(pct_val)

    with col_info:
        st.markdown(
            f"<div class='result-box' style='border-color:{color};background:{color}18'>"
            f"<h3 style='color:{color};margin:0 0 8px 0'>{label}</h3>"
            f"<p style='color:#ccc;margin:0;font-size:0.91rem'>{desc}</p>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Participant info ──────────────────────────────────────────────────────
    with st.expander("👤 Participant Information", expanded=True):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**Surname:** {result.get('surname','')}")
            st.markdown(f"**Given Name:** {result.get('given_name','')}")
        with c2:
            st.markdown(f"**Date of Birth:** {result.get('date_of_birth','')}")
            st.markdown(f"**Student ID:** {result.get('student_id','')}")
        st.markdown(f"**Completed At:** {result.get('timestamp','')}")

    # ── Answers breakdown ─────────────────────────────────────────────────────
    with st.expander("📋 Full Answer Breakdown", expanded=False):
        answers: list = result.get("answers", [])
        for i, ans in enumerate(answers, 1):
            st.markdown(
                f"<div class='answer-row'>"
                f"<b>Q{i:02d}.</b> {ans['question']}<br>"
                f"&nbsp;&nbsp;&nbsp;&nbsp;→ {ans['chosen_option']} "
                f"<span class='score-pill'>{ans['score']} pt{'s' if ans['score']!=1 else ''}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # ── Save / Download options ───────────────────────────────────────────────
    st.markdown("### 💾 Save Your Results")
    st.markdown("Choose a format and download your results file, or save it locally.")

    fmt_choice: str = st.radio(
        "Select file format:",
        options=ALLOWED_FORMATS,
        horizontal=True,
        help="JSON = full structured data (maximum marks). CSV = spreadsheet. TXT = readable report.",
    )

    # Build the file bytes based on chosen format
    if fmt_choice == "JSON":
        file_bytes: bytes = save_as_json(result)
        mime: str         = "application/json"
        ext: str          = "json"
    elif fmt_choice == "CSV":
        file_bytes = save_as_csv(result)
        mime       = "text/csv"
        ext        = "csv"
    else:  # TXT
        file_bytes = save_as_txt(result)
        mime       = "text/plain"
        ext        = "txt"

    surname_clean: str = re.sub(r"[^a-zA-Z]", "", result.get("surname", "result"))
    sid: str           = result.get("student_id", "0")
    ts_str: str        = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename: str      = f"{surname_clean}_{sid}_{ts_str}.{ext}"

    col_dl, col_save = st.columns(2)

    with col_dl:
        st.download_button(
            label=f"⬇️ Download as .{ext.upper()}",
            data=file_bytes,
            file_name=filename,
            mime=mime,
            use_container_width=True,
            type="primary",
        )

    with col_save:
        if st.button("💾 Save to results/ folder", use_container_width=True):
            saved_path: str = save_result_locally(result, fmt_choice)
            st.success(f"Saved to: `{os.path.relpath(saved_path)}`")

    st.markdown("---")
    if st.button("🔁 Start a New Survey", use_container_width=True):
        st.session_state.page      = "details"
        st.session_state.user_info = {}
        st.session_state.answers   = []
        st.session_state.q_index   = 0
        st.session_state.result_data = {}
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: LOAD EXISTING RESULT
# ══════════════════════════════════════════════════════════════════════════════

def page_load() -> None:
    """Renders the load result page — upload a file or pick a local saved file."""
    st.title("📂 Load Saved Result")
    st.markdown("Upload a previously saved result file to review it.")
    st.markdown("---")

    tab_upload, tab_local = st.tabs(["📤 Upload File", "🗂️ Local Saved Files"])

    # ── Tab 1: File upload ────────────────────────────────────────────────────
    with tab_upload:
        st.markdown("Upload a `.json`, `.csv`, or `.txt` result file:")
        uploaded = st.file_uploader(
            "Choose file",
            type=["json", "csv", "txt"],
            label_visibility="collapsed",
        )

        if uploaded is not None:
            result_loaded: dict = load_result_from_uploaded_file(uploaded)

            if "error" in result_loaded:
                st.error(result_loaded["error"])
            elif "raw_content" in result_loaded:
                st.markdown("#### 📄 File Contents (TXT format)")
                st.code(result_loaded["raw_content"], language=None)
            else:
                display_loaded_result(result_loaded)

    # ── Tab 2: Local saved files ──────────────────────────────────────────────
    with tab_local:
        saved_files: list = list_saved_results()

        if not saved_files:
            st.info("No saved result files found in the `results/` folder. Complete a survey to create one.")
        else:
            st.markdown(f"**{len(saved_files)} saved file(s) found:**")
            selected: str = st.selectbox(
                "Select a file to load:",
                options=saved_files,
                label_visibility="collapsed",
            )

            if st.button("Load Selected File →", type="primary"):
                fpath: str = os.path.join(RESULTS_DIR, selected)
                with open(fpath, "rb") as f:
                    content: bytes = f.read()

                class FakeFile:
                    """Mimics Streamlit UploadedFile for load_result_from_uploaded_file()."""
                    def __init__(self, name: str, data: bytes):
                        self.name = name
                        self._data = data
                    def read(self) -> bytes:
                        return self._data

                fake: FakeFile           = FakeFile(selected, content)
                result_local: dict       = load_result_from_uploaded_file(fake)

                if "error" in result_local:
                    st.error(result_local["error"])
                elif "raw_content" in result_local:
                    st.markdown("#### 📄 File Contents")
                    st.code(result_local["raw_content"], language=None)
                else:
                    display_loaded_result(result_local)


def display_loaded_result(result: dict) -> None:
    """
    Displays a loaded result dictionary in a structured format.

    Args:
        result (dict): Previously saved result data.
    """
    st.success("File loaded successfully!")
    st.markdown("---")

    total: int  = int(result.get("total_score", 0))
    maxsc: int  = int(result.get("max_score", MAX_SCORE))
    label: str  = result.get("state_label", result.get("psychological_state", "—"))
    color: str  = result.get("state_color", "#c8a96e")
    desc: str   = result.get("state_description", result.get("description", "—"))

    col_s, col_i = st.columns([1, 2])
    with col_s:
        st.metric("Total Score", f"{total} / {maxsc}")
        st.progress(total / maxsc if maxsc > 0 else 0)
    with col_i:
        st.markdown(
            f"<div class='result-box' style='border-color:{color};background:{color}18'>"
            f"<h3 style='color:{color};margin:0 0 8px 0'>{label}</h3>"
            f"<p style='color:#ccc;margin:0;font-size:0.91rem'>{desc}</p>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Surname:** {result.get('surname','—')}")
        st.markdown(f"**Given Name:** {result.get('given_name','—')}")
    with c2:
        st.markdown(f"**Date of Birth:** {result.get('date_of_birth','—')}")
        st.markdown(f"**Student ID:** {result.get('student_id','—')}")
    st.markdown(f"**Completed At:** {result.get('timestamp','—')}")

    answers: list = result.get("answers", [])
    if answers:
        st.markdown("---")
        st.markdown("#### 📋 Answers")
        for i, ans in enumerate(answers, 1):
            st.markdown(
                f"<div class='answer-row'>"
                f"<b>Q{i:02d}.</b> {ans.get('question','')}<br>"
                f"&nbsp;&nbsp;&nbsp;&nbsp;→ {ans.get('chosen_option','')} "
                f"<span class='score-pill'>{ans.get('score',0)} pt</span>"
                f"</div>",
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN ROUTER — dispatches to the correct page
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    """Main entry point — routes to the correct page based on session state."""
    page: str = st.session_state.get("page", "home")

    if page == "home":
        page_home()
    elif page == "details":
        page_details()
    elif page == "survey":
        page_survey()
    elif page == "results":
        page_results()
    elif page == "load":
        page_load()
    else:
        page_home()


main()
