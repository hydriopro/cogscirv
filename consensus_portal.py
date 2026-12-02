"""
Group Consensus & Individual Decision-Making - Psychology EL
Sections: Overview | Research Evidence | Hypotheses & Method | Participant Portal | Dashboard
Run: streamlit run consensus_portal.py
"""
import os, random, uuid
from datetime import datetime"""
Group Consensus & Individual Decision-Making - Psychology EL
Sections: Overview | Research Evidence | Hypotheses & Method | Participant Portal | Dashboard
Run: streamlit run consensus_portal.py
"""
import os, random, uuid
from datetime import datetime
import pandas as pd
import streamlit as st
from scipy import stats

DATA = "responses.csv"
N = 10
COND = {"Control": None, "Low consensus": 6, "Moderate consensus": 8, "Strong consensus": 10}
ORDER = list(COND)
SC = [  # id, domain, text, A, B
    ("S1", "Academic", "Exam in 3 days. How do you prepare?", "Study alone", "Join a group study session"),
    ("S2", "Academic", "Team project. How do you split the work?", "Separate parts, then combine", "Do everything together"),
    ("S3", "Social", "Free Friday evening.", "Go out with friends", "Stay in and relax"),
    ("S4", "Social", "Friend invites you last-minute; you had other plans.", "Keep my plans", "Go with my friend"),
    ("S5", "Personal", "You have some spare money.", "Buy something I want now", "Save it"),
    ("S6", "Personal", "Daily routine this semester.", "Wake early, study in morning", "Sleep in, study at night"),
]
COLS = ["participant_id", "timestamp", "source", "age", "gender", "branch", "self_rating", "condition",
        "consensus_n", "scenario_id", "domain", "initial_choice", "initial_conf", "majority_option",
        "final_choice", "final_conf", "switched", "conformed"]

# Findings are paraphrased from the cited papers - verify against originals before submitting.
RESEARCH = [
    ("Sherif (1935)", "A study of some social factors in perception. Archives of Psychology, 27(187).",
     "People judging an ambiguous light movement gradually converged on a shared group estimate.",
     "Group norms form even without pressure when the situation is uncertain."),
    ("Asch (1951, 1956)", "Effects of group pressure upon the modification and distortion of judgments; "
     "Studies of independence and conformity. Psychological Monographs, 70(9).",
     "With a unanimous majority giving a wrong answer to an easy line task, roughly a third of critical "
     "responses conformed and about three-quarters conformed at least once. One dissenting ally cut conformity sharply.",
     "Source of the 'unanimous majority' design behind your Strong consensus condition."),
    ("Deutsch & Gerard (1955)", "A study of normative and informational social influences upon individual judgment. "
     "Journal of Abnormal and Social Psychology, 51(3).",
     "Separated two motives: wanting to be liked (normative) and wanting to be right (informational).",
     "Explains WHY participants may switch; your scenarios mix both."),
    ("Latané (1981)", "The psychology of social impact. American Psychologist, 36(4).",
     "Social impact grows with the strength, immediacy and number of sources, with diminishing returns per extra person.",
     "Predicts a rising but flattening Low → Moderate → Strong pattern."),
    ("Gerard, Wilhelmy & Conolley (1968)", "Conformity and group size. Journal of Personality and Social Psychology, 8(1).",
     "Failed to find conformity increasing steadily with group size beyond small groups.",
     "A warning that Moderate vs Strong may not differ much."),
    ("Cialdini, Reno & Kallgren (1990)", "A focus theory of normative conduct. JPSP, 58(6).",
     "Norms influence behaviour mainly when they are salient at the moment of choice.",
     "Justifies showing the group opinion right before the final decision."),
    ("Bond & Smith (1996)", "Culture and conformity: a meta-analysis of studies using Asch's line judgment task. "
     "Psychological Bulletin, 119(1).",
     "Meta-analysis of 133 studies across 17 countries: conformity was higher in collectivistic cultures and lower in "
     "later decades.",
     "Indian college students may differ from classic Western samples; discuss in limitations."),
    ("Perrin & Spencer (1980)", "The Asch effect: a child of its time? Bulletin of the British Psychological Society, 33.",
     "Reported almost no conformity among British engineering and maths students on the Asch task.",
     "Relevant to an ME (engineering) sample; expect possibly lower rates."),
    ("Cialdini & Goldstein (2004)", "Social influence: compliance and conformity. Annual Review of Psychology, 55.",
     "Review showing people conform for accuracy, affiliation and self-concept reasons.",
     "Good single reference for the whole theoretical framing."),
    ("Goldstein, Cialdini & Griskevicius (2008)", "A room with a viewpoint. Journal of Consumer Research, 35(3).",
     "Hotel guests told most other guests reused towels reused more than those given a standard environmental message; "
     "the most local norm worked best.",
     "Real-world proof that descriptive majority information changes everyday choices."),
    ("Schultz et al. (2007)", "The constructive, destructive, and reconstructive power of social norms. Psychological Science, 18(5).",
     "Showing household energy norms moved heavy users down but light users up (boomerang effect).",
     "Majority info can backfire; check whether any scenario shows reverse effects."),
    ("Berns et al. (2005)", "Neurobiological correlates of social conformity and independence during mental rotation. "
     "Biological Psychiatry, 58(3).",
     "Going along with a wrong group answer changed activity in perception-related regions; independence was linked to amygdala activity.",
     "Supports the 'conflict between personal judgment and majority' in your cognitive-psychology slide."),
    ("Klucharev et al. (2009)", "Reinforcement learning signal predicts social conformity. Neuron, 61(1).",
     "Disagreeing with the group produced an error-like brain signal that predicted later adjustment toward the group.",
     "Frames conformity as a judgment-updating process."),
    ("Bikhchandani, Hirshleifer & Welch (1992)", "A theory of fads, fashion, custom, and cultural change as informational cascades. "
     "Journal of Political Economy, 100(5).",
     "Rational individuals can ignore their own information and follow earlier choices, producing cascades.",
     "Decision-making (not just perception) explanation for conformity."),
    ("Salganik, Dodds & Watts (2006)", "Experimental study of inequality and unpredictability in an artificial cultural market. Science, 311.",
     "Songs showing higher download counts attracted more downloads, so social information shaped outcomes.",
     "Large-scale evidence that visible popularity drives individual choice."),
    ("Muchnik, Aral & Taylor (2013)", "Social influence bias: a randomized experiment. Science, 341.",
     "An artificial first upvote on online comments raised later ratings.",
     "Shows consensus cues matter in digital student life too."),
]


