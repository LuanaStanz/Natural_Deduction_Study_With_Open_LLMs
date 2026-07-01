# get the problem names from 'pro_solution_164.jsonl' and 'pre_solutions_119.jsonl'
# {"problem": "Prove '|- (A&B)->~(~A|~B)'  GET THE FORMULA FROM HERE

#GET THESE STATS FOR ALL: mean, median, min, max

#premmisses+goal
    #N° negations per problem
    #conditionals per problem
    #disjunctions per problem
    #conjunctions per problem

#premisse 
    #propositional atoms per problem/ predicate symbols
                                    #predicate instances
    #N° operadores logicos 
#goal 
    #propositional atoms per problem/ predicate symbols
                                    #predicate instances
    #N° operadores logicos 


#Proof Length Analysis per model
import json
import re
import statistics
import pandas as pd
from collections import Counter

FILES = [
    ("propositional", "solutions/pro_solution_164.jsonl"),
    ("first_order", "solutions/pre_solutions_119.jsonl")
]

# =========================================================
# REGEX
# =========================================================

PROBLEM_RE = re.compile(r"Prove '(.*?)'")

# atoms/predicate names
SYMBOL_RE = re.compile(r"[A-Z][A-Za-z0-9_]*")

# predicate instances like P(x), Q(a,b)
PRED_INSTANCE_RE = re.compile(
    r"[A-Z][A-Za-z0-9_]*\s*\([^()]*\)"
)

# =========================================================
# HELPERS
# =========================================================

def get_formula(problem_text):

    m = PROBLEM_RE.search(problem_text)

    if not m:
        return None

    return m.group(1)


def split_problem(formula):

    if "|-" not in formula:
        return [], ""

    premises_str, goal = formula.split("|-")

    premises = [
        p.strip()
        for p in premises_str.split(",")
        if p.strip()
    ]

    return premises, goal.strip()


# =========================================================
# COUNTS
# =========================================================

def count_connectives(text):

    return {
        "negations": len(re.findall(r"~", text)),
        "conditionals": len(re.findall(r"->", text)),
        "disjunctions": len(re.findall(r"\|", text)) - text.count("|-"),
        "conjunctions": len(re.findall(r"&", text)),
    }


def count_logical_operators(text):

    return (
        len(re.findall(r"~", text))
        + len(re.findall(r"->", text))
        + len(re.findall(r"\|", text)) - text.count("|-")
        + len(re.findall(r"&", text))
    )


# =========================================================
# PROPOSITIONAL ATOMS / PREDICATES
# =========================================================

def count_symbols(expr):

    return set(SYMBOL_RE.findall(expr))


def count_predicate_instances(expr):
    instances = set(PRED_INSTANCE_RE.findall(expr))

    # propositional formulas may have no ()
    if not instances:
        atoms = set(SYMBOL_RE.findall(expr))
        return atoms

    return instances


# =========================================================
# MAIN
# =========================================================

rows = []
for dataset_name, file_name in FILES:
    with open(file_name, "r", encoding="utf-8") as f:

        for idx, line in enumerate(f):

            line = line.strip()

            if not line:
                continue

            try:
                data = json.loads(line)

            except json.JSONDecodeError:
                print(f"JSON ERROR line {idx+1}")
                continue

            problem_text = data.get("problem", "")

            formula = get_formula(problem_text)

            if formula is None:
                continue

            premises, goal = split_problem(formula)

            premise_text = ",".join(premises)

            # =====================================================
            # CONNECTIVES (WHOLE PROBLEM)
            # =====================================================

            conn = count_connectives(formula)

            # =====================================================
            # PREMISES
            # =====================================================

            premise_symbols = count_symbols(premise_text)

            premise_instances = count_predicate_instances(
                premise_text
            )

            premise_ops = count_logical_operators(
                premise_text
            )

            # =====================================================
            # GOAL
            # =====================================================

            goal_symbols = count_symbols(goal)

            goal_instances = count_predicate_instances(goal)

            goal_ops = count_logical_operators(goal)

            # =====================================================
            # STORE
            # =====================================================

            rows.append({

                "dataset": dataset_name,
                "index": idx,

                # =================================
                # WHOLE PROBLEM
                # =================================

                "negations": conn["negations"],
                "conditionals": conn["conditionals"],
                "disjunctions": conn["disjunctions"],
                "conjunctions": conn["conjunctions"],

                # =================================
                # PREMISES
                # =================================

                "premise_atoms_predicates":
                    len(premise_symbols),

                "premise_predicate_instances":
                    len(premise_instances),

                "premise_logical_operators":
                    premise_ops,

                # =================================
                # GOAL
                # =================================

                "goal_atoms_predicates":
                    len(goal_symbols),

                "goal_predicate_instances":
                    len(goal_instances),

                "goal_logical_operators":
                    goal_ops,
            })

# =========================================================
# DATAFRAME
# =========================================================

df = pd.DataFrame(rows)

print(df.head())

# =========================================================
# SUMMARY STATS
# =========================================================

metrics = [
    "negations",
    "conditionals",
    "disjunctions",
    "conjunctions",

    "premise_atoms_predicates",
    "premise_predicate_instances",
    "premise_logical_operators",

    "goal_atoms_predicates",
    "goal_predicate_instances",
    "goal_logical_operators",
]

summary = (
    df.groupby("dataset")[metrics]
    .agg(["mean", "median", "min", "max"])
)

print("\n==============================")
print(summary)

# =========================================================
# SAVE
# =========================================================

df.to_csv("problem_analysis.csv", index=False)
summary.to_csv("problem_summary.csv")

print("\nSaved:")
print("problem_analysis.csv")
print("problem_summary.csv")
