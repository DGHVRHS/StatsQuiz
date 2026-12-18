import streamlit as st
import pandas as pd
import re
import urllib.parse
from datetime import datetime

st.set_page_config(page_title="Stats Quiz: HW #11 & #12 Assessment", page_icon="📊", layout="wide")

# ==============================================================================
# FLEXIBLE ANSWER PARSER (FRACTIONS, DECIMALS, PERCENTAGES)
# ==============================================================================
def extract_numbers(text):
    if not text or not str(text).strip():
        return []
    s = str(text).strip().lower().replace("−", "-")
    values = []

    for num, den in re.findall(r"(-?\d+(?:\.\d+)?)\s*/\s*(-?\d+(?:\.\d+)?)", s):
        d = float(den)
        if d != 0:
            values.append(float(num) / d)

    for pct in re.findall(r"(-?\d+(?:\.\d+)?)\s*%", s):
        values.append(float(pct) / 100.0)

    cleaned = re.sub(r"-?\d+(?:\.\d+)?\s*/\s*-?\d+(?:\.\d+)?", " ", s)
    for num in re.findall(r"-?\d+(?:\.\d+)?", cleaned):
        val = float(num)
        values.append(val)
        if 1.0 < val <= 100.0:
            values.append(val / 100.0)

    return values


def check_numeric(user_text, target, tol=0.006):
    nums = extract_numbers(user_text)
    return any(abs(v - target) <= tol for v in nums)


def check_yes_no(user_text, expected_yes=False):
    if not user_text or not user_text.strip():
        return False
    low = user_text.strip().lower()
    if expected_yes:
        return any(w in low for w in ["yes", "dependent", "mutually exclusive"]) and "not" not in low
    else:
        return any(w in low for w in ["no", "not ", "false", "disjoint"]) or ("not" in low and "independent" in low)


def check_keywords(user_text, keyword_groups):
    if not user_text or not user_text.strip():
        return False
    low = user_text.lower()
    return all(any(k.lower() in low for k in grp) for grp in keyword_groups)