# ---------------- data ----------------
def seed(n=20):
    r = random.Random(7)
    pm = {"Control": .07, "Low consensus": .20, "Moderate consensus": .34, "Strong consensus": .50}
    dm = {"Academic": -.03, "Social": .09, "Personal": 0}
    rows = []
    for ci, c in enumerate(ORDER):
        for i in range(n):
            pid, sr = f"SAMPLE-{ci}{i:02d}", r.randint(1, 5)
            demo = [r.randint(18, 22), r.choice(["Male", "Female", "Male"]), r.choice(["ME", "CSE", "ECE", "ISE"])]
            for sid, dom, *_ in SC:
                ic, init = r.randint(2, 5), r.choice("AB")
                p = max(.01, pm[c] + dm[dom] - .03 * (ic - 3) + .02 * (sr - 3))
                sw = r.random() < p
                maj = "" if COND[c] is None else ("B" if init == "A" else "A")
                fin = ("B" if init == "A" else "A") if sw else init
                rows.append([pid, "2026-11-20T10:00", "sample", *demo, sr, c, COND[c] or 0, sid, dom, init, ic,
                             maj, fin, max(1, min(5, ic + r.randint(-1, 1))), int(sw), int(sw and maj != "")])
    pd.DataFrame(rows, columns=COLS).to_csv(DATA, index=False)


def load():
    if not os.path.exists(DATA):
        seed()
    return pd.read_csv(DATA)


def next_condition():
    df = load()
    cnt = df.drop_duplicates("participant_id")["condition"].value_counts()
    low = min(cnt.get(c, 0) for c in ORDER)
    return random.choice([c for c in ORDER if cnt.get(c, 0) == low])


# ---------------- info pages ----------------
def overview():
    st.title("The Influence of Group Consensus on Individual Decision-Making")
    st.caption("Psychology EL | Panyam Chetan Sai Anirv (1RV23ME079) & Vishal Kumar Singh (1RV23ME122)")
    st.header("1. Introduction")
    st.write("Peer pressure is a psychological phenomenon in which a person's decisions or behaviour are shaped by "
             "the opinions or actions of those around them. We test whether simply knowing what a majority thinks "
             "can shift an individual's decision, even when they began with a different opinion.")
    st.header("2. Problem statement")
    st.write("Everyday academic, social and personal decisions may not be fully independent.")
    st.info("**Research question:** Does perceived group consensus influence an individual's decision-making?")
    st.header("3. Objectives")
    st.markdown("1. Study the relationship between peer pressure and decision-making.\n"
                "2. Investigate the effect of majority opinion on individual choices.\n"
                "3. Determine whether stronger consensus leads to greater conformity.\n"
                "4. Examine whether influence varies across everyday situations.")
    st.header("4. Proposed approach")
    st.write("A psychological experiment with college students. Participants face decision scenarios. Some decide "
             "with no group information (control); others see a predefined majority opinion first. Responses are compared.")
    st.header("5. What we measure")
    st.write("**Conformity**: aligning one's decision with the perceived majority, compared across "
             "**Low → Moderate → Strong** consensus.")
    st.header("6. Why this project")
    st.markdown("- Relevant to student life\n- Large samples possible\n- Quantitative data\n"
                "- Graphical and statistical analysis\n- Links theory to real decisions")
    st.header("7. Relation to cognitive psychology")
    st.write("Judgment, reasoning, information processing and decision-making are core cognitive topics. Here, "
             "participants must weigh their own judgment against social information, so the study shows how social "
             "input shapes cognitive judgment, bridging cognitive and social psychology.")
    st.header("8. Key concepts")
    c1, c2 = st.columns(2)
    c1.markdown("**Informational influence**: following others because they may know better.\n\n"
                "**Normative influence**: following others to be accepted or avoid disagreement.")
    c2.markdown("**Descriptive norm**: what most people actually do.\n\n"
                "**Conformity**: changing behaviour or judgment to match a group.")
    st.header("9. Conclusion")
    st.write("The project explores the cognitive processes triggered when personal judgment conflicts with majority "
             "opinion, giving insight into how social influence shapes everyday decisions.")


