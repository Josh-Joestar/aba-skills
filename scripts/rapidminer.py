#!/usr/bin/env python3
"""
rapidminer.py — RapidMiner (Altair AI Studio) processes: write in code, lint, run headless, hand to the GUI

Usage:
    python3 rapidminer.py check                                  # locate the app, run a smoke test
    python3 rapidminer.py lint <process.rmp> ...                 # check XML and wiring, no run
    python3 rapidminer.py run  <process.rmp> [--work DIR] [--timeout 900] [--expect OUTPUT_FILE ...]
    python3 rapidminer.py gui  <process.rmp> <task> [--force]    # copy into Local Repository/<task>/
    python3 rapidminer.py explain <process.rmp> [--out walkthrough.md]   # walkthrough skeleton: order, parameters, wiring tree, outputs

From Python:
    import sys; sys.path.insert(0, "<project root>/.claude/scripts")
    import rapidminer as rm
    ops  = rm.read_csv("Read CSV", raw_csv, 45, 85)
    ops += rm.op("normalize", "Normalize", '<parameter key="method" value="Z-transformation"/>', 179, 85)
    ops += rm.write_csv("Write CSV", out_csv, 313, 85)
    w    = rm.wire("Read CSV", "output", "Normalize", "example set input")
    w   += rm.wire("Normalize", "example set output", "Write CSV", "input")
    rm.run(rm.wrap(ops, w), "tw8_test", work=scratchpad, expect=[out_csv])

Why this exists:
    1. The batch script builds its command with eval, so a process path with spaces gets split. Project paths
       often have spaces, so the process is copied to a space-free work folder first. CSV paths inside the
       process may have spaces.
    2. The app registers no .rmp document type, so `open` cannot open a process; hand-off goes through the
       Local Repository, where the user double-clicks it in the Repository panel.
    3. A wrong operator class, parameter key or port name fails only when the run reaches it (a wrong class
       becomes a dummy operator). lint checks the wiring locally and flags operator classes never seen in a
       process that ran.
    4. Pass/fail uses three signals: exit code (0 / 1), the "Process finished successfully" line in the log,
       and the expected outputs written this run.

Copy operator classes, parameter keys and port names from processes that ran, not from memory.
VERIFIED_CLASSES below lists every class used in the processes these skills were built with
(TW7 clustering, HA2 response models, TW9 text analytics, the instructor's TW7 demo), all run on 2026.0.5;
processes in your own 02_Work/ are added automatically.

Requires:
    Altair AI Studio (/Applications/AI Studio *.app, macOS); pandas (for column types in read_csv)
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import quoteattr

REPO = Path.home() / "Documents/AltairRapidMiner/AI Studio/Local Repository"
COMPAT = "12.0.005"                    # compatibility version used by the TW7 processes, runs on 2026.0.5
SEP = "␞"                              # separator for multi-column subsets in blending operators
ROOT = Path(__file__).resolve().parents[2]          # project root
OK_MARK = "Process finished successfully"           # last log line on success
# Startup always logs a few SEVERE lines (license fallback, certificates) unrelated to the process,
# so SEVERE alone is not used to judge failure

# Operator classes from processes that ran on 2026.0.5 (see the docstring). lint treats these as known.
VERIFIED_CLASSES = frozenset({
    "aggregate", "append", "apply_model", "apply_threshold", "blending:generate_columns", "blending:pivot",
    "blending:rename", "blending:select_attributes", "blending:set_role", "blending:sort", "blending:split_data",
    "cluster_distance_performance", "concurrency:join", "concurrency:k_means", "concurrency:optimize_parameters_grid",
    "concurrency:parallel_decision_tree", "correlation_matrix", "create_threshold", "filter_examples",
    "generate_attributes", "generate_id", "h2o:logistic_regression", "model_simulator:cluster_model_visualizer",
    "model_simulator:one_hot_encoding", "multiply", "nominal_to_text", "normalize", "operator_toolbox:extract_sentiment",
    "performance_binominal_classification", "performance_classification", "performance_to_data", "read_csv",
    "replace", "retrieve", "select_attributes", "set_role", "sort", "subprocess", "text:filter_by_length",
    "text:filter_stopwords_dictionary", "text:filter_stopwords_english", "text:generate_n_grams_terms",
    "text:process_document_from_data", "text:stem_porter", "text:tokenize", "text:transform_cases",
    "text:wordlist_to_data", "transpose", "web:read_rss", "write_csv",
})


# ---------- locate the app ----------
def find_app():
    """Return (app path, batch script path); when several versions are installed, the newest wins"""
    apps = glob.glob("/Applications/AI Studio *.app")
    if not apps:
        raise SystemExit("AI Studio not found in /Applications")
    ver = lambda p: [int(n) for n in re.findall(r"\d+", Path(p).name)]
    app = Path(max(apps, key=ver))
    batch = app / "Contents/Resources/RapidMiner-Studio/scripts/ai-studio-batch-osx.sh"
    if not batch.exists():
        raise SystemExit(f"batch script missing: {batch}")
    return app, batch


# ---------- write processes ----------
def op(cls, name, body="", x=0, y=0):
    """One operator"""
    return (f'<operator activated="true" class="{cls}" compatibility="{COMPAT}" expanded="true" name={quoteattr(name)} '
            f'x="{x}" y="{y}" width="90" height="82">{body}</operator>\n')


def wire(a, ap, b, bp):
    """Connect operator a's output port to operator b's input port"""
    return f'<connect from_op={quoteattr(a)} from_port="{ap}" to_op={quoteattr(b)} to_port="{bp}"/>\n'


def to_result(a, ap, n=1):
    """Operator output → the process's result port n (shown under Results in the GUI)"""
    return f'<connect from_op={quoteattr(a)} from_port="{ap}" to_port="result {n}"/>\n'