# ==============================================================================
# QUIZ QUESTIONS (ALL FRESH SCENARIOS COVERING HW #11 & HW #12 SKILLS)
# ==============================================================================
QUIZ_QUESTIONS = [
    # --- PART A: PROBABILITY, REPLACEMENT, DICE & SIMULATION (HW #11 SKILLS) ---
    {
        "id": "q1",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q1. Experimental Probability (Card Draw)",
        "prompt": "A student draws **50 cards** with replacement from a standard 52-card deck and records **15 Diamonds**. What is the experimental probability $\\hat{P}(\\text{Diamond})$?",
        "placeholder": "Format: fraction, decimal, or % (e.g., 7/25 or 0.28)",
        "check": lambda t: check_numeric(t, 15 / 50, tol=0.005),
        "answer_display": "15/50 = 0.30 (30%)",
        "explanation": "Divide favorable draws by total draws: 15 / 50 = 0.30 (30%)."
    },
    {
        "id": "q2",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q2. Expected Count (Law of Large Numbers)",
        "prompt": "A class combines their card-drawing experiments into **800 total draws** with replacement from a fair 52-card deck. How many **Clubs** should they expect to observe?",
        "placeholder": "Enter a whole number (e.g., 140)",
        "check": lambda t: check_numeric(t, 200.0, tol=0.5),
        "answer_display": "200 Clubs",
        "explanation": "P(Club) = 13/52 = 0.25, so 800 × 0.25 = 200 expected Clubs."
    },
    {
        "id": "q3",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q3. Mutually Exclusive Addition Rule",
        "prompt": "In a single draw from a fair deck, let $A$ be drawing a **Heart** and $B$ be drawing a **Spade**. If a student's experimental data gives $\\hat{P}(A) = 0.24$ and $\\hat{P}(B) = 0.29$, calculate $\\hat{P}(A \\text{ or } B)$.",
        "placeholder": "Format: decimal or % (e.g., 0.42 or 42%)",
        "check": lambda t: check_numeric(t, 0.53, tol=0.005),
        "answer_display": "0.53 (53%)",
        "explanation": "Hearts and Spades are mutually exclusive (disjoint), so add: 0.24 + 0.29 = 0.53."
    },
    {
        "id": "q4",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q4. Complement Rule",
        "prompt": "Using a standard 52-card deck, let $F$ be drawing a **Face Card (J, Q, K)** ($P(F) = 12/52$). Find the theoretical probability of its complement, $P(F^C)$.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 17/52 or 0.327)",
        "check": lambda t: check_numeric(t, 40 / 52, tol=0.005),
        "answer_display": "40/52 = 10/13 ≈ 0.769 (76.9%)",
        "explanation": "P(Fᶜ) = 1 - 12/52 = 40/52 ≈ 0.769 (76.9%), the probability of drawing an Ace or number card (2–10)."
    },
    {
        "id": "q5",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q5. Two Draws WITH Replacement (Independent)",
        "prompt": "Two cards are drawn **WITH replacement** from a standard 52-card deck. Find the theoretical probability that the **first card is a Spade** AND the **second card is a Face Card (J, Q, K)**.",
        "placeholder": "Format: fraction or decimal (e.g., 5/52 or 0.096)",
        "check": lambda t: check_numeric(t, (13 / 52) * (12 / 52), tol=0.003),
        "answer_display": "3/52 ≈ 0.0577 (5.77%)",
        "explanation": "With replacement: (13/52) × (12/52) = (1/4) × (3/13) = 3/52 ≈ 0.0577."
    },
    {
        "id": "q6",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q6. Two-Dice Sample Space (36 Outcomes)",
        "prompt": "Two fair 6-sided dice are rolled. Player X wins if the sum is **5 or 6**. What is the theoretical probability $P(\\text{Player X wins})$?",
        "placeholder": "Format: fraction, decimal, or % (e.g., 7/36 or 0.194)",
        "check": lambda t: check_numeric(t, 9 / 36, tol=0.005),
        "answer_display": "9/36 = 1/4 = 0.25 (25%)",
        "explanation": "Sum of 5 occurs in 4 ways; sum of 6 occurs in 5 ways. Total = (4 + 5)/36 = 9/36 = 0.25."
    },
    {
        "id": "q7",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q7. Expected Value in Quality Control",
        "prompt": "A factory produces LED bulbs with a true defect rate of **$0.08$**. If a technician inspects a random batch of **50 bulbs**, how many defective bulbs should they expect to find?",
        "placeholder": "Enter a number (e.g., 9)",
        "check": lambda t: check_numeric(t, 4.0, tol=0.05),
        "answer_display": "4 defective bulbs",
        "explanation": "E(X) = n × p = 50 × 0.08 = 4 defective bulbs."
    },
    {
        "id": "q8",
        "section": "Part A: Probability & Simulations (HW #11 Skills)",
        "title": "Q8. Reading a Simulation Dotplot",
        "prompt": "In a **40-trial simulation** of shooting 10 free throws, the dotplot below displays the number of shots made per trial. Estimate the probability of making **8 or more shots** out of 10.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 5/40 or 0.125)",
        "check": lambda t: check_numeric(t, 9 / 40, tol=0.005),
        "answer_display": "9/40 = 0.225 (22.5%)",
        "explanation": "In the dotplot, there are 6 dots at 8, 2 dots at 9, and 1 dot at 10. Total = (6 + 2 + 1)/40 = 9/40 = 0.225."
    },

    # --- PART B: TWO-WAY TABLES, GENERAL ADDITION RULE & CONDITIONAL PROBABILITY (HW #12 SKILLS) ---
    {
        "id": "q9",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q9. Joint Probability from Two-Way Table",
        "prompt": "Using the **200-student survey table** below (Headphones $H$ vs. Bus $B$), find $P(H \\text{ and } B)$.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 45/200 or 0.225)",
        "check": lambda t: check_numeric(t, 60 / 200, tol=0.005),
        "answer_display": "60/200 = 0.30 (30%)",
        "explanation": "60 students both wear headphones and ride the bus out of 200 total: 60/200 = 0.30."
    },
    {
        "id": "q10",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q10. General Addition Rule P(H or B)",
        "prompt": "Using the **200-student survey table**, calculate $P(H \\text{ or } B)$ using $P(H) + P(B) - P(H \\text{ and } B)$.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 140/200 or 0.70)",
        "check": lambda t: check_numeric(t, 160 / 200, tol=0.005),
        "answer_display": "160/200 = 0.80 (80%)",
        "explanation": "P(H) + P(B) - P(H and B) = 120/200 + 100/200 - 60/200 = 160/200 = 0.80."
    },
    {
        "id": "q11",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q11. Complement Intersection P(Hᶜ and Bᶜ)",
        "prompt": "Using the **200-student survey table**, find $P(H^C \\text{ and } B^C)$ (neither wears headphones nor rides the bus).",
        "placeholder": "Format: fraction, decimal, or % (e.g., 25/200 or 0.125)",
        "check": lambda t: check_numeric(t, 40 / 200, tol=0.005),
        "answer_display": "40/200 = 0.20 (20%)",
        "explanation": "From the interior cell (No Headphones, No Bus), 40 / 200 = 0.20."
    },
    {
        "id": "q12",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q12. Conditional Probability P(B | H)",
        "prompt": "Using the **200-student survey table**, calculate $P(B \\mid H)$ — the probability a student rides the bus **given** that they wear headphones.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 35/120 or 0.292)",
        "check": lambda t: check_numeric(t, 60 / 120, tol=0.005),
        "answer_display": "60/120 = 0.50 (50%)",
        "explanation": "Restrict to the Headphones: Yes row (120 students). Of those, 60 ride the bus: 60/120 = 0.50."
    },
    {
        "id": "q13",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q13. Reverse Conditional Probability P(H | B)",
        "prompt": "Using the **200-student survey table**, calculate $P(H \\mid B)$ — the probability a student wears headphones **given** that they ride the bus.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 35/100 or 0.35)",
        "check": lambda t: check_numeric(t, 60 / 100, tol=0.005),
        "answer_display": "60/100 = 0.60 (60%)",
        "explanation": "Restrict to the Bus: Yes column (100 students). Of those, 60 wear headphones: 60/100 = 0.60."
    },
    {
        "id": "q14",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q14. Testing Independence",
        "prompt": "Based on the **200-student survey table**, are the events **$H$ (wears headphones)** and **$B$ (rides the bus)** independent? (Type **Yes** or **No**, and compare $P(B \\mid H)$ with $P(B)$.)",
        "placeholder": "Type Yes or No with brief reason",
        "check": lambda t: check_keywords(t, [["yes", "independent"]]) and "not independent" not in t.lower() and "no," not in t.lower(),
        "answer_display": "Yes — P(B | H) = 0.50 equals P(B) = 100/200 = 0.50",
        "explanation": "Since P(B | H) = 60/120 = 0.50 and P(B) = 100/200 = 0.50, knowing H does not change the probability of B, so they are independent."
    },
    {
        "id": "q15",
        "section": "Part B: Two-Way Tables & Conditional Probability (HW #12 Skills)",
        "title": "Q15. Evaluating a Claim (Energy Drink & Fatigue Survey)",
        "prompt": "A coach surveys **200 athletes** about energy drinks ($E$) and practice fatigue ($F$): **80** drink energy drinks, **60** report fatigue, and **32** both drink energy drinks and report fatigue. Calculate the conditional probability **$P(F \\mid E)$**.",
        "placeholder": "Format: fraction, decimal, or % (e.g., 18/80 or 0.225)",
        "check": lambda t: check_numeric(t, 32 / 80, tol=0.005),
        "answer_display": "32/80 = 0.40 (40%)",
        "explanation": "Restrict to the 80 athletes who drink energy drinks: 32/80 = 0.40 (40%), which is higher than the overall fatigue rate P(F) = 60/200 = 0.30."
    }
]


