from datetime import date, timedelta
import json

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Inclusive Learning Design · Minimum Useful Visibility",
    page_icon="◌",
    layout="wide",
    initial_sidebar_state="collapsed",
)

PURPLE = "#51247A"
st.markdown(
    f"""
    <style>
    .stApp {{ background:#FCFBFD; color:#28232D; }}
    .block-container {{ max-width:1180px; padding-top:2.1rem; padding-bottom:5rem; }}
    h1 {{ color:{PURPLE}; font-size:2.6rem !important; letter-spacing:-.04em; }}
    h2,h3 {{ letter-spacing:-.025em; }}
    [data-testid="stSidebar"] {{ background:#F8F5FA; }}
    div[data-testid="stExpander"], div[data-testid="stVerticalBlockBorderWrapper"] {{
      background:white; border-color:#E7DFEA !important; border-radius:15px;
    }}
    div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input,
    div[data-baseweb="select"] > div {{ background:white; border-color:#DDD2E3; border-radius:10px; }}
    .hero-note {{ background:#F3EDF7; border-left:4px solid {PURPLE}; padding:1rem 1.2rem;
      border-radius:0 12px 12px 0; margin:.8rem 0 1.6rem; font-size:1.06rem; }}
    .intro {{ color:#625969; font-size:1.08rem; margin-bottom:1.3rem; }}
    .eyebrow, .group-label {{ color:{PURPLE}; text-transform:uppercase; letter-spacing:.095em;
      font-weight:750; font-size:.78rem; }}
    .group-label {{ margin:2rem 0 .7rem; padding-bottom:.45rem; border-bottom:1px solid #DED3E4; }}
    .compact-group {{ color:{PURPLE}; text-transform:uppercase; letter-spacing:.085em; font-weight:750;
      font-size:.72rem; margin:.45rem 0 .15rem; padding-bottom:.22rem; border-bottom:1px solid #DED3E4; }}
    .compact-asset {{ line-height:1.15; padding:.05rem 0; }}
    .compact-name {{ font-size:.92rem; font-weight:720; color:#2C2530; }}
    .compact-purpose {{ font-size:.72rem; color:#6A616E; white-space:nowrap; overflow:hidden;
      text-overflow:ellipsis; margin-top:.12rem; }}
    .asset-name {{ font-size:1.22rem; line-height:1.25; font-weight:750; color:#2C2530; margin-bottom:.45rem; }}
    .asset-copy {{ color:#514957; line-height:1.48; min-height:6.2rem; }}
    .effort-pill {{ display:inline-block; background:#EEE7F2; color:{PURPLE}; border-radius:999px;
      padding:.18rem .55rem; font-size:.76rem; font-weight:700; margin-bottom:.65rem; }}
    .nav-current {{ background:{PURPLE}; color:white; padding:.7rem 1rem; border-radius:999px;
      text-align:center; font-weight:700; }}
    .rank-card {{ background:white; border:1px solid #E7DFEA; border-radius:13px;
      padding:.9rem 1rem; min-height:112px; }}
    .stButton>button, .stDownloadButton>button {{ border-radius:999px; }}
    .stButton>button[kind="primary"] {{ background:{PURPLE}; border-color:{PURPLE}; }}
    hr {{ border-color:#ECE6EF; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# The bank is intentionally comprehensive. Selection—not omission—is what keeps the support light.
GROUPS = {
    "Direction and project shape": [
        ("Initiative-on-a-page", "One-page view of purpose, scope, outcomes, major activity and support needs.", "Explains the initiative quickly and consistently.", "Light", 2),
        ("Case for change", "Concise account of the problem, opportunity, evidence and why action matters now.", "Creates a shared rationale for university-wide change.", "Medium", 4),
        ("Design principles", "A short set of principles that guide choices about inclusion, partnership and delivery.", "Keeps decentralised decisions aligned without centralising control.", "Light", 2),
        ("Scope and boundaries note", "What is in scope, out of scope, related, and still emerging.", "Reduces misunderstanding and unmanaged expansion.", "Light", 2),
        ("Workstream and activity map", "A simple picture of how major strands of work relate to each other.", "Makes the whole initiative visible without becoming a task tracker.", "Medium", 4),
        ("Outcomes and benefits map", "Connects intended outputs to changes for staff, students and the institution.", "Keeps attention on value rather than production of deliverables.", "Medium", 4),
    ],
    "Delivery, timing and coordination": [
        ("Roadmap and milestone map", "Major phases, learning points and decision moments—not a detailed Gantt chart.", "Shows sequencing and when support may be needed.", "Medium", 4),
        ("Deliverables map", "A concise list of the important things the initiative expects to produce or enable.", "Clarifies what meaningful progress looks like.", "Light", 2),
        ("Dependency map", "Teams, systems, decisions, policies or partners that progress relies on.", "Shows where connection, sponsorship or unblocking may help.", "Medium", 4),
        ("Resource and capacity snapshot", "A light view of roles, capability and material capacity constraints.", "Makes trade-offs discussable without tracking individual performance.", "Medium", 3),
        ("Support request list", "Specific requests for advocacy, decisions, connections or resourcing.", "Turns line of sight into useful, actionable support.", "Light", 1),
        ("Decision and assumption log", "Only consequential decisions, assumptions and their rationale.", "Preserves memory and avoids reopening settled choices.", "Light", 2),
        ("Issue and action snapshot", "A short-lived view of issues needing attention and agreed responses.", "Prevents important unresolved matters from becoming invisible.", "Medium", 2),
    ],
    "People, partnership and adoption": [
        ("Stakeholder ecosystem map", "People and groups affected by, contributing to or able to influence the initiative.", "Supports thoughtful engagement across faculties and central units.", "Medium", 4),
        ("Student voice and co-design plan", "How diverse students will shape, test and interpret the work.", "Makes student partnership deliberate rather than incidental.", "Medium", 5),
        ("Engagement plan", "Key conversations, purposes, participants and feedback loops.", "Coordinates engagement without logging every interaction.", "Medium", 4),
        ("Change impact and readiness snapshot", "How roles, practices, workload and local contexts may change, and where readiness differs.", "Surfaces the human work of transformation early.", "Medium", 5),
        ("Communication plan light", "Who needs to understand what, when, through which channel and why.", "Reduces fragmented or repetitive communication.", "Medium", 3),
        ("Capability and professional learning plan", "Capabilities people need and the support, communities or learning that will build them.", "Connects transformation to sustained changes in practice.", "Medium", 5),
    ],
    "Evaluation, evidence and learning": [
        ("Program logic / theory of change", "How activities are expected to lead to outputs, outcomes and longer-term impact.", "Makes the initiative’s causal assumptions visible and testable.", "Medium", 5),
        ("Evaluation framework and key questions", "What the group needs to learn about implementation, outcomes, equity and value.", "Ensures evaluation is designed early and proportionately.", "Medium", 5),
        ("Measures, evidence and data plan", "Indicators, qualitative evidence, sources, responsibilities and collection timing.", "Makes credible evaluation possible without collecting everything.", "Heavy", 8),
        ("Baseline and context snapshot", "The starting conditions against which meaningful change can be interpreted.", "Prevents later evaluation from relying on memory or weak comparisons.", "Medium", 5),
        ("Pilot and learning design", "Questions, participants, evidence and review points for pilots or local experiments.", "Turns pilots into structured learning rather than isolated activity.", "Medium", 4),
        ("Lessons and insights log", "A light record of what is being learned, for whom, and what may change as a result.", "Preserves learning across workstreams and iterations.", "Light", 2),
        ("Benefits realisation review", "Periodic reflection on whether expected benefits are emerging and what is enabling them.", "Keeps ownership of benefits alive beyond initial delivery.", "Medium", 4),
    ],
    "Quality, inclusion and responsible practice": [
        ("Inclusive design and accessibility checklist", "A practical set of prompts for accessibility, universal design and diverse learner needs.", "Makes inclusion part of design decisions rather than a final check.", "Medium", 4),
        ("Quality and standards alignment note", "How the initiative relates to institutional policy, academic quality and external standards.", "Supports self-assurance without turning the initiative into compliance work.", "Light", 3),
        ("Ethics, privacy and data check", "Questions about consent, privacy, data stewardship, safety and unintended impacts.", "Identifies responsible-practice needs before evidence or technology is deployed.", "Medium", 4),
        ("Risk and benefits snapshot", "A short view of material risks, expected benefits and sensible mitigations.", "Prepares the group for questions and supports early action.", "Light", 2),
        ("Escalation and update triggers", "Circumstances that should prompt a conversation with Gregory or others.", "Separates ordinary local management from matters needing leadership attention.", "Light", 1),
    ],
    "Communication and line of sight": [
        ("Short narrative brief", "Reusable explanation of the initiative’s purpose, value and direction.", "Creates a coherent institutional story.", "Light", 2),
        ("10-minute briefing deck", "Short presentation of current work, learning, risks, benefits and support required.", "Supports senior, committee or stakeholder conversations.", "Medium", 4),
        ("Light-touch update note", "A brief update only when something material changes or a check-in is useful.", "Provides line of sight without creating a reporting machine.", "Light", 1),
        ("Committee / governance readiness note", "Likely future questions, evidence available, gaps and the current narrative.", "Prepares for governance interest without imposing it now.", "Light", 2),
        ("Sponsor line-of-sight agreement", "What Gregory needs to see, when, why and what he can usefully do with it.", "Makes visibility purposeful and protects Charlotte’s ownership.", "Light", 1),
    ],
    "Transition, scaling and sustainability": [
        ("Future operating model options", "Possible ownership, service, role and relationship arrangements after the initiative matures.", "Starts sustainability thinking without locking in a model too early.", "Heavy", 8),
        ("Implementation and adoption plan", "How tested approaches will move into wider practice, including support and local adaptation.", "Connects promising design to real institutional adoption.", "Heavy", 8),
        ("Transition and handover plan", "How knowledge, ownership, support and unfinished work will move into ongoing operation.", "Avoids a cliff edge between project activity and business-as-usual ownership.", "Medium", 5),
        ("Scaling and sustainability note", "Conditions, costs, capabilities and choices involved in sustaining or expanding the work.", "Supports deliberate decisions about scale rather than assuming it.", "Medium", 5),
        ("Knowledge and resource index", "A small, maintained index of the initiative’s current reusable resources and where they live.", "Makes useful knowledge findable without building a document repository in the app.", "Light", 2),
    ],
}

BASE_ASSETS = {
    item[0]: {"group": group, "description": item[1], "purpose": item[2], "effort": item[3], "days": item[4]}
    for group, items in GROUPS.items() for item in items
}

# A deliberately bounded meeting shortlist. Together these 20 items cover the
# transformation lifecycle without asking Charlotte to scan the full reference bank.
SCREEN1_GROUPS = {
    "Direction and value": [
        "Initiative-on-a-page", "Case for change", "Scope and boundaries note",
        "Workstream and activity map", "Outcomes and benefits map",
    ],
    "Delivery and support": [
        "Roadmap and milestone map", "Dependency map", "Resource and capacity snapshot",
        "Support request list", "Risk and benefits snapshot",
    ],
    "People and adoption": [
        "Stakeholder ecosystem map", "Student voice and co-design plan",
        "Change impact and readiness snapshot", "Communication plan light",
        "Capability and professional learning plan",
    ],
    "Evaluation, quality and sustainment": [
        "Program logic / theory of change", "Evaluation framework and key questions",
        "Measures, evidence and data plan", "Inclusive design and accessibility checklist",
        "Transition and handover plan",
    ],
}
SCREEN1_NAMES = [name for names in SCREEN1_GROUPS.values() for name in names]

VISIBILITY = [
    "Share once when created",
    "Share when materially updated",
    "Discuss at ad hoc check-ins",
    "Discuss at scheduled check-ins",
    "Only share if a risk, dependency or decision emerges",
    "Not normally visible to Gregory",
]
DECISIONS = ["Create now", "Create later", "Only if triggered", "Do not create after discussion"]
IAC_CONTEXT = [
    "University definition of inclusive teaching and learning",
    "REAL Framework pilot",
    "Recruitment and onboarding of Inclusive Learning Designers",
    "Neuroinclusive professional learning",
    "Blackboard Ally and digital accessibility guidance",
    "Inclusive Learning Hub",
    "Faculty pilots to reduce recurring student and examination adjustments",
    "Student Education Equity Committee connection",
]


def slug(name):
    return "".join(char.lower() if char.isalnum() else "_" for char in name).strip("_")


def all_assets():
    assets = dict(BASE_ASSETS)
    custom_name = st.session_state.get("custom_name", "").strip()
    if custom_name:
        assets[custom_name] = {
            "group": "Charlotte’s idea",
            "description": st.session_state.get("custom_description", "").strip() or "An additional artefact proposed by Charlotte.",
            "purpose": st.session_state.get("custom_purpose", "").strip() or "To be explored in the conversation.",
            "effort": st.session_state.get("custom_effort", "Light"),
            "days": {"Light": 2, "Medium": 5, "Heavy": 8}[st.session_state.get("custom_effort", "Light")],
        }
    return assets


def selected_names():
    selected = [
        name for name in SCREEN1_NAMES
        if st.session_state.get(f"select_{slug(name)}") in ("Yes", True)
    ]
    custom = st.session_state.get("custom_name", "").strip()
    if custom:
        selected.append(custom)
    return selected


def shortlist_frame(names):
    rows = []
    group_lookup = {name: group for group, members in SCREEN1_GROUPS.items() for name in members}
    for name in names:
        rows.append({
            "Category": group_lookup[name],
            "Project resource": name,
            "Why useful": BASE_ASSETS[name]["purpose"],
            "Select": st.session_state.get(f"select_{slug(name)}") in ("Yes", True),
        })
    return pd.DataFrame(rows)


def store_shortlist(frame):
    for _, row in frame.iterrows():
        st.session_state[f"select_{slug(row['Project resource'])}"] = bool(row["Select"])


def asset_note(name):
    if name == st.session_state.get("custom_name", "").strip():
        return st.session_state.get("custom_notes", "").strip()
    return st.session_state.get(f"notes_{slug(name)}", "").strip()


def go_to(screen):
    st.session_state.screen = screen


def discussion_seed(selected):
    assets = all_assets()
    rows = []
    for name in selected:
        meta = assets[name]
        s = slug(name)
        effort = st.session_state.get(f"burden_{s}", meta["effort"])
        effort = {"Light": "Low", "Medium": "Medium", "Heavy": "High"}.get(effort, effort)
        rows.append({
            "Project resource": name,
            "Charlotte": int(st.session_state.get(f"rating_{s}_charlotte", 3)),
            "Greg": int(st.session_state.get(f"rating_{s}_gregory", 3)),
            "Stakeholders": int(st.session_state.get(f"rating_{s}_stakeholders", 3)),
            "Effort": effort,
            "Time on task (days)": float(st.session_state.get(f"days_{s}", meta["days"])),
        })
    return pd.DataFrame(rows)


def reconcile_discussion(selected):
    signature = tuple(selected)
    if st.session_state.get("discussion_signature") != signature:
        fresh = discussion_seed(selected)
        old = st.session_state.get("discussion_df")
        if isinstance(old, pd.DataFrame) and not old.empty:
            lookup = old.set_index("Project resource").to_dict("index")
            for index, row in fresh.iterrows():
                previous = lookup.get(row["Project resource"])
                if previous:
                    for column in fresh.columns[1:]:
                        if column in previous:
                            fresh.at[index, column] = previous[column]
        st.session_state.discussion_df = fresh
        st.session_state.discussion_signature = signature
        st.session_state.pop("discussion_editor_v1", None)


def calendar_board_html(discussion):
    month_starts = pd.date_range(date.today().replace(day=1), date(date.today().year, 12, 1), freq="MS")
    months = [month.strftime("%B") for month in month_starts]
    total_weeks = max(4, len(months) * 4)
    palette = ["#51247A", "#8246AF", "#2F7D8C", "#D06B42", "#3B6FB6", "#A33F6B", "#4F8A5B", "#8B6B3E"]
    tasks = []
    for index, row in discussion.iterrows():
        days = max(0.5, float(row["Time on task (days)"]))
        tasks.append({"id": f"task-{index}", "name": str(row["Project resource"]), "days": days, "colour": palette[index % len(palette)]})
    payload = json.dumps({"months": months, "totalWeeks": total_weeks, "tasks": tasks})
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}} body{{margin:0;background:#FCFBFD;color:#29232D;font:14px -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}}
.hint{{margin:0 0 14px;color:#625969}} .board{{border:1px solid #DED4E3;border-radius:14px;overflow:hidden;background:white}}
.head,.task-row{{display:grid;grid-template-columns:minmax(150px,220px) minmax(0,1fr)}}
.name-head{{padding:10px 12px;background:#F3EDF7;color:#51247A;font-weight:750;border-right:1px solid #DED4E3}}
.months{{display:grid;grid-template-columns:repeat({len(months)},1fr);background:#F3EDF7}}
.month{{padding:7px 2px;text-align:center;color:#51247A;font-weight:750;border-right:1px solid #CDBFD5}}
.week-head{{display:grid;grid-template-columns:repeat({total_weeks},1fr);grid-column:2;background:#FAF8FB;border-top:1px solid #E7E0EA}}
.week-head span{{text-align:center;padding:4px 0;font-size:10px;color:#776D7B;border-right:1px solid #ECE6EF}}
.task-row{{min-height:54px;border-top:1px solid #ECE6EF}} .task-name{{padding:9px 12px;border-right:1px solid #DED4E3;font-weight:650;line-height:1.25;display:flex;align-items:center}}
.track{{position:relative;min-width:0;overflow:hidden;background:#FDFCFE}}
.grid{{position:absolute;inset:0;display:grid;grid-template-columns:repeat({total_weeks},1fr)}}
.cell{{border-right:1px dashed #E6DFE9}} .cell.month-end{{border-right:2px solid #CFC2D6}}
.bar{{position:absolute;top:11px;height:31px;border-radius:7px;color:white;font-weight:750;font-size:12px;display:flex;align-items:center;justify-content:center;cursor:grab;box-shadow:0 2px 5px #33233f33;overflow:hidden;white-space:nowrap;user-select:none;touch-action:none}}
.bar:active{{cursor:grabbing}} .download{{margin-top:16px;display:flex;justify-content:flex-end}}
button{{border:0;border-radius:999px;background:#51247A;color:white;font-weight:700;padding:10px 18px;cursor:pointer}}
@media(max-width:760px){{.head,.task-row{{grid-template-columns:135px minmax(0,1fr)}}.task-name{{font-size:12px;padding:8px}}.month{{font-size:11px}}}}
</style></head><body>
<p class="hint">Drag each coloured bar horizontally. Bars snap to week positions; their length reflects the time-on-task estimate.</p>
<div class="board"><div class="head"><div class="name-head">PROJECT RESOURCE</div><div class="months" id="months"></div><div></div><div class="week-head" id="weeks"></div></div><div id="rows"></div></div>
<div class="download"><button id="download">Download calendar as CSV</button></div>
<script>
const data={payload}; const positions={{}};
const monthsEl=document.getElementById('months'); data.months.forEach(m=>{{const d=document.createElement('div');d.className='month';d.textContent=m;monthsEl.appendChild(d)}});
const weeksEl=document.getElementById('weeks'); for(let i=0;i<data.totalWeeks;i++){{const s=document.createElement('span');s.textContent='W'+((i%4)+1);weeksEl.appendChild(s)}}
function place(bar,slot){{const weeks=Math.max(0.071,Number(bar.dataset.days)/7);const max=Math.max(0,data.totalWeeks-weeks);slot=Math.max(0,Math.min(Math.round(slot),Math.floor(max)));positions[bar.id]=slot;bar.style.left=(slot/data.totalWeeks*100)+'%';bar.style.width=(weeks/data.totalWeeks*100)+'%';}}
const rows=document.getElementById('rows'); data.tasks.forEach((task,index)=>{{
 const row=document.createElement('div');row.className='task-row';const label=document.createElement('div');label.className='task-name';label.textContent=task.name;
 const track=document.createElement('div');track.className='track';const grid=document.createElement('div');grid.className='grid';
 for(let i=0;i<data.totalWeeks;i++){{const cell=document.createElement('div');cell.className='cell'+((i+1)%4===0?' month-end':'');grid.appendChild(cell)}}track.appendChild(grid);
 const bar=document.createElement('div');bar.className='bar';bar.id=task.id;bar.dataset.days=task.days;bar.style.background=task.colour;bar.textContent=task.days+'d';track.appendChild(bar);place(bar,0);
 bar.addEventListener('pointerdown',e=>{{e.preventDefault();bar.setPointerCapture(e.pointerId);bar.dataset.dragging='yes';}});
 bar.addEventListener('pointermove',e=>{{if(bar.dataset.dragging!=='yes')return;const r=track.getBoundingClientRect();place(bar,(e.clientX-r.left)/r.width*data.totalWeeks);}});
 bar.addEventListener('pointerup',e=>{{bar.dataset.dragging='no';if(bar.hasPointerCapture(e.pointerId))bar.releasePointerCapture(e.pointerId);}});
 let mouseDragging=false;bar.addEventListener('mousedown',e=>{{e.preventDefault();mouseDragging=true;}});
 document.addEventListener('mousemove',e=>{{if(!mouseDragging)return;const r=track.getBoundingClientRect();place(bar,(e.clientX-r.left)/r.width*data.totalWeeks);}});
 document.addEventListener('mouseup',()=>{{mouseDragging=false;}});
 track.addEventListener('click',e=>{{if(e.target===bar)return;const r=track.getBoundingClientRect();place(bar,(e.clientX-r.left)/r.width*data.totalWeeks);}});
 row.appendChild(label);row.appendChild(track);rows.appendChild(row);
}});
document.getElementById('download').onclick=()=>{{
 const lines=[['Project resource','Start month','Start week','Time on task (days)','Duration in weeks','End month','End week']];
 data.tasks.forEach(t=>{{const start=positions[t.id]||0;const duration=t.days/7;const end=Math.min(data.totalWeeks-0.001,start+duration);lines.push([t.name,data.months[Math.floor(start/4)],(start%4)+1,t.days,duration.toFixed(2),data.months[Math.floor(end/4)],(Math.floor(end)%4)+1])}});
 const csv=lines.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\\n');const blob=new Blob([csv],{{type:'text/csv'}});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='inclusive-learning-resource-calendar.csv';a.click();URL.revokeObjectURL(a.href);
}};
</script></body></html>"""


def prepare_schedule():
    st.session_state.schedule_signature = None
    st.session_state.force_schedule_refresh = True
    st.session_state.pop("schedule_editor", None)
    st.session_state.pop("schedule_editor_v2", None)
    st.session_state.screen = 3


def schedule_control_key(name, field):
    return f"schedule_{slug(name)}_{field}"


def update_schedule_end(name):
    start = st.session_state[schedule_control_key(name, "start")]
    duration = int(st.session_state[schedule_control_key(name, "duration")])
    st.session_state[schedule_control_key(name, "end")] = start + timedelta(days=max(1, duration) - 1)


def update_schedule_duration(name):
    start = st.session_state[schedule_control_key(name, "start")]
    end = st.session_state[schedule_control_key(name, "end")]
    st.session_state[schedule_control_key(name, "duration")] = max(1, (end - start).days + 1)


def score(name, person):
    return st.session_state.get(f"rating_{slug(name)}_{person}", 3)


def ranked(selected, score_fn):
    if not selected:
        return "Nothing selected yet."
    ordered = sorted(selected, key=score_fn, reverse=True)
    top_value = score_fn(ordered[0])
    tied = [name for name in ordered if score_fn(name) == top_value]
    return f"{', '.join(tied)} · {top_value}"


def schedule_seed(selected):
    assets = all_assets()
    rows = []
    for name in selected:
        s = slug(name)
        start = st.session_state.get(f"start_{s}", date.today())
        end = st.session_state.get(f"end_{s}", start + timedelta(days=13))
        rows.append({
            "Project resource": name,
            "Category": assets[name]["group"],
            "Decision": "Create now",
            "Start": start,
            "End": end,
            "Person-days": float(st.session_state.get(f"days_{s}", assets[name]["days"])),
            "Why worth creating": st.session_state.get(f"worth_{s}", "").strip() or assets[name]["purpose"],
            "Gregory visibility": st.session_state.get(f"visibility_{s}", VISIBILITY[1]),
        })
    return pd.DataFrame(rows)


def reconcile_schedule(selected):
    signature = tuple(selected)
    if st.session_state.get("schedule_signature") != signature:
        fresh = schedule_seed(selected)
        old = st.session_state.get("schedule_df")
        force_refresh = st.session_state.pop("force_schedule_refresh", False)
        if isinstance(old, pd.DataFrame) and not old.empty and not force_refresh:
            old_lookup = old.set_index("Project resource").to_dict("index")
            for index, row in fresh.iterrows():
                if row["Project resource"] in old_lookup:
                    for column in fresh.columns:
                        if column in old_lookup[row["Project resource"]]:
                            fresh.at[index, column] = old_lookup[row["Project resource"]][column]
        if force_refresh:
            for name in selected:
                for field in ("decision", "start", "duration", "end", "days", "why", "visibility"):
                    st.session_state.pop(schedule_control_key(name, field), None)
        st.session_state.schedule_df = fresh
        st.session_state.schedule_signature = signature


def schedule_from_controls(seed):
    rows = []
    for _, row in seed.iterrows():
        name = row["Project resource"]
        start_value = pd.to_datetime(row["Start"]).date()
        end_value = pd.to_datetime(row["End"]).date()
        duration_value = max(1, (end_value - start_value).days + 1)
        defaults = {
            "decision": row["Decision"], "start": start_value, "duration": duration_value,
            "end": end_value, "days": float(row["Person-days"]),
            "why": row["Why worth creating"], "visibility": row["Gregory visibility"],
        }
        for field, value in defaults.items():
            st.session_state.setdefault(schedule_control_key(name, field), value)
        rows.append({
            "Project resource": name,
            "Category": row["Category"],
            "Decision": st.session_state[schedule_control_key(name, "decision")],
            "Start": st.session_state[schedule_control_key(name, "start")],
            "End": st.session_state[schedule_control_key(name, "end")],
            "Person-days": float(st.session_state[schedule_control_key(name, "days")]),
            "Why worth creating": st.session_state[schedule_control_key(name, "why")],
            "Gregory visibility": st.session_state[schedule_control_key(name, "visibility")],
        })
    return pd.DataFrame(rows)


def effort_profile(schedule):
    records = []
    if schedule.empty:
        return pd.DataFrame(columns=["Date", "Daily effort", "Active resources"]), pd.DataFrame()
    active = schedule[schedule["Decision"] != "Do not create after discussion"].copy()
    active["Start"] = pd.to_datetime(active["Start"], errors="coerce")
    active["End"] = pd.to_datetime(active["End"], errors="coerce")
    active["Person-days"] = pd.to_numeric(active["Person-days"], errors="coerce").fillna(0).clip(lower=0)
    active = active.dropna(subset=["Start", "End"])
    active = active[active["End"] >= active["Start"]]
    for _, row in active.iterrows():
        days = pd.bdate_range(row["Start"], row["End"])
        if len(days) == 0:
            days = pd.DatetimeIndex([row["Start"]])
        daily = float(row["Person-days"]) / len(days)
        for day in days:
            records.append({"Date": day, "Project resource": row["Project resource"], "Daily effort": daily})
    detail = pd.DataFrame(records)
    if detail.empty:
        return pd.DataFrame(columns=["Date", "Daily effort", "Active resources"]), active
    profile = detail.groupby("Date", as_index=False).agg(
        **{"Daily effort": ("Daily effort", "sum"), "Active resources": ("Project resource", "nunique")}
    )
    return profile, active


def spreadsheet_bytes(schedule, profile):
    export = schedule.copy()
    if not export.empty:
        export["Start"] = pd.to_datetime(export["Start"], errors="coerce").dt.strftime("%Y-%m-%d")
        export["End"] = pd.to_datetime(export["End"], errors="coerce").dt.strftime("%Y-%m-%d")
        starts = pd.to_datetime(export["Start"], errors="coerce")
        ends = pd.to_datetime(export["End"], errors="coerce")
        export["Calendar duration (days)"] = (ends - starts).dt.days + 1
    return export.to_csv(index=False).encode("utf-8-sig")


def generate_plan(schedule):
    profile, active = effort_profile(schedule)
    items = []
    for _, row in active.iterrows():
        start = pd.to_datetime(row["Start"]).date().isoformat()
        end = pd.to_datetime(row["End"]).date().isoformat()
        items.append(
            f"**{row['Project resource']} — {str(row['Decision']).lower()}**\n"
            f"  - Why: {row['Why worth creating']}\n"
            f"  - Proposed window: {start} to {end}\n"
            f"  - Estimated effort: {float(row['Person-days']):g} person-days\n"
            f"  - Gregory’s line of sight: {row['Gregory visibility']}"
        )
    peak = "Not yet calculated"
    if not profile.empty:
        peak_row = profile.loc[profile["Daily effort"].idxmax()]
        peak = f"{peak_row['Daily effort']:.1f} person-days per working day on {peak_row['Date'].date().isoformat()}"
    st.session_state.plan = f"""# Minimum Useful Visibility Plan

## Purpose

Create the smallest useful set of project resources for the Inclusive Learning Design initiative, while keeping Charlotte’s ownership central and giving Gregory purposeful, ad hoc line of sight.

## Resources and proposed effort

{chr(10).join(f'- {item}' for item in items) if items else '- No resources currently proposed.'}

## Workload view

- Total estimated effort: {active['Person-days'].sum() if not active.empty else 0:g} person-days.
- Peak modelled effort: {peak}.
- Effort is spread evenly across working days for this planning view; it is an estimate, not time tracking.

## Charlotte’s ownership

Charlotte retains ownership of the initiative’s direction, relationships, local design choices and judgement about which resources remain genuinely useful.

## Dom’s support

Dom can help draft or coordinate selected resources where this reduces Charlotte’s burden and improves connection across delivery activity.

## Working boundary

These resources should be created only to a useful “good enough” standard. They are not a standing reporting framework, and none should be maintained after it stops returning value.

## Immediate next step

Confirm the dates and effort estimates in the schedule, agree who will contribute, and begin only the resources marked “create now”.
"""


# Retain values from controls that are intentionally hidden on later screens.
# Streamlit otherwise cleans up widget-owned keys when a conditional screen changes.
for existing_key in list(st.session_state.keys()):
    if (
        not existing_key.startswith("nav_")
        and not existing_key.startswith("schedule_editor")
        and not existing_key.startswith("shortlist_")
        and not existing_key.startswith("discussion_editor")
    ):
        st.session_state[existing_key] = st.session_state[existing_key]

st.session_state.setdefault("screen", 1)
st.session_state.setdefault("plan", "")
st.session_state.setdefault("custom_name", "")
st.session_state.setdefault("custom_description", "")
st.session_state.setdefault("custom_purpose", "")
st.session_state.setdefault("custom_notes", "")
st.session_state.setdefault("custom_effort", "Light")
defaults = {"Initiative-on-a-page", "Support request list", "Evaluation framework and key questions"}
for name, meta in BASE_ASSETS.items():
    s = slug(name)
    st.session_state.setdefault(f"select_{s}", "Yes" if name in defaults else "No")
    st.session_state.setdefault(f"notes_{s}", "")
    st.session_state.setdefault(f"rating_{s}_charlotte", 4 if name in defaults else 3)
    st.session_state.setdefault(f"rating_{s}_gregory", 4 if name in defaults else 3)
    st.session_state.setdefault(f"rating_{s}_dom", 3)
    st.session_state.setdefault(f"rating_{s}_stakeholders", 3)
    st.session_state.setdefault(f"burden_{s}", "Low" if meta["effort"] == "Light" else meta["effort"])
    st.session_state.setdefault(f"worth_{s}", "")
    st.session_state.setdefault(f"start_{s}", date.today())
    st.session_state.setdefault(f"end_{s}", date.today() + timedelta(days=13))
    st.session_state.setdefault(f"days_{s}", float(meta["days"]))
    st.session_state.setdefault(f"visibility_{s}", VISIBILITY[1])

st.markdown('<div class="eyebrow">Three-person conversation canvas</div>', unsafe_allow_html=True)
st.title("Inclusive Learning Design")
if st.session_state.screen == 1:
    st.caption("Minimum Useful Visibility · Select the smallest useful set of project resources.")
else:
    st.subheader("Minimum Useful Visibility")
    st.markdown(
        '<div class="hero-note"><b>Core question</b><br>Which project resources would be useful enough to create and share, without adding unnecessary project management burden?</div>',
        unsafe_allow_html=True,
    )

with st.sidebar:
    st.header("Keep it small")
    st.caption("The bank is comprehensive so the selection can be deliberate. The plan should still contain only the smallest useful set.")
    st.markdown("1. Charlotte selects\n\n2. The group tests value and timing\n\n3. The group balances effort")
    st.divider()
    st.caption("Effort is an estimate for planning—not individual time tracking or performance monitoring.")
    with st.expander("Optional IAC context"):
        st.caption("Conversation prompts only—not a tracker.")
        st.markdown("\n".join(f"- {item}" for item in IAC_CONTEXT))

nav_cols = st.columns(3, gap="small")
nav_labels = ["1 · Select resources", "2 · Rate & estimate", "3 · Place on calendar"]
for index, (col, label) in enumerate(zip(nav_cols, nav_labels), start=1):
    with col:
        if st.session_state.screen == index:
            st.markdown(f'<div class="nav-current">{label}</div>', unsafe_allow_html=True)
        else:
            st.button(label, key=f"nav_{index}", on_click=go_to, args=(index,), width="stretch")
st.write("")

if st.session_state.screen == 1:
    st.markdown('<div class="eyebrow">Charlotte’s additional resource</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.text_input("Resource title", key="custom_name", placeholder="Optional additional resource")
        st.text_input("Brief description", key="custom_description", placeholder="What is it and what would it help with?")
        st.caption("If a title is entered, this resource is carried into the next screen automatically.")
    st.markdown('<div class="eyebrow" style="margin-top:1.2rem">Project-resource shortlist</div>', unsafe_allow_html=True)
    for name in SCREEN1_NAMES:
        key = f"select_{slug(name)}"
        if not isinstance(st.session_state.get(key), bool):
            st.session_state[key] = st.session_state.get(key) == "Yes"
    for group, names in SCREEN1_GROUPS.items():
        st.markdown(f'<div class="compact-group">{group}</div>', unsafe_allow_html=True)
        for name in names:
            row = st.columns([8, 1.2], vertical_alignment="center")
            meta = BASE_ASSETS[name]
            row[0].markdown(
                f'<div class="compact-asset"><div class="compact-name">{name}</div>'
                f'<div class="compact-purpose" style="white-space:normal">{meta["description"]}</div></div>',
                unsafe_allow_html=True,
            )
            row[1].checkbox("Select", key=f"select_{slug(name)}")
    count = len(selected_names())
    footer = st.columns([1.2, 2.2], vertical_alignment="center")
    footer[0].markdown(f"**{count} selected**")
    footer[1].button("Continue with selected resources →", type="primary", on_click=go_to, args=(2,), width="stretch", disabled=count == 0)

elif st.session_state.screen == 2:
    selected = selected_names()
    reconcile_discussion(selected)
    st.header("Rate usefulness and estimate effort")
    st.markdown('<p class="intro">Use the table as a quick conversation aid. Ratings are from 1 (low) to 5 (high); time on task is the estimated number of working days.</p>', unsafe_allow_html=True)
    if not selected:
        st.warning("No resources are selected. Return to screen 1 and choose at least one.")
    if selected:
        ratings_config = {
            "Project resource": st.column_config.TextColumn("PROJECT RESOURCE", disabled=True, width="large"),
            "Charlotte": st.column_config.SelectboxColumn("CHARLOTTE", options=[1, 2, 3, 4, 5], required=True, width="small"),
            "Greg": st.column_config.SelectboxColumn("GREG", options=[1, 2, 3, 4, 5], required=True, width="small"),
            "Stakeholders": st.column_config.SelectboxColumn("STAKEHOLDERS", options=[1, 2, 3, 4, 5], required=True, width="small"),
            "Effort": st.column_config.SelectboxColumn("EFFORT", options=["Low", "Medium", "High"], required=True, width="small"),
            "Time on task (days)": st.column_config.NumberColumn("TIME ON TASK (DAYS)", min_value=0.5, max_value=180.0, step=0.5, format="%.1f", width="small"),
        }
        ratings = st.data_editor(
            st.session_state.discussion_df,
            key="discussion_editor_v1",
            hide_index=True,
            height=min(720, 38 + len(selected) * 36),
            width="stretch",
            num_rows="fixed",
            column_config=ratings_config,
        )
        st.session_state.discussion_df = ratings
        total_days = float(pd.to_numeric(ratings["Time on task (days)"], errors="coerce").fillna(0).sum())
        summary, action = st.columns([1, 2], vertical_alignment="center")
        summary.markdown(f"**{len(ratings)} resources · {total_days:g} estimated days**")
        action.button("Continue to calendar →", type="primary", on_click=go_to, args=(3,), width="stretch")

else:
    selected = selected_names()
    reconcile_discussion(selected)
    st.header("Place resources on the calendar")
    st.markdown('<p class="intro">Drag each coloured bar horizontally to a month and week. Bar length is proportional to time on task: seven days equals one week, or one quarter of a month.</p>', unsafe_allow_html=True)
    if not selected:
        st.warning("No resources are selected. Return to screen 1 and choose at least one.")
    else:
        board_height = 190 + len(st.session_state.discussion_df) * 55
        st.iframe(calendar_board_html(st.session_state.discussion_df), height=board_height, width="stretch")

st.divider()
st.caption("Select · Rate · Place on the calendar · Download")