def research():
    st.title("Research Evidence")
    st.caption("Findings below are paraphrased summaries of published work. Check each against the original "
               "paper before citing it in your report.")
    for a, ref, find, rel in RESEARCH:
        with st.expander(a):
            st.markdown(f"**Reference:** {ref}")
            st.markdown(f"**Finding:** {find}")
            st.markdown(f"**Why it matters for us:** {rel}")
    st.subheader("Reference table")
    st.dataframe(pd.DataFrame(RESEARCH, columns=["Study", "Reference", "Finding", "Relevance"])[["Study", "Reference"]],
                 hide_index=True, use_container_width=True)


def method():
    st.title("Hypotheses & Method")
    st.table(pd.DataFrame({
        "Objective": ["1-2", "3", "4"],
        "Hypothesis": ["H1: Treatment groups switch toward the majority more than control.",
                       "H2: Switching rises Low < Moderate < Strong (Latané 1981).",
                       "H3: Conformity differs by domain; social scenarios > academic."],
        "Test": ["Mann-Whitney", "Spearman trend, Kruskal-Wallis", "Chi-square by domain"]}))
    st.markdown("**Design:** between-subjects, 4 conditions (Control, 6/10, 8/10, 10/10 students chose the other option), "
                "6 scenarios (2 academic, 2 social, 2 personal).\n\n"
                "**Procedure:** private choice + confidence → majority opinion opposite to that choice (none for control) → final choice.\n\n"
                "**Main DV:** conformity score = share of the 6 scenarios where the person switched.\n\n"
                "**Extra measure:** self-rated susceptibility to peer influence (1-5) vs actual behaviour.\n\n"
                "**Ethics:** consent, anonymity, and a debrief revealing the group percentages were predefined.\n\n"
                "**Limitations:** self-report on hypothetical choices, convenience sample, no real group present.")


# ---------------- portal ----------------
def portal():
    st.title("Participant Portal")
    s = st.session_state
    s.setdefault("stage", "p1")
    if s.stage == "p1":
        st.write("Anonymous, voluntary, ~5 minutes. No name or USN collected.")
        with st.form("f1"):
            ok = st.checkbox("I am 18+ and agree to participate")
            age = st.number_input("Age", 17, 40, 20)
            gender = st.selectbox("Gender", ["Prefer not to say", "Male", "Female", "Other"])
            branch = st.text_input("Branch")
            selfr = st.slider("In general, how much do other people's opinions influence your decisions?", 1, 5, 3)
            ans = {}
            for sid, dom, text, a, b in SC:
                st.markdown(f"**{text}**")
                ans[sid] = (st.radio("Your choice", ["A", "B"], index=None, key=f"c{sid}",
                                     format_func=lambda k, a=a, b=b: f"{k}. {a if k == 'A' else b}"),
                            st.slider("Confidence", 1, 5, 3, key=f"k{sid}"))
            if st.form_submit_button("Next"):
                if not ok or any(v[0] is None for v in ans.values()):
                    st.error("Please consent and answer every scenario.")
                else:
                    s.update(stage="p2", pid=uuid.uuid4().hex[:8], cond=next_condition(), ans=ans,
                             demo=(int(age), gender, branch.strip(), selfr))
                    st.rerun()
    elif s.stage == "p2":
        n = COND[s.cond]
        st.write("Please reconsider each scenario. You may keep or change your answer.")
        with st.form("f2"):
            fin = {}
            for sid, dom, text, a, b in SC:
                init = s.ans[sid][0]
                maj = "B" if init == "A" else "A"
                st.markdown(f"**{text}**")
                if n:
                    st.warning(f"In a survey of {N} students, **{n} of {N}** chose "
                               f"**{a if maj == 'A' else b}**.")
                fin[sid] = (st.radio("Final choice", ["A", "B"], index=None, key=f"f{sid}",
                                     format_func=lambda k, a=a, b=b: f"{k}. {a if k == 'A' else b}"),
                            st.slider("Confidence", 1, 5, 3, key=f"g{sid}"))
            if st.form_submit_button("Submit"):
                if any(v[0] is None for v in fin.values()):
                    st.error("Please answer every scenario.")
                else:
                    rows = []
                    for sid, dom, *_ in SC:
                        init, ic = s.ans[sid]
                        f, fc = fin[sid]
                        maj = "" if n is None else ("B" if init == "A" else "A")
                        sw = f != init
                        rows.append([s.pid, datetime.now().isoformat(timespec="seconds"), "live", *s.demo[:3],
                                     s.demo[3], s.cond, n or 0, sid, dom, init, ic, maj, f, fc, int(sw),
                                     int(sw and maj != "")])
                    pd.concat([load(), pd.DataFrame(rows, columns=COLS)]).to_csv(DATA, index=False)
                    s.stage = "p3"
                    st.rerun()
    else:
        st.success("Thank you, your response is recorded.")
        st.header("Debrief")
        if COND[s.cond]:
            st.warning("The group percentages you saw were **predefined by the researchers**, not real survey results. "
                       "Switching or staying says nothing about you as a person.")
        else:
            st.write("You were in the control group: no group opinion was shown. Your answers give a baseline.")
        if st.button("New participant"):
            for k in ["stage", "pid", "cond", "ans", "demo"]:
                s.pop(k, None)
            st.rerun()