# ==============================================================================
# SESSION STATE
# ==============================================================================
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False
if "quiz_results" not in st.session_state:
    st.session_state.quiz_results = None
if "submit_time" not in st.session_state:
    st.session_state.submit_time = ""


# ==============================================================================
# HEADER & STUDENT INFO
# ==============================================================================
st.title("📝 Statistics Interactive Quiz (HW #11 & #12 Skills)")
st.caption("Complete all 15 questions below. **No right/wrong feedback is shown until you submit the entire quiz.**")

info_c1, info_c2 = st.columns(2)
with info_c1:
    student_name = st.text_input("Student Full Name (required):", placeholder="First and Last Name", disabled=st.session_state.quiz_submitted)
with info_c2:
    class_period = st.selectbox("Class Period / Block:", ["Period 1", "Period 2", "Period 3", "Period 4", "Period 5", "Period 6", "Period 7"], disabled=st.session_state.quiz_submitted)

st.divider()

# ==============================================================================
# VISUAL REFERENCE 1: DOTPLOT FOR QUESTION 8
# ==============================================================================
with st.expander("📊 Reference Chart for Question 8: Free-Throw Simulation Dotplot (40 Trials)", expanded=True):
    st.caption("**Simulation of 40 Trials (10 Free Throws per Trial)**")
    dot_counts = {4: 2, 5: 6, 6: 12, 7: 11, 8: 6, 9: 2, 10: 1}
    dot_records = []
    for makes, freq in dot_counts.items():
        for stack in range(1, freq + 1):
            dot_records.append({"Shots Made (out of 10)": makes, "Trial Stack": stack, "Dots": freq})

    dot_spec = {
        "height": 220,
        "padding": {"top": 15, "left": 10, "right": 10, "bottom": 10},
        "data": {"values": dot_records},
        "mark": {"type": "circle", "size": 105, "color": "#0d9488"},
        "encoding": {
            "x": {"field": "Shots Made (out of 10)", "type": "quantitative", "scale": {"domain": [3.4, 10.6]}, "axis": {"tickMinStep": 1, "values": [4, 5, 6, 7, 8, 9, 10]}},
            "y": {"field": "Trial Stack", "type": "quantitative", "title": "Number of Trials", "scale": {"domain": [0, 14]}, "axis": {"tickMinStep": 2, "values": [0, 2, 4, 6, 8, 10, 12, 14]}},
            "tooltip": [{"field": "Shots Made (out of 10)", "type": "quantitative"}, {"field": "Dots", "type": "quantitative", "title": "Count at value"}]
        }
    }
    st.vega_lite_chart(dot_spec, use_container_width=True)