def subset(cols):
    """Multi-column value for Select Attributes and similar operators"""
    return SEP.join(cols)


def read_csv(name, path, x=45, y=85, sep=","):
    """Read CSV with column types declared, so design-time checks see every column
    and the GUI shows no yellow warnings"""
    import pandas as pd
    raw = pd.read_csv(path, sep=sep)
    kind = lambda s: "polynominal" if s.dtype == object else ("integer" if s.dtype.kind == "i" else "real")
    meta = "".join(f'<parameter key="{i}" value={quoteattr(f"{c}.true.{kind(raw[c])}.attribute")}/>' for i, c in enumerate(raw.columns))
    body = (f'<parameter key="csv_file" value={quoteattr(str(path))}/><parameter key="column_separators" value={quoteattr(sep)}/>'
            '<parameter key="first_row_as_names" value="true"/><parameter key="encoding" value="UTF-8"/>'
            f'<list key="data_set_meta_data_information">{meta}</list>')
    return op("read_csv", name, body, x, y)


def write_csv(name, path, x=0, y=0):
    """Write CSV, comma separated"""
    return op("write_csv", name, f'<parameter key="csv_file" value={quoteattr(str(path))}/><parameter key="column_separator" value=","/>', x, y)


def wrap(ops, wires, seed=2001, results=1):
    """Wrap into a full process; seed is the process-level random seed (TW7 used 2001)"""
    sinks = "".join(f'<portSpacing port="sink_result {i}" spacing="0"/>' for i in range(1, results + 1))
    return (f'<?xml version="1.0" encoding="UTF-8"?><process version="{COMPAT}"><context><input/><output/><macros/></context>\n'
            f'<operator activated="true" class="process" compatibility="{COMPAT}" expanded="true" name="Process">'
            f'<parameter key="random_seed" value="{seed}"/><process expanded="true">\n' + ops + wires +
            '<portSpacing port="source_input 1" spacing="0"/>' + sinks + '</process></operator></process>')