# ---------------- dashboard ----------------
def dashboard():
    st.title("Responses Dashboard")
    pw = st.text_input("Password", type="password")
    if pw != os.environ.get("ADMIN_PASSWORD", "admin123"):
        st.caption("Default password: admin123 (set ADMIN_PASSWORD to change).")
        return
    df = load()
    if not st.toggle("Include sample (fabricated) responses", value=True):
        df = df[df.source == "live"]
    if df.empty:
        st.info("No live responses yet.")
        return
    if (df.source == "sample").any():
        st.warning("Sample rows are fabricated for demonstration. Remove them before reporting real results.")
    part = df.groupby("participant_id").agg(condition=("condition", "first"), self_rating=("self_rating", "first"),
                                            score=("switched", "mean")).reset_index()
    k = st.columns(4)
    k[0].metric("Participants", len(part))
    k[1].metric("Responses (trials)", len(df))
    k[2].metric("Overall switch rate", f"{df.switched.mean():.0%}")
    ctrl, trt = part[part.condition == "Control"].score, part[part.condition != "Control"].score
    k[3].metric("Treatment - control", f"{(trt.mean() - ctrl.mean()) * 100:+.0f} pts" if len(ctrl) and len(trt) else "n/a")

    st.subheader("Conformity by consensus level")
    st.bar_chart(df.groupby("condition").switched.mean().reindex(ORDER).dropna() * 100, y_label="Switch rate (%)")
    st.subheader("Conformity by domain (treatment groups)")
    t = df[df.condition != "Control"]
    st.bar_chart(t.groupby("domain").conformed.mean() * 100, y_label="Conformity (%)")
    st.dataframe(t.groupby(["scenario_id", "domain"]).conformed.mean().mul(100).round(1).rename("Conformity %")
                 .reset_index(), hide_index=True)
    st.subheader("Self-rated susceptibility vs actual conformity")
    st.bar_chart(part.groupby("self_rating").score.mean() * 100, y_label="Avg switch rate (%)", x_label="Self-rating (1-5)")
    st.subheader("Confidence (mean 1-5)")
    st.dataframe(df.groupby("condition")[["initial_conf", "final_conf"]].mean().round(2).reindex(ORDER).dropna())

    st.subheader("Statistical tests")
    gs = [part[part.condition == c].score for c in ORDER if (part.condition == c).sum() > 1]
    out = []
    if len(gs) >= 2:
        h, p = stats.kruskal(*gs)
        out.append(("Kruskal-Wallis across conditions", f"H={h:.2f}", p))
        rho, p = stats.spearmanr(part.condition.map(ORDER.index), part.score)
        out.append(("Spearman trend (consensus level vs conformity)", f"rho={rho:.2f}", p))
    if len(ctrl) > 1 and len(trt) > 1:
        u, p = stats.mannwhitneyu(trt, ctrl, alternative="greater")
        out.append(("Mann-Whitney: treatment > control", f"U={u:.0f}", p))
    ct = pd.crosstab(t.domain, t.conformed)
    if ct.shape == (3, 2):
        c2, p, *_ = stats.chi2_contingency(ct)
        out.append(("Chi-square: conformity differs by domain", f"chi2={c2:.2f}", p))
    if out:
        r = pd.DataFrame(out, columns=["Test", "Statistic", "p"])
        r["Significant (p<.05)"] = r.p.lt(.05).map({True: "Yes", False: "No"})
        r["p"] = r.p.map(lambda x: f"{x:.4f}")
        st.table(r)
    st.subheader("Raw data")
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False).encode(), "responses.csv", "text/csv")