# ==============================================================================
# VISUAL REFERENCE 2: TWO-WAY TABLE FOR QUESTIONS 9–14
# ==============================================================================
with st.expander("📋 Reference Table for Questions 9–14: Digital & Commute Survey (Total = 200 Students)", expanded=True):
    survey_df = pd.DataFrame([
        {"": "Headphones: Yes (H)", "Bus: Yes (B)": 60, "Bus: No (Bᶜ)": 60, "Row Total": 120},
        {"": "Headphones: No (Hᶜ)", "Bus: Yes (B)": 40, "Bus: No (Bᶜ)": 40, "Row Total": 80},
        {"": "Column Total", "Bus: Yes (B)": 100, "Bus: No (Bᶜ)": 100, "Row Total": 200},
    ])
    st.dataframe(survey_df, hide_index=True, use_container_width=True)

st.divider()

# ==============================================================================
# QUIZ FORM (NO FEEDBACK SHOWN UNTIL SUBMITTED)
# ==============================================================================
if not st.session_state.quiz_submitted:
    with st.form("stats_quiz_form"):
        current_sec = None
        responses = {}

        for q in QUIZ_QUESTIONS:
            if q["section"] != current_sec:
                current_sec = q["section"]
                st.subheader(current_sec)

            with st.container(border=True):
                st.markdown(f"**{q['title']}**  \n{q['prompt']}")
                responses[q["id"]] = st.text_input(
                    f"Answer for {q['id']}:",
                    placeholder=q["placeholder"],
                    key=f"input_{q['id']}",
                    label_visibility="collapsed"
                )

        submitted = st.form_submit_button("✅ Submit Quiz & Reveal Score", type="primary", use_container_width=True)

        if submitted:
            if not student_name.strip():
                st.warning("⚠️ Please enter your **Student Full Name** at the top before submitting the quiz.")
            else:
                graded = []
                correct_count = 0
                for q in QUIZ_QUESTIONS:
                    raw_ans = responses.get(q["id"], "").strip()
                    is_ok = q["check"](raw_ans)
                    if is_ok:
                        correct_count += 1
                    graded.append({
                        "Question": q["title"],
                        "Your Answer": raw_ans if raw_ans else "(blank)",
                        "Result": "Correct" if is_ok else "Incorrect",
                        "Correct Answer": q["answer_display"],
                        "Explanation": q["explanation"]
                    })

                st.session_state.quiz_results = {
                    "student_name": student_name.strip(),
                    "class_period": class_period,
                    "score": correct_count,
                    "total": len(QUIZ_QUESTIONS),
                    "percent": round((correct_count / len(QUIZ_QUESTIONS)) * 100, 1),
                    "details": graded
                }
                st.session_state.submit_time = datetime.now().strftime("%Y-%m-%d %H:%M")
                st.session_state.quiz_submitted = True
                st.rerun()

