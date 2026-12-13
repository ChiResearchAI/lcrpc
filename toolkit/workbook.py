"""Action-plan workbook (Task 5 form): cost, impact and funding fields with live formulas.
Inputs are blank by design: actions, costs and multipliers are filled during the engagement."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from .common import OUT

HEAD = PatternFill("solid", fgColor="DCE9F9"); INPUT = PatternFill("solid", fgColor="FFF7E0")
SUPERSECTORS = ["Natural resources & mining", "Construction", "Manufacturing", "Trade, transportation & utilities",
                "Information", "Financial activities", "Professional & business services",
                "Education & health services", "Leisure & hospitality", "Other services", "Public administration"]


def build():
    wb = Workbook()
    ws = wb.active; ws.title = "How to use"
    notes = [
        "Lincoln County Economic Development Strategy: action-plan workbook",
        "",
        "Actions sheet: one row per action. Yellow cells are inputs; white cells calculate.",
        "Multipliers sheet: enter the BEA RIMS II Type II multipliers for Lincoln County when they arrive (ordered on award).",
        "Total jobs and earnings = direct effect x the multiplier for the action's industry.",
        "Cost per job = total cost over the action period / total jobs supported.",
        "Impact rating (1-5) is the qualitative score agreed with the advisory committee.",
        "Every assumption sits in a visible cell, so LCRPC can change any input and re-run the estimates.",
    ]
    for i, t in enumerate(notes, 1):
        ws.cell(i, 1, t).font = Font(bold=(i == 1), size=13 if i == 1 else 11)
    ws.column_dimensions["A"].width = 110

    m = wb.create_sheet("Multipliers")
    m.append(["Industry (NAICS supersector)", "Employment multiplier (Type II, direct effect)",
              "Earnings multiplier (Type II, direct effect)", "Output multiplier (Type II, final demand)", "Source / date"])
    for c in m[1]:
        c.fill = HEAD; c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True)
    for s in SUPERSECTORS:
        m.append([s, None, None, None, "BEA RIMS II, Lincoln County ME (to be entered)"])
        for col in "BCD":
            m[f"{col}{m.max_row}"].fill = INPUT
    for col, w in zip("ABCDE", (36, 22, 22, 22, 44)):
        m.column_dimensions[col].width = w

    a = wb.create_sheet("Actions", 1)
    cols = ["ID", "Action", "Goal", "Lead organization", "Partners", "Towns", "Industry (for multipliers)",
            "Effort (L/M/H)", "Start year", "End year", "One-time cost ($)", "Annual cost ($)", "Total cost ($)",
            "Direct jobs", "Direct annual earnings ($)", "Total jobs supported", "Total annual earnings ($)",
            "Cost per job ($)", "Impact rating (1-5)", "Key risks", "Candidate funding sources", "Assumptions / notes"]
    a.append(cols)
    for c in a[1]:
        c.fill = HEAD; c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical="top")
    inputs = set("ABCDEFGHIJKLNOSTUV")
    for r in range(2, 42):
        a[f"A{r}"] = f"A{r-1:02d}"
        a[f"M{r}"] = f'=IF(OR(K{r}="",I{r}=""),"",K{r}+L{r}*(J{r}-I{r}+1))'
        a[f"P{r}"] = f'=IFERROR(IF(N{r}="","",N{r}*VLOOKUP(G{r},Multipliers!$A:$B,2,FALSE)),"")'
        a[f"Q{r}"] = f'=IFERROR(IF(O{r}="","",O{r}*VLOOKUP(G{r},Multipliers!$A:$C,3,FALSE)),"")'
        a[f"R{r}"] = f'=IFERROR(IF(OR(M{r}="",P{r}="",P{r}=0),"",M{r}/P{r}),"")'
        for col in inputs:
            a[f"{col}{r}"].fill = INPUT
        for col in "KLMOQR":
            a[f"{col}{r}"].number_format = "#,##0"
    dv_e = DataValidation(type="list", formula1='"L,M,H"', allow_blank=True); a.add_data_validation(dv_e); dv_e.add("H2:H41")
    dv_r = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True); a.add_data_validation(dv_r); dv_r.add("S2:S41")
    dv_i = DataValidation(type="list", formula1=f"=Multipliers!$A$2:$A${len(SUPERSECTORS)+1}", allow_blank=True); a.add_data_validation(dv_i); dv_i.add("G2:G41")
    widths = [6, 34, 18, 20, 20, 16, 26, 8, 8, 8, 13, 13, 13, 9, 14, 11, 14, 12, 9, 26, 26, 30]
    for i, w in enumerate(widths):
        a.column_dimensions[chr(65 + i)].width = w
    a.freeze_panes = "C2"

    f = wb.create_sheet("Funding sources")
    f.append(["Program", "Agency", "Eligible uses", "Match required", "Typical award", "Deadline / cycle", "Actions it could fund (IDs)", "Link"])
    for c in f[1]:
        c.fill = HEAD; c.font = Font(bold=True)
    for col, w in zip("ABCDEFGH", (30, 22, 34, 14, 14, 16, 22, 30)):
        f.column_dimensions[col].width = w

    OUT.mkdir(parents=True, exist_ok=True)
    wb.save(OUT / "action_plan_workbook.xlsx")
    print(f"  workbook -> {OUT / 'action_plan_workbook.xlsx'}")