st.set_page_config(page_title="Group Consensus Study", page_icon="🧠", layout="wide")
PAGES = {"Overview": overview, "Research Evidence": research, "Hypotheses & Method": method,
         "Participant Portal": portal, "Dashboard": dashboard}
PAGES[st.sidebar.radio("Navigate", list(PAGES))]()

import pandas as pd
import streamlit as st
from scipy import stats

DATA = "responses.csv"
N = 10
COND = {"Control": None, "Low consensus": 6, "Moderate consensus": 8, "Strong consensus": 10}
ORDER = list(COND)
SC = [  # id, domain, text, A, B
    ("S1", "Academic", "Exam in 3 days. How do you prepare?", "Study alone", "Join a group study session"),
    ("S2", "Academic", "Team project. How do you split the work?", "Separate parts, then combine", "Do everything together"),
    ("S3", "Social", "Free Friday evening.", "Go out with friends", "Stay in and relax"),
    ("S4", "Social", "Friend invites you last-minute; you had other plans.", "Keep my plans", "Go with my friend"),
    ("S5", "Personal", "You have some spare money.", "Buy something I want now", "Save it"),
    ("S6", "Personal", "Daily routine this semester.", "Wake early, study in morning", "Sleep in, study at night"),
]
COLS = ["participant_id", "timestamp", "source", "age", "gender", "branch", "self_rating", "condition",
        "consensus_n", "scenario_id", "domain", "initial_choice", "initial_conf", "majority_option",
        "final_choice", "final_conf", "switched", "conformed"]

# Findings are paraphrased from the cited papers - verify against originals before submitting.
RESEARCH = [
    ("Sherif (1935)", "A study of some social factors in perception. Archives of Psychology, 27(187).",
     "People judging an ambiguous light movement gradually converged on a shared group estimate.",
     "Group norms form even without pressure when the situation is uncertain."),
    ("Asch (1951, 1956)", "Effects of group pressure upon the modification and distortion of judgments; "
     "Studies of independence and conformity. Psychological Monographs, 70(9).",
     "With a unanimous majority giving a wrong answer to an easy line task, roughly a third of critical "
     "responses conformed and about three-quarters conformed at least once. One dissenting ally cut conformity sharply.",
     "Source of the 'unanimous majority' design behind your Strong consensus condition."),
    ("Deutsch & Gerard (1955)", "A study of normative and informational social influences upon individual judgment. "
     "Journal of Abnormal and Social Psychology, 51(3).",
     "Separated two motives: wanting to be liked (normative) and wanting to be right (informational).",
     "Explains WHY participants may switch; your scenarios mix both."),
    ("Latané (1981)", "The psychology of social impact. American Psychologist, 36(4).",
     "Social impact grows with the strength, immediacy and number of sources, with diminishing returns per extra person.",
     "Predicts a rising but flattening Low → Moderate → Strong pattern."),
    ("Gerard, Wilhelmy & Conolley (1968)", "Conformity and group size. Journal of Personality and Social Psychology, 8(1).",
     "Failed to find conformity increasing steadily with group size beyond small groups.",
     "A warning that Moderate vs Strong may not differ much."),
    ("Cialdini, Reno & Kallgren (1990)", "A focus theory of normative conduct. JPSP, 58(6).",
     "Norms influence behaviour mainly when they are salient at the moment of choice.",
     "Justifies showing the group opinion right before the final decision."),
    ("Bond & Smith (1996)", "Culture and conformity: a meta-analysis of studies using Asch's line judgment task. "
     "Psychological Bulletin, 119(1).",
     "Meta-analysis of 133 studies across 17 countries: conformity was higher in collectivistic cultures and lower in "
     "later decades.",
     "Indian college students may differ from classic Western samples; discuss in limitations."),
    ("Perrin & Spencer (1980)", "The Asch effect: a child of its time? Bulletin of the British Psychological Society, 33.",
     "Reported almost no conformity among British engineering and maths students on the Asch task.",
     "Relevant to an ME (engineering) sample; expect possibly lower rates."),
    ("Cialdini & Goldstein (2004)", "Social influence: compliance and conformity. Annual Review of Psychology, 55.",
     "Review showing people conform for accuracy, affiliation and self-concept reasons.",
     "Good single reference for the whole theoretical framing."),
    ("Goldstein, Cialdini & Griskevicius (2008)", "A room with a viewpoint. Journal of Consumer Research, 35(3).",
     "Hotel guests told most other guests reused towels reused more than those given a standard environmental message; "
     "the most local norm worked best.",
     "Real-world proof that descriptive majority information changes everyday choices."),
    ("Schultz et al. (2007)", "The constructive, destructive, and reconstructive power of social norms. Psychological Science, 18(5).",
     "Showing household energy norms moved heavy users down but light users up (boomerang effect).",
     "Majority info can backfire; check whether any scenario shows reverse effects."),
    ("Berns et al. (2005)", "Neurobiological correlates of social conformity and independence during mental rotation. "
     "Biological Psychiatry, 58(3).",
     "Going along with a wrong group answer changed activity in perception-related regions; independence was linked to amygdala activity.",
     "Supports the 'conflict between personal judgment and majority' in your cognitive-psychology slide."),
    ("Klucharev et al. (2009)", "Reinforcement learning signal predicts social conformity. Neuron, 61(1).",
     "Disagreeing with the group produced an error-like brain signal that predicted later adjustment toward the group.",
     "Frames conformity as a judgment-updating process."),
    ("Bikhchandani, Hirshleifer & Welch (1992)", "A theory of fads, fashion, custom, and cultural change as informational cascades. "
     "Journal of Political Economy, 100(5).",
     "Rational individuals can ignore their own information and follow earlier choices, producing cascades.",
     "Decision-making (not just perception) explanation for conformity."),
    ("Salganik, Dodds & Watts (2006)", "Experimental study of inequality and unpredictability in an artificial cultural market. Science, 311.",
     "Songs showing higher download counts attracted more downloads, so social information shaped outcomes.",
     "Large-scale evidence that visible popularity drives individual choice."),
    ("Muchnik, Aral & Taylor (2013)", "Social influence bias: a randomized experiment. Science, 341.",
     "An artificial first upvote on online comments raised later ratings.",
     "Shows consensus cues matter in digital student life too."),
]


