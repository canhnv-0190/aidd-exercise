"""Python mirror of the workbook formulas: per-role hours, used to size the schedule and cross-check Excel."""
from .input_appendix_design_infra_qa import (APPENDIX_PARAMS, DESIGN_FIXED, INFRA_TASKS, QA_FIXED, RISK_TABLE,
                                             SCREEN_TABLE, SCREENS, TC_TABLE)
from .input_functions import BE_COMMON, FE_COMMON, FUNCTIONS
from .input_one_time_and_options import ONE_TIME

P = {k: v for k, _, v, _, _ in APPENDIX_PARAMS}
RISK = {k: v for k, v, _ in RISK_TABLE}
TCS = {k: v for k, v, _ in TC_TABLE}
SCREEN_H = {k: v for k, v, _ in SCREEN_TABLE}


def dev_row(base, cx, dom, ut_key, fix_key, risk, apply_ut=True):
    impl = base * cx * dom * P["H_PER_MD"]
    ut = impl * P[ut_key] if apply_ut else 0
    fix = impl * P[fix_key] if apply_ut else 0
    buf = (impl + ut + fix) * RISK[risk]
    return {"impl": impl, "ut": ut, "fix": fix, "buf": buf, "total": impl + ut + fix + buf}


def be_rows():
    rows = [(f[0], f[5], dev_row(*f[6], "BE_UT", "BE_FIX", f[9])) for f in FUNCTIONS if f[6]]
    rows += [(c[0], "Chung", dev_row(c[2], c[3], 1.0, "BE_UT", "BE_FIX", c[5], c[4])) for c in BE_COMMON]
    return rows


def fe_rows():
    rows = [(f[0], f[5], dev_row(f[7][0], f[7][1], 1.0, "FE_UT", "FE_FIX", f[9])) for f in FUNCTIONS if f[7]]
    rows += [(c[0], "Chung", dev_row(c[2], c[3], 1.0, "FE_UT", "FE_FIX", c[5], c[4])) for c in FE_COMMON]
    return rows


def qa_rows():
    rows = []
    for f in FUNCTIONS:
        if f[8]:
            tc = TCS[f[8]]
            create, execute = tc / P["QA_CREATE_RATE"], tc / P["QA_EXEC_RATE"] * (1 + P["QA_RETEST"])
            rows.append((f[0], f[5], {"tc": tc, "create": create, "exec": execute, "total": create + execute}))
    return rows


def totals():
    be = sum(r[2]["total"] for r in be_rows())
    fe = sum(r[2]["total"] for r in fe_rows())
    qa_tc = sum(r[2]["total"] for r in qa_rows())
    qa = qa_tc * (1 + P["QA_MGMT"]) + sum(h for _, h in QA_FIXED)
    screens = sum(SCREEN_H[s[3]] for s in SCREENS)
    design = screens * (1 + P["DES_REVISION"]) + sum(h for _, h in DESIGN_FIXED)
    infra = sum(h * (1 + RISK[r]) for _, h, r in INFRA_TASKS)
    sub = be + fe + qa + design + infra
    out = {"BE": be, "FE": fe, "QA": qa, "Design": design, "Infra": infra,
           "PM": sub * P["PM_PCT"], "BrSE": sub * P["BRSE_PCT"]}
    out["TOTAL"] = sum(out.values())
    return out


def one_time_totals():
    """Hours per group of the separately priced one-time items (migration, training, hypercare)."""
    out = {}
    for group, _, _, hours in ONE_TIME:
        out[group] = out.get(group, 0) + sum(hours.values())
    return out


if __name__ == "__main__":
    for k, v in totals().items():
        print(f"{k:7} {v:8.1f} h {v / P['H_PER_MD']:7.1f} MD {v / P['H_PER_MD'] / P['MD_PER_MM']:5.2f} MM")