# ---------- lint ----------
def lint(xml_text):
    """No run, only checks: the XML parses, no duplicate operator names, every connection names an existing
    operator, files read exist, folders written to exist. Returns a list of problems (empty = clean)."""
    try:
        root = ET.fromstring(xml_text.encode("utf-8") if isinstance(xml_text, str) else xml_text)
    except ET.ParseError as e:
        return [f"XML does not parse: {e}"]
    problems, names = [], [o.get("name") for o in root.iter("operator")]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        problems.append(f"duplicate operator names: {dup}")
    for proc in root.iter("process"):                     # each level wires only its own operators
        local = {o.get("name") for o in proc.findall("operator")}
        for c in proc.findall("connect"):
            for key in ("from_op", "to_op"):
                if c.get(key) and c.get(key) not in local:
                    problems.append(f"connection to an operator not in this level: {key}={c.get(key)!r}")
    for o in root.iter("operator"):
        for p in o.findall("parameter"):
            if p.get("key") == "csv_file":
                f = Path(p.get("value", ""))
                if o.get("class") == "read_csv" and not f.exists():
                    problems.append(f"{o.get('name')}: file to read is missing: {f}")
                if o.get("class") == "write_csv" and not f.parent.exists():
                    problems.append(f"{o.get('name')}: folder to write into is missing: {f.parent}")
    return problems


def known_classes():
    """Operator classes known to work: the built-in verified list plus every class used by the .rmp files
    under this project's 02_Work/ (processes that ran)"""
    seen = set(VERIFIED_CLASSES)
    for f in ROOT.glob("02_Work/**/*.rmp"):
        try:
            seen |= {o.get("class") for o in ET.parse(f).getroot().iter("operator")}
        except ET.ParseError:
            pass
    return seen


def unseen_classes(xml_text):
    """Classes in this process that no known process used: not always wrong, but check the spelling"""
    root = ET.fromstring(xml_text.encode("utf-8"))
    return sorted({o.get("class") for o in root.iter("operator")} - known_classes() - {"process"})


# ---------- run headless ----------
def _text(xml_or_path):
    s = str(xml_or_path)
    return Path(s).read_text(encoding="utf-8") if s.endswith(".rmp") and Path(s).exists() else s


def run(xml_or_path, name, work=None, timeout=900, expect=()):
    """Run one process from a space-free work folder; raise with the log location on a non-zero exit,
    an error in the log, or a missing output. Returns {"log": path, "seconds": float}."""
    text = _text(xml_or_path)
    problems = lint(text)
    if problems:
        raise RuntimeError("lint failed, not run:\n  " + "\n  ".join(problems))
    work = Path(work or os.environ.get("ABA_RM_WORK") or Path(tempfile.gettempdir()) / "aba_rm")
    if " " in str(work):
        raise ValueError(f"work folder must not contain spaces: {work}")
    work.mkdir(parents=True, exist_ok=True)
    rmp, log = work / f"{name}.rmp", work / f"{name}.log"
    rmp.write_text(text, encoding="utf-8")
    _, batch = find_app()
    t0 = time.time()
    with open(log, "w") as fh:
        rc = subprocess.run(["bash", str(batch), "-f", str(rmp)], stdout=fh, stderr=subprocess.STDOUT, timeout=timeout).returncode
    secs = time.time() - t0
    out = log.read_text(errors="replace")
    missing = [str(f) for f in expect if not Path(f).exists() or Path(f).stat().st_mtime < t0]
    if rc != 0 or OK_MARK not in out or missing:
        why = [l.strip()[:220] for l in out.splitlines() if "Process failed:" in l or "UserError" in l]
        msg = [f"run failed: {name}  (exit {rc}, {secs:.0f}s)  log: {log}"]
        msg += [f"  {l}" for l in (why or out.strip().splitlines()[-4:])]
        msg += [f"  not written this run: {f}" for f in missing]
        raise RuntimeError("\n".join(msg))
    return {"log": str(log), "seconds": secs}