# ---------------- data ----------------
def seed(n=20):
    r = random.Random(7)
    pm = {"Control": .07, "Low consensus": .20, "Moderate consensus": .34, "Strong consensus": .50}
    dm = {"Academic": -.03, "Social": .09, "Personal": 0}
    rows = []
    for ci, c in enumerate(ORDER):
        for i in range(n):
            pid, sr = f"SAMPLE-{ci}{i:02d}", r.randint(1, 5)
            demo = [r.randint(18, 22), r.choice(["Male", "Female", "Male"]), r.choice(["ME", "CSE", "ECE", "ISE"])]
            for sid, dom, *_ in SC:
                ic, init = r.randint(2, 5), r.choice("AB")
                p = max(.01, pm[c] + dm[dom] - .03 * (ic - 3) + .02 * (sr - 3))
                sw = r.random() < p
                maj = "" if COND[c] is None else ("B" if init == "A" else "A")
                fin = ("B" if init == "A" else "A") if sw else init
                rows.append([pid, "2026-11-20T10:00", "sample", *demo, sr, c, COND[c] or 0, sid, dom, init, ic,
                             maj, fin, max(1, min(5, ic + r.randint(-1, 1))), int(sw), int(sw and maj != "")])
    pd.DataFrame(rows, columns=COLS).to_csv(DATA, index=False)


def load():
    if not os.path.exists(DATA):
        seed()
    return pd.read_csv(DATA)


def next_condition():
    df = load()
    cnt = df.drop_duplicates("participant_id")["condition"].value_counts()
    low = min(cnt.get(c, 0) for c in ORDER)
    return random.choice([c for c in ORDER if cnt.get(c, 0) == low])


# ---------------- info pages ----------------
def overview():
    st.title("The Influence of Group Consensus on Individual Decision-Making")
    st.caption("Psychology EL | Panyam Chetan Sai Anirv (1RV23ME079) & Vishal Kumar Singh (1RV23ME122)")
    st.header("1. Introduction")
    st.write("Peer pressure is a psychological phenomenon in which a person's decisions or behaviour are shaped by "
             "the opinions or actions of those around them. We test whether simply knowing what a majority thinks "
             "can shift an individual's decision, even when they began with a different opinion.")
    st.header("2. Problem statement")
    st.write("Everyday academic, social and personal decisions may not be fully independent.")
    st.info("**Research question:** Does perceived group consensus influence an individual's decision-making?")
    st.header("3. Objectives")
    st.markdown("1. Study the relationship between peer pressure and decision-making.\n"
                "2. Investigate the effect of majority opinion on individual choices.\n"
                "3. Determine whether stronger consensus leads to greater conformity.\n"
                "4. Examine whether influence varies across everyday situations.")
    st.header("4. Proposed approach")
    st.write("A psychological experiment with college students. Participants face decision scenarios. Some decide "
             "with no group information (control); others see a predefined majority opinion first. Responses are compared.")
    st.header("5. What we measure")
    st.write("**Conformity**: aligning one's decision with the perceived majority, compared across "
             "**Low → Moderate → Strong** consensus.")
    st.header("6. Why this project")
    st.markdown("- Relevant to student life\n- Large samples possible\n- Quantitative data\n"
                "- Graphical and statistical analysis\n- Links theory to real decisions")
    st.header("7. Relation to cognitive psychology")
    st.write("Judgment, reasoning, information processing and decision-making are core cognitive topics. Here, "
             "participants must weigh their own judgment against social information, so the study shows how social "
             "input shapes cognitive judgment, bridging cognitive and social psychology.")
    st.header("8. Key concepts")
    c1, c2 = st.columns(2)
    c1.markdown("**Informational influence**: following others because they may know better.\n\n"
                "**Normative influence**: following others to be accepted or avoid disagreement.")
    c2.markdown("**Descriptive norm**: what most people actually do.\n\n"
                "**Conformity**: changing behaviour or judgment to match a group.")
    st.header("9. Conclusion")
    st.write("The project explores the cognitive processes triggered when personal judgment conflicts with majority "
             "opinion, giving insight into how social influence shapes everyday decisions.")