# ==============================================================================
# POST-SUBMISSION SCORE REPORT & DIRECT EMAIL BUTTON
# ==============================================================================
else:
    res = st.session_state.quiz_results
    st.success(f"🎉 Quiz Submitted for **{res['student_name']} ({res['class_period']})** on **{st.session_state.submit_time}**!")

    m1, m2, m3 = st.columns(3)
    m1.metric("Final Score", f"{res['score']} / {res['total']}")
    m2.metric("Percentage", f"{res['percent']}%")
    m3.metric("Submitted At", st.session_state.submit_time)

    # Build formatted email body
    email_lines = [
        f"Statistics Quiz Results (HW #11 & #12)",
        f"Student: {res['student_name']}",
        f"Class: {res['class_period']}",
        f"Submitted: {st.session_state.submit_time}",
        f"Score: {res['score']} / {res['total']} ({res['percent']}%)",
        "",
        "Question-by-Question Summary:",
        "-" * 40
    ]
    for row in res["details"]:
        email_lines.append(f"{row['Question']}: {row['Result']} | Student Answer: {row['Your Answer']} | Key: {row['Correct Answer']}")
    email_body = "\n".join(email_lines)

    subject = urllib.parse.quote(f"Stats Quiz Results - {res['student_name']} ({res['class_period']}) - {res['score']}/{res['total']}")
    body_encoded = urllib.parse.quote(email_body)
    mailto_url = f"mailto:dgreene@region1schools.org?subject={subject}&body={body_encoded}"

    st.divider()
    st.subheader("📧 Send Your Results to Your Teacher")
    st.link_button(
        "📧 Email My Results to dgreene@region1schools.org",
        url=mailto_url,
        type="primary",
        use_container_width=True
    )
    st.caption("If your browser does not open a mail app automatically, copy the summary below and email it to **dgreene@region1schools.org**:")
    st.text_area("Copyable Results Summary:", value=email_body, height=180)

    st.divider()
    st.subheader("📋 Question-by-Question Review")
    for row in res["details"]:
        if row["Result"] == "Correct":
            st.success(f"**{row['Question']}** — ✅ Correct | Your Answer: `{row['Your Answer']}`  \n*{row['Explanation']}*")
        else:
            st.error(f"**{row['Question']}** — ❌ Incorrect | Your Answer: `{row['Your Answer']}` | Correct Answer: **`{row['Correct Answer']}`**  \n*{row['Explanation']}*")

    st.divider()
    if st.button("🔄 Retake Quiz (Reset All Answers)", use_container_width=True):
        st.session_state.quiz_submitted = False
        st.session_state.quiz_results = None
        st.rerun()