# ---------- hand to the GUI ----------
def to_repo(xml_or_path, folder, name=None, force=False):
    """Copy into Local Repository/<folder>/ for the user to open from the Repository panel.
    An existing file with the same name and different content is never overwritten (the user may have
    edited it in the GUI) unless force=True."""
    text = _text(xml_or_path)
    if name is None:
        name = Path(str(xml_or_path)).stem if str(xml_or_path).endswith(".rmp") else "process"
    dest = REPO / folder / f"{name}.rmp"
    if dest.exists() and dest.read_text(encoding="utf-8") != text and not force:
        raise FileExistsError(f"exists with different content, not overwritten: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    return dest


# ---------- explain ----------
# class → (operator name in the GUI, what it does in one line). Unlisted classes are shown as-is and flagged
OP_INFO = {
    "read_csv": ("Read CSV", "reads one CSV file"),
    "retrieve": ("Retrieve", "loads data from the Repository (the path points at one computer's repository)"),
    "write_csv": ("Write CSV", "writes the data to CSV so scripts can read and check it"),
    "blending:select_attributes": ("Select Attributes", "keeps only the listed columns"),
    "blending:set_role": ("Set Role", "sets a column's role: label is the target to predict, id is an identifier that stays out of calculations"),
    "blending:rename": ("Rename", "renames columns"),
    "blending:sort": ("Sort", "sorts rows"),
    "blending:pivot": ("Pivot", "turns a long table into a wide one"),
    "blending:generate_columns": ("Generate Columns", "creates new columns from formulas"),
    "blending:split_data": ("Split Data", "splits rows by ratio (e.g. training / validation)"),
    "generate_attributes": ("Generate Attributes", "creates new columns from formulas"),
    "generate_id": ("Generate ID", "adds an ID column"),
    "filter_examples": ("Filter Examples", "keeps rows that meet a condition"),
    "filter_example_range": ("Filter Example Range", "keeps rows in a row-number range"),
    "declare_missing_value": ("Declare Missing Value", "marks a given value as missing"),
    "discretize_by_frequency": ("Discretize by Frequency", "cuts a numeric column into equal-frequency bins"),
    "normalize": ("Normalize", "standardizes (z-scores) so columns in different units are comparable; the preprocessing model it outputs can be applied to new data"),
    "model_simulator:one_hot_encoding": ("One Hot Encoding", "splits a categorical column into 0/1 columns"),
    "multiply": ("Multiply", "copies the same data or model to several downstream operators"),
    "append": ("Append", "stacks two tables on top of each other"),
    "concurrency:join": ("Join", "joins two tables side by side on a key"),
    "aggregate": ("Aggregate", "group-by summary (mean, count, ...)"),
    "concurrency:k_means": ("k-Means", "k-means clustering: splits rows into k groups"),
    "cluster_distance_performance": ("Cluster Distance Performance", "cluster quality metrics (Davies–Bouldin, average within-cluster distance)"),
    "model_simulator:cluster_model_visualizer": ("Cluster Model Visualizer", "draws each cluster's profile in the GUI"),
    "k_nn": ("k-NN", "k nearest neighbors: decides from the k most similar rows"),
    "cross_distances": ("Cross Distances", "computes row-by-row distances between two tables"),
    "concurrency:fp_growth": ("FP-Growth", "finds item combinations that often occur together (frequent itemsets)"),
    "create_association_rules": ("Create Association Rules", "turns frequent itemsets into association rules (support, confidence, lift)"),
    "h2o:logistic_regression": ("Logistic Regression (H2O)", "logistic regression: predicts the probability of a 0/1 outcome"),
    "concurrency:parallel_decision_tree": ("Decision Tree", "decision tree: splits into groups rule by rule; each leaf gives a probability"),
    "apply_model": ("Apply Model", "applies a trained model to another table, producing scores or segments"),
    "create_threshold": ("Create Threshold", "sets a cutoff: probabilities above it count as the positive class"),
    "apply_threshold": ("Apply Threshold", "labels each row's prediction by the cutoff"),
    "performance_binominal_classification": ("Performance (Binominal Classification)", "binary classification metrics: confusion matrix, accuracy, AUC, ..."),
    "performance_classification": ("Performance (Classification)", "classification metrics"),
    "performance_to_data": ("Performance to Data", "turns the metrics into a table so they can be written to CSV"),
    "split_validation": ("Split Validation", "splits training / test internally and evaluates"),
    "concurrency:optimize_parameters_grid": ("Optimize Parameters (Grid)", "grid search: runs every combination of parameter values"),
    "concurrency:correlation_matrix": ("Correlation Matrix", "pairwise correlation matrix"),
    "subprocess": ("Subprocess", "packs a group of operators into one box"),
    # text analytics (added for TW9)
    "nominal_to_text": ("Nominal to Text", "turns a text column from nominal into text type, which the text operators require"),
    "replace": ("Replace", "regex replacement inside a text column (e.g. unify Wi-Fi as wifi)"),
    "text:process_document_from_data": ("Process Documents from Data", "splits each text into words, cleans them, and builds the word list and each text's word vector (TF-IDF etc.)"),
    "text:tokenize": ("Tokenize", "splits text into words"),
    "text:transform_cases": ("Transform Cases", "makes letter case uniform"),
    "text:filter_stopwords_english": ("Filter Stopwords (English)", "removes common words such as the, of, not"),
    "text:filter_stopwords_dictionary": ("Filter Stopwords (Dictionary)", "removes words listed in your own dictionary (e.g. place names)"),
    "text:filter_by_length": ("Filter Tokens (by Length)", "removes words that are too short or too long"),
    "text:stem_porter": ("Stem (Porter)", "reduces words to their stem (delays → delai)"),
    "text:generate_n_grams_terms": ("Generate n-Grams (Terms)", "joins neighboring words into phrases (minutes_late)"),
    "text:wordlist_to_data": ("WordList to Data", "turns the word list into a table: how many texts each word appears in, and how often per group"),
    "operator_toolbox:extract_sentiment": ("Extract Sentiment", "scores each text with a sentiment lexicon (VADER / SentiWordNet) and lists the words that scored"),
    "correlation_matrix": ("Correlation Matrix", "pairwise correlation matrix (view it in the GUI)"),
    "transpose": ("Transpose", "swaps rows and columns, wide table to long"),
    "web:read_rss": ("Read RSS Feed", "reads the latest news items from an RSS address"),
}
# parameters that carry no information for the reader are not listed
_SKIP_PARAMS = {"encoding", "first_row_as_names", "column_separators", "column_separator", "data_set_meta_data_information",
                "application_parameters", "include_special_attributes"}
# plain data ports stay unlabelled on the wiring; model, threshold, partition ports and the like are labelled
_PLAIN_PORTS = {"output", "example set output", "example set", "input", "through", "join", "labelled data", "clustered set",
                "unlabelled data", "example set input", "left", "right", "training set", "original", "exa", "merged set"}


# GUI-saved processes write dozens of default parameters into the file.
# For listed operators only these key parameters are shown; the rest are counted
KEY_PARAMS = {
    "read_csv": {"csv_file"}, "write_csv": {"csv_file"}, "retrieve": {"repository_entry"},
    "blending:select_attributes": {"type", "attribute_filter_type", "select_subset", "attribute", "value_type"},
    "normalize": {"method", "attribute_filter_type", "value_type", "attribute"},
    "model_simulator:one_hot_encoding": {"attribute_filter_type", "attribute", "attributes"},
    "concurrency:k_means": {"k", "max_runs", "numerical_measure", "use_local_random_seed", "local_random_seed"},
    "cluster_distance_performance": {"main_criterion", "maximize", "normalize"},
    "blending:split_data": {"sampling_type", "use_local_random_seed", "local_random_seed"},
    "h2o:logistic_regression": {"solver", "use_regularization", "lambda_search", "reproducible"},
    "concurrency:parallel_decision_tree": {"criterion", "maximal_depth", "apply_pruning", "apply_prepruning", "minimal_leaf_size", "minimal_size_for_split", "minimal_gain"},
    "create_threshold": {"threshold", "first_class", "second_class"},
    "performance_binominal_classification": {"manually_set_positive_class", "positive_class", "main_criterion"},
    "performance_classification": {"main_criterion"},
    "concurrency:join": {"join_type", "use_id_attribute_as_key"},
    "aggregate": {"default_aggregation_function", "group_by_attributes", "attribute_filter_type"},
    "filter_examples": {"condition_class", "parameter_string", "invert_filter"},
    "concurrency:fp_growth": {"min_support", "find_min_number_of_itemsets", "min_number_of_itemsets", "positive_value"},
    "create_association_rules": {"criterion", "min_confidence"},
    "k_nn": {"k", "measure_types", "numerical_measure", "weighted_vote"},
    "blending:sort": {"sort_by", "sort_direction"},
    "text:process_document_from_data": {"vector_creation", "prune_method", "prune_below_absolute", "keep_text"},
    "text:filter_by_length": {"min_chars", "max_chars"}, "text:generate_n_grams_terms": {"max_length"},
    "text:tokenize": {"mode"}, "text:transform_cases": {"transform_to"}, "text:filter_stopwords_dictionary": {"file"},
    "operator_toolbox:extract_sentiment": {"model", "text_attribute", "additional_words"},
    "replace": {"attribute", "replace_what", "replace_by"}, "nominal_to_text": {"attribute", "attributes"},
    "web:read_rss": {"url"},
}
# performance operators: list only the criteria switched on (true)
_CRITERIA_OPS = {"performance_binominal_classification", "performance_classification"}


def _params(o):
    """The operator's key parameters as readable lines"""
    cls, out, hidden = o.get("class"), [], 0
    keep = KEY_PARAMS.get(cls)
    for p in o.findall("parameter"):
        k, v = p.get("key"), p.get("value") or ""
        if k in _SKIP_PARAMS:
            continue
        if cls in _CRITERIA_OPS and v == "true" and k not in {"skip_undefined_labels", "use_example_weights"} and (keep is None or k not in keep):
            out.append(f"criterion: {k}"); continue
        if (keep is not None and k not in keep) or v == "":
            hidden += v != ""; continue
        if k == "csv_file":
            v = Path(v).name
        out.append(f"{k} = {v.replace(SEP, ', ')}")
    for lst in o.findall("list"):
        k = lst.get("key")
        if k == "data_set_meta_data_information":
            out.append(f"column types declared for {len(lst.findall('parameter'))} columns")
        elif k not in _SKIP_PARAMS:
            items = [f"{p.get('key')} → {p.get('value')}" for p in lst.findall("parameter")]
            if items:
                out.append(f"{k}: " + "; ".join(items))
    if hidden:
        out.append(f"({hidden} more parameters not listed, mostly defaults written by the GUI)")
    return out


def _order(names, edges):
    """Execution order from the wiring (topological sort); ties keep the order in the process file"""
    pre = {n: {a for a, b in edges if b == n and a in names} for n in names}
    done, order = set(), []
    while len(order) < len(names):
        ready = [n for n in names if n not in done and pre[n] <= done]
        if not ready:                                        # on a cycle, fall back to file order
            ready = [n for n in names if n not in done]
        order.append(ready[0]); done.add(ready[0])
    return order


def explain(xml_text, title="process"):
    """Read a process file and return a Markdown walkthrough skeleton: execution-order table, parameters,
    wiring tree and where results go. The "Why this way" column is left for a person to write, because the
    reason lives in the assignment, not in the file."""
    root = ET.fromstring(xml_text.encode("utf-8") if isinstance(xml_text, str) else xml_text)
    md, step, unknown = [f"# {title}: process walkthrough", ""], {}, set()
    top = root.find("operator")
    seed = next((p.get("value") for p in top.findall("parameter") if p.get("key") == "random_seed"), None) if top is not None else None

    def level(proc, label, depth):
        ops = proc.findall("operator")
        names = [o.get("name") for o in ops]
        by = {o.get("name"): o for o in ops}
        cons = proc.findall("connect")
        edges = [(c.get("from_op"), c.get("to_op")) for c in cons if c.get("from_op") and c.get("to_op")]
        order = _order(names, edges)
        for n in order:
            step[n] = len(step) + 1
        md.extend([f"{'##' if depth == 0 else '###'} {label}", "",
                   "| Step | Operator (the name you gave it) | Operator type | What it does | Key parameters | Why this way |", "|---|---|---|---|---|---|"])
        for n in order:
            o = by[n]; cls = o.get("class")
            gui, what = OP_INFO.get(cls, (cls, "(not listed: check the class name and what it does)"))
            if cls not in OP_INFO:
                unknown.add(cls)
            off = "" if o.get("activated", "true") == "true" else " (disabled)"
            ps = "<br>".join(_params(o)) or "—"
            md.append(f"| {step[n]} | {n}{off} | {gui} | {what} | {ps} | (to fill in) |")
        # wiring tree: start from operators with no input; an operator met a second time is only referenced
        md.extend(["", "Wiring (from the data reads downstream; square brackets mark non-data ports such as model, threshold, partition):", "", "```"])
        out_edges, tags = {}, {}
        plain = lambda x: x in _PLAIN_PORTS or re.fullmatch(r"(output|input) \d+", x or "")
        for c in cons:
            if c.get("from_op") and c.get("to_op"):
                a, b, fp, tp = c.get("from_op"), c.get("to_op"), c.get("from_port"), c.get("to_port")
                if b not in [m for m, _ in out_edges.get(a, [])]:
                    out_edges.setdefault(a, []).append((b, ""))
                if not (plain(fp) and plain(tp)):
                    tags.setdefault((a, b), []).append(f"{fp} → {tp}")
        out_edges = {a: [(b, f"[{'; '.join(tags[(a, b)])}] " if (a, b) in tags else "") for b, _ in v] for a, v in out_edges.items()}
        off = lambda n: " (disabled)" if by[n].get("activated", "true") != "true" else ""
        seen = set()

        def tree(n, pre):
            for i, (m, tag) in enumerate(out_edges.get(n, [])):
                last = i == len(out_edges[n]) - 1
                if m in seen:
                    md.append(f"{pre}{'└' if last else '├'}→ {tag}step {step[m]} {m} (expanded above)")
                else:
                    seen.add(m)
                    md.append(f"{pre}{'└' if last else '├'}→ {tag}{step[m]}. {m}{off(m)}")
                    tree(m, pre + ("   " if last else "│  "))
        for n in order:
            if not any(b == n for _, b in edges) and n not in seen:
                seen.add(n); md.append(f"{step[n]}. {n}{off(n)}"); tree(n, "")
        md.append("```")
        res = [(c.get("from_op"), c.get("from_port"), c.get("to_port")) for c in cons if not c.get("to_op") and c.get("to_port", "").startswith("result")]
        writes = [(n, Path(next((p.get("value") for p in by[n].findall("parameter") if p.get("key") == "csv_file"), "")).name)
                  for n in order if by[n].get("class") == "write_csv"]
        if res or writes:
            md.extend(["", "Where to look after the run:", "", "| Where | From step | Content |", "|---|---|---|"])
            md.extend(f"| GUI Results, tab {r[2].split()[-1]} | step {step[r[0]]} {r[0]} | {r[1]} |" for r in res)
            md.extend(f"| file {f} | step {step[n]} {n} | CSV written |" for n, f in writes)
        md.append("")
        for o in ops:                                         # nested subprocesses
            for k, sub in enumerate(o.findall("process"), 1):
                if sub.findall("operator"):
                    level(sub, f"Inside step {step[o.get('name')]} {o.get('name')} (subprocess {k})", depth + 1)

    for k, proc in enumerate(top.findall("process") if top is not None else [], 1):
        level(proc, "Main process" if k == 1 else f"Main process, part {k}", 0)
    head = [f"{len(step)} operators in total. Process-level random seed {seed}." if seed else f"{len(step)} operators in total.",
            "Generated from the process file by rapidminer.py explain; fill in the \"Why this way\" column for the assignment.", ""]
    if unknown:
        head.insert(1, f"Class names not listed, check them: {sorted(unknown)}")
    return "\n".join(md[:2] + head + md[2:])


# ---------- smoke test ----------
def smoke(work=None):
    """Read a 3-row CSV, write it back, compare row counts"""
    work = Path(work or os.environ.get("ABA_RM_WORK") or Path(tempfile.gettempdir()) / "aba_rm")
    work.mkdir(parents=True, exist_ok=True)
    src, dst = work / "smoke_in.csv", work / "smoke_out.csv"
    src.write_text("id,x\n1,0.5\n2,1.5\n3,2.5\n", encoding="utf-8")
    xml = wrap(read_csv("Read CSV", src) + write_csv("Write CSV", dst, 179, 85), wire("Read CSV", "output", "Write CSV", "input"))
    r = run(xml, "smoke", work=work, timeout=300, expect=[dst])
    rows = len(dst.read_text(encoding="utf-8").strip().splitlines()) - 1
    assert rows == 3, f"wrote {rows} rows, expected 3"
    return r


def main():
    ap = argparse.ArgumentParser(description="RapidMiner process helper")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p = sub.add_parser("lint"); p.add_argument("rmp", nargs="+")
    p = sub.add_parser("run"); p.add_argument("rmp"); p.add_argument("--work"); p.add_argument("--timeout", type=int, default=900)
    p.add_argument("--expect", nargs="*", default=[])
    p = sub.add_parser("gui"); p.add_argument("rmp"); p.add_argument("folder"); p.add_argument("--force", action="store_true")
    p = sub.add_parser("explain"); p.add_argument("rmp"); p.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "check":
        app, batch = find_app()
        print("app:", app); print("batch:", batch); print("repository:", REPO, "(exists)" if REPO.exists() else "(missing)")
        r = smoke(); print(f"PASS smoke test passed in {r['seconds']:.0f}s → {r['log']}")
    elif a.cmd == "lint":
        bad = 0
        for f in a.rmp:
            text = Path(f).read_text(encoding="utf-8"); probs = lint(text)
            print(("PASS" if not probs else "FAIL"), f); [print("   ", x) for x in probs]; bad += bool(probs)
            if not probs and unseen_classes(text):
                print("    note: these classes appear in no known process, check the spelling:", unseen_classes(text))
        sys.exit(1 if bad else 0)
    elif a.cmd == "run":
        r = run(a.rmp, Path(a.rmp).stem, work=a.work, timeout=a.timeout, expect=a.expect)
        print(f"PASS {a.rmp}  {r['seconds']:.0f}s  log: {r['log']}")
    elif a.cmd == "gui":
        print("copied to:", to_repo(a.rmp, a.folder, force=a.force))
    elif a.cmd == "explain":
        md = explain(Path(a.rmp).read_text(encoding="utf-8"), Path(a.rmp).stem)
        if a.out:
            Path(a.out).write_text(md, encoding="utf-8"); print("written:", a.out)
        else:
            print(md)


if __name__ == "__main__":
    main()