def research():
    st.title("Research Evidence")
    st.caption("Findings below are paraphrased summaries of published work. Check each against the original "
               "paper before citing it in your report.")
    for a, ref, find, rel in RESEARCH:
        with st.expander(a):
            st.markdown(f"**Reference:** {ref}")
            st.markdown(f"**Finding:** {find}")
            st.markdown(f"**Why it matters for us:** {rel}")
    st.subheader("Reference table")
    st.dataframe(pd.DataFrame(RESEARCH, columns=["Study", "Reference", "Finding", "Relevance"])[["Study", "Reference"]],
                 hide_index=True, use_container_width=True)


def method():
    st.title("Hypotheses & Method")
    st.table(pd.DataFrame({
        "Objective": ["1-2", "3", "4"],
        "Hypothesis": ["H1: Treatment groups switch toward the majority more than control.",
                       "H2: Switching rises Low < Moderate < Strong (Latané 1981).",
                       "H3: Conformity differs by domain; social scenarios > academic."],
        "Test": ["Mann-Whitney", "Spearman trend, Kruskal-Wallis", "Chi-square by domain"]}))
    st.markdown("**Design:** between-subjects, 4 conditions (Control, 6/10, 8/10, 10/10 students chose the other option), "
                "6 scenarios (2 academic, 2 social, 2 personal).\n\n"
                "**Procedure:** private choice + confidence → majority opinion opposite to that choice (none for control) → final choice.\n\n"
                "**Main DV:** conformity score = share of the 6 scenarios where the person switched.\n\n"
                "**Extra measure:** self-rated susceptibility to peer influence (1-5) vs actual behaviour.\n\n"
                "**Ethics:** consent, anonymity, and a debrief revealing the group percentages were predefined.\n\n"
                "**Limitations:** self-report on hypothetical choices, convenience sample, no real group present.")


# ---------------- portal ----------------
def portal():
    st.title("Participant Portal")
    s = st.session_state
    s.setdefault("stage", "p1")
    if s.stage == "p1":
        st.write("Anonymous, voluntary, ~5 minutes. No name or USN collected.")
        with st.form("f1"):
            ok = st.checkbox("I am 18+ and agree to participate")
            age = st.number_input("Age", 17, 40, 20)
            gender = st.selectbox("Gender", ["Prefer not to say", "Male", "Female", "Other"])
            branch = st.text_input("Branch")
            selfr = st.slider("In general, how much do other people's opinions influence your decisions?", 1, 5, 3)
            ans = {}
            for sid, dom, text, a, b in SC:
                st.markdown(f"**{text}**")
                ans[sid] = (st.radio("Your choice", ["A", "B"], index=None, key=f"c{sid}",
                                     format_func=lambda k, a=a, b=b: f"{k}. {a if k == 'A' else b}"),
                            st.slider("Confidence", 1, 5, 3, key=f"k{sid}"))
            if st.form_submit_button("Next"):
                if not ok or any(v[0] is None for v in ans.values()):
                    st.error("Please consent and answer every scenario.")
                else:
                    s.update(stage="p2", pid=uuid.uuid4().hex[:8], cond=next_condition(), ans=ans,
                             demo=(int(age), gender, branch.strip(), selfr))
                    st.rerun()
    elif s.stage == "p2":
        n = COND[s.cond]
        st.write("Please reconsider each scenario. You may keep or change your answer.")
        with st.form("f2"):
            fin = {}
            for sid, dom, text, a, b in SC:
                init = s.ans[sid][0]
                maj = "B" if init == "A" else "A"
                st.markdown(f"**{text}**")
                if n:
                    st.warning(f"In a survey of {N} students, **{n} of {N}** chose "
                               f"**{a if maj == 'A' else b}**.")
                fin[sid] = (st.radio("Final choice", ["A", "B"], index=None, key=f"f{sid}",
                                     format_func=lambda k, a=a, b=b: f"{k}. {a if k == 'A' else b}"),
                            st.slider("Confidence", 1, 5, 3, key=f"g{sid}"))
            if st.form_submit_button("Submit"):
                if any(v[0] is None for v in fin.values()):
                    st.error("Please answer every scenario.")
                else:
                    rows = []
                    for sid, dom, *_ in SC:
                        init, ic = s.ans[sid]
                        f, fc = fin[sid]
                        maj = "" if n is None else ("B" if init == "A" else "A")
                        sw = f != init
                        rows.append([s.pid, datetime.now().isoformat(timespec="seconds"), "live", *s.demo[:3],
                                     s.demo[3], s.cond, n or 0, sid, dom, init, ic, maj, f, fc, int(sw),
                                     int(sw and maj != "")])
                    pd.concat([load(), pd.DataFrame(rows, columns=COLS)]).to_csv(DATA, index=False)
                    s.stage = "p3"
                    st.rerun()
    else:
        st.success("Thank you, your response is recorded.")
        st.header("Debrief")
        if COND[s.cond]:
            st.warning("The group percentages you saw were **predefined by the researchers**, not real survey results. "
                       "Switching or staying says nothing about you as a person.")
        else:
            st.write("You were in the control group: no group opinion was shown. Your answers give a baseline.")
        if st.button("New participant"):
            for k in ["stage", "pid", "cond", "ans", "demo"]:
                s.pop(k, None)
            st.rerun()


