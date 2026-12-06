import streamlit as st
import uuid
import hmac
import hashlib
import pandas as pd
from datetime import date, timedelta
from supabase import create_client

st.set_page_config(page_title="WeDo", page_icon="✅", layout="centered")

st.markdown("""
<style>
.block-container {padding-top: 4.5rem !important;}
.main-title {font-size: 3.6rem; font-weight: 800; text-align: center; margin-bottom: 0; line-height: 1.2;}
.sub-title {font-size: 1.05rem; text-align: center; opacity: .7; margin-bottom: 1.2rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">WeDo</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-title">Everyone\'s work, visible. Who does what, by when.</p>',
    unsafe_allow_html=True,
)

STATUSES = ["To Do", "In Progress", "Done"]
STATUS_LABEL = {"To Do": "🔴 To Do", "In Progress": "🟡 In Progress", "Done": "🟢 Done"}


# ---------- Security helpers ----------
def hash_pw(pw: str) -> str:
    return hashlib.sha256(("wedo-salt:" + pw).encode()).hexdigest()


def check_pw(pw: str, hashed: str) -> bool:
    return hmac.compare_digest(hash_pw(pw), hashed)


# ---------- Database (Supabase) ----------
@st.cache_resource
def get_db():
    try:
        return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])
    except Exception:
        return None


db = get_db()
if db is None:
    st.error("Database not configured. Add SUPABASE_URL and SUPABASE_KEY to the app secrets.")
    st.stop()


def load_project(project_id):
    res = db.table("projects").select("data").eq("id", project_id).execute()
    return res.data[0]["data"] if res.data else None


def save_project(project_id, data):
    db.table("projects").upsert({"id": project_id, "data": data}).execute()


def make_demo():
    t = date.today()
    return {
        "name": "Demo Project – Group Assignment",
        "leader_password": hash_pw("leader123"),
        "member_password": hash_pw("member123"),
        "members": ["Thabo", "Lerato", "Sipho", "Naledi"],
        "tasks": [
            {"id": "t1", "title": "Research the topic", "assigned_to": "Thabo",
             "due_date": str(t - timedelta(days=1)), "status": "Done", "completed_at": str(t - timedelta(days=2))},
            {"id": "t2", "title": "Create the presentation slides", "assigned_to": "Lerato",
             "due_date": str(t + timedelta(days=4)), "status": "In Progress"},
            {"id": "t3", "title": "Write the report introduction", "assigned_to": "Sipho",
             "due_date": str(t - timedelta(days=1)), "status": "To Do"},
            {"id": "t4", "title": "Prepare the conclusion and references", "assigned_to": "Naledi",
             "due_date": str(t + timedelta(days=5)), "status": "To Do"},
            {"id": "t5", "title": "Collect sources", "assigned_to": "Thabo",
             "due_date": str(t - timedelta(days=2)), "status": "Done", "completed_at": str(t - timedelta(days=3))},
            {"id": "t6", "title": "Proofread the report", "assigned_to": "Naledi",
             "due_date": str(t + timedelta(days=3)), "status": "In Progress"},
        ],
    }


@st.cache_resource
def ensure_demo(day: str):
    save_project("demo2027", make_demo())  # resets the demo daily so its dates stay fresh
    return True


ensure_demo(str(date.today()))


def create_project(name, leader_pw, member_pw):
    project_id = str(uuid.uuid4())[:8]
    save_project(project_id, {
        "name": name,
        "leader_password": hash_pw(leader_pw),
        "member_password": hash_pw(member_pw),
        "members": [],
        "tasks": [],
    })
    return project_id


# ---------- Helpers ----------
def is_overdue(task):
    return task["status"] != "Done" and date.fromisoformat(task["due_date"]) < date.today()


def contribution_df(project):
    tasks = project["tasks"]
    total_done = sum(1 for t in tasks if t["status"] == "Done")
    rows = []
    for m in project["members"]:
        mine = [t for t in tasks if t["assigned_to"] == m]
        done = sum(1 for t in mine if t["status"] == "Done")
        overdue = sum(1 for t in mine if is_overdue(t))
        share = f"{round(100 * done / total_done)}%" if total_done else "0%"
        rows.append({"Member": m, "Assigned": len(mine), "Done": done,
                     "Overdue": overdue, "Share of completed work": share})
    return pd.DataFrame(rows)


for key, default in [("current_project", None), ("role", None), ("member_name", "")]:
    if key not in st.session_state:
        st.session_state[key] = default


def leave():
    st.session_state.current_project = None
    st.session_state.role = None
    st.session_state.member_name = ""
    st.rerun()


# ========== HOME SCREEN ==========
if st.session_state.current_project is None:

    st.info(
        "💡 **Testers / reviewers**\n\n"
        "Project code: `demo2027`\n\n"
        "Leader password: `leader123`\n\n"
        "Member password: `member123`"
    )

    tab1, tab2 = st.tabs(["Join Existing Project", "Create New Project"])

    with tab1:
        st.subheader("Join an existing project")
        join_code = st.text_input("Project code", placeholder="e.g. demo2027")
        join_password = st.text_input("Password", type="password", key="join_pw")

        if st.button("Join Project", type="primary"):
            code = join_code.strip()
            project = load_project(code) if code else None
            if project and check_pw(join_password, project["leader_password"]):
                st.session_state.current_project, st.session_state.role = code, "leader"
                st.rerun()
            elif project and check_pw(join_password, project["member_password"]):
                st.session_state.current_project, st.session_state.role = code, "member"
                st.rerun()
            else:
                st.error("Incorrect code or password")

    with tab2:
        st.subheader("Create a new project")
        project_name = st.text_input("Project name", placeholder="e.g. Marketing Assignment")
        leader_pw = st.text_input("Leader password", type="password", key="create_leader_pw")
        member_pw = st.text_input("Member password (share with your group)", type="password", key="create_member_pw")

        if st.button("Create Project", type="primary"):
            if project_name.strip() and leader_pw and member_pw:
                pid = create_project(project_name.strip(), leader_pw, member_pw)
                st.session_state.current_project, st.session_state.role = pid, "leader"
                st.rerun()
            else:
                st.error("Enter a project name and both passwords")

    st.divider()
    st.subheader("Why WeDo?")
    st.markdown(
        "We asked 4 university students about group projects. All four named the same "
        "problem: **unequal effort**.\n\n"
        "- One said some members *\"hardly show up/work\"* but get the same marks.\n"
        "- Another named *\"unclear ownership and uneven effort\"*.\n"
        "- Others spend time reminding teammates, and one person's slacking blocks everyone else.\n\n"
        "**WeDo makes who-does-what visible.** Every task has one owner and a deadline, "
        "late work shows up for the whole group, and the group gets a simple summary of who "
        "contributed what.\n\n"
        "They also told us what would make them quit a tool: clutter and too many clicks. "
        "So WeDo stays small on purpose."
    )

# ========== INSIDE A PROJECT ==========
else:
    project_id = st.session_state.current_project
    role = st.session_state.role
    project = load_project(project_id)

    if project is None:
        leave()

    col1, col2 = st.columns([4, 1])
    with col1:
        st.subheader(f"📁 {project['name']}")
        who = "Leader" if role == "leader" else (st.session_state.member_name or "Member")
        st.caption(f"Code: `{project_id}` • Signed in as **{who}**")
    with col2:
        if st.button("Leave"):
            leave()

    # Members choose who they are
    if role == "member" and not st.session_state.member_name:
        if not project["members"]:
            st.info("Ask your project leader to add you as a member first.")
            st.stop()
        chosen = st.selectbox("Who are you?", project["members"])
        if st.button("Continue", type="primary"):
            st.session_state.member_name = chosen
            st.rerun()
        st.stop()

    me = "Leader" if role == "leader" else st.session_state.member_name
    tasks = project["tasks"]

    # Progress + who is behind
    if tasks:
        done_n = sum(1 for t in tasks if t["status"] == "Done")
        st.progress(done_n / len(tasks), text=f"{done_n} of {len(tasks)} tasks done")
    behind = {}
    for t in tasks:
        if is_overdue(t):
            behind[t["assigned_to"]] = behind.get(t["assigned_to"], 0) + 1
    if behind:
        st.warning("⏰ Behind: " + ", ".join(f"{n} ({c} overdue)" for n, c in behind.items()))

    tab_tasks, tab_contrib, tab_team = st.tabs(["Tasks", "Contributions", "Team"])

    # ----- Tasks -----
    with tab_tasks:
        if role == "leader":
            with st.expander("➕ Add New Task", expanded=False):
                with st.form("add_task_form", clear_on_submit=True):
                    task_title = st.text_input("Task title", placeholder="e.g. Design the homepage")
                    assigned_to = st.selectbox("Assign to", options=["Unassigned"] + project["members"])
                    due_date = st.date_input("Due date", value=date.today())
                    add_task = st.form_submit_button("Add Task", type="primary")
                    if add_task and task_title.strip():
                        tasks.append({
                            "id": str(uuid.uuid4())[:8],
                            "title": task_title.strip(),
                            "assigned_to": assigned_to,
                            "due_date": str(due_date),
                            "status": "To Do",
                        })
                        save_project(project_id, project)
                        st.rerun()

        if not tasks:
            st.info("No tasks yet." + (" Add the first one above." if role == "leader" else " Your leader will add them."))
        else:
            order = {s: i for i, s in enumerate(STATUSES)}
            for task in sorted(tasks, key=lambda t: (order.get(t["status"], 0), t["due_date"])):
                overdue = is_overdue(task)
                can_edit = role == "leader" or task["assigned_to"] == me
                with st.container(border=True):
                    top = st.columns([6, 1])
                    with top[0]:
                        st.markdown(f"**{task['title']}**")
                    with top[1]:
                        if role == "leader" and st.button("🗑️", key=f"del_{task['id']}", help="Delete task"):
                            project["tasks"] = [t for t in tasks if t["id"] != task["id"]]
                            save_project(project_id, project)
                            st.rerun()

                    bottom = st.columns(3)
                    with bottom[0]:
                        st.caption(f"👤 {task['assigned_to']}")
                    with bottom[1]:
                        st.caption(f"📅 {task['due_date']}" + (" ⚠️ Overdue" if overdue else ""))
                    with bottom[2]:
                        new_status = st.selectbox(
                            "Status",
                            options=STATUSES,
                            index=STATUSES.index(task["status"]),
                            key=f"status_{task['id']}",
                            format_func=lambda s: STATUS_LABEL[s],
                            label_visibility="collapsed",
                            disabled=not can_edit,
                        )
                        if new_status != task["status"]:
                            task["status"] = new_status
                            if new_status == "Done":
                                task["completed_at"] = str(date.today())
                                task["completed_by"] = me
                            else:
                                task.pop("completed_at", None)
                                task.pop("completed_by", None)
                            save_project(project_id, project)
                            st.rerun()
                    if task["status"] == "Done" and task.get("completed_at"):
                        st.caption(f"✔ Completed {task['completed_at']}")
                    if not can_edit:
                        st.caption("Only the owner or the leader can update this task.")

    # ----- Contributions -----
    with tab_contrib:
        st.subheader("Who contributed what")
        if not project["members"] or not tasks:
            st.info("Add members and tasks to see the contribution summary.")
        else:
            df = contribution_df(project)
            st.dataframe(df, hide_index=True)
            st.caption("Share of completed work = the member's finished tasks out of all finished tasks.")
            st.download_button(
                "Download summary (CSV)",
                data=df.to_csv(index=False),
                file_name=f"wedo_contributions_{project_id}.csv",
                mime="text/csv",
            )

    # ----- Team -----
    with tab_team:
        st.subheader("👥 Members")
        if project["members"]:
            st.write(" • ".join(project["members"]))
        else:
            st.info("No members yet.")
        if role == "leader":
            with st.form("add_member_form", clear_on_submit=True):
                new_member = st.text_input("Add member name", placeholder="e.g. Thabo")
                if st.form_submit_button("Add Member") and new_member.strip():
                    name = new_member.strip()
                    if name.lower() in [m.lower() for m in project["members"]]:
                        st.warning("This member already exists")
                    else:
                        project["members"].append(name)
                        save_project(project_id, project)
                        st.rerun()
            st.caption("Share the project code and the member password with your group.")