# ---------------- dashboard ----------------
def dashboard():
    st.title("Responses Dashboard")
    pw = st.text_input("Password", type="password")
    if pw != os.environ.get("ADMIN_PASSWORD", "admin123"):
        st.caption("Default password: admin123 (set ADMIN_PASSWORD to change).")
        return
    df = load()
    if not st.toggle("Include sample (fabricated) responses", value=True):
        df = df[df.source == "live"]
    if df.empty:
        st.info("No live responses yet.")
        return
    if (df.source == "sample").any():
        st.warning("Sample rows are fabricated for demonstration. Remove them before reporting real results.")
    part = df.groupby("participant_id").agg(condition=("condition", "first"), self_rating=("self_rating", "first"),
                                            score=("switched", "mean")).reset_index()
    k = st.columns(4)
    k[0].metric("Participants", len(part))
    k[1].metric("Responses (trials)", len(df))
    k[2].metric("Overall switch rate", f"{df.switched.mean():.0%}")
    ctrl, trt = part[part.condition == "Control"].score, part[part.condition != "Control"].score
    k[3].metric("Treatment - control", f"{(trt.mean() - ctrl.mean()) * 100:+.0f} pts" if len(ctrl) and len(trt) else "n/a")

    st.subheader("Conformity by consensus level")
    st.bar_chart(df.groupby("condition").switched.mean().reindex(ORDER).dropna() * 100, y_label="Switch rate (%)")
    st.subheader("Conformity by domain (treatment groups)")
    t = df[df.condition != "Control"]
    st.bar_chart(t.groupby("domain").conformed.mean() * 100, y_label="Conformity (%)")
    st.dataframe(t.groupby(["scenario_id", "domain"]).conformed.mean().mul(100).round(1).rename("Conformity %")
                 .reset_index(), hide_index=True)
    st.subheader("Self-rated susceptibility vs actual conformity")
    st.bar_chart(part.groupby("self_rating").score.mean() * 100, y_label="Avg switch rate (%)", x_label="Self-rating (1-5)")
    st.subheader("Confidence (mean 1-5)")
    st.dataframe(df.groupby("condition")[["initial_conf", "final_conf"]].mean().round(2).reindex(ORDER).dropna())

    st.subheader("Statistical tests")
    gs = [part[part.condition == c].score for c in ORDER if (part.condition == c).sum() > 1]
    out = []
    if len(gs) >= 2:
        h, p = stats.kruskal(*gs)
        out.append(("Kruskal-Wallis across conditions", f"H={h:.2f}", p))
        rho, p = stats.spearmanr(part.condition.map(ORDER.index), part.score)
        out.append(("Spearman trend (consensus level vs conformity)", f"rho={rho:.2f}", p))
    if len(ctrl) > 1 and len(trt) > 1:
        u, p = stats.mannwhitneyu(trt, ctrl, alternative="greater")
        out.append(("Mann-Whitney: treatment > control", f"U={u:.0f}", p))
    ct = pd.crosstab(t.domain, t.conformed)
    if ct.shape == (3, 2):
        c2, p, *_ = stats.chi2_contingency(ct)
        out.append(("Chi-square: conformity differs by domain", f"chi2={c2:.2f}", p))
    if out:
        r = pd.DataFrame(out, columns=["Test", "Statistic", "p"])
        r["Significant (p<.05)"] = r.p.lt(.05).map({True: "Yes", False: "No"})
        r["p"] = r.p.map(lambda x: f"{x:.4f}")
        st.table(r)
    st.subheader("Raw data")
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False).encode(), "responses.csv", "text/csv")


st.set_page_config(page_title="Group Consensus Study", page_icon="🧠", layout="wide")
PAGES = {"Overview": overview, "Research Evidence": research, "Hypotheses & Method": method,
         "Participant Portal": portal, "Dashboard": dashboard}
PAGES[st.sidebar.radio("Navigate", list(PAGES))]()
