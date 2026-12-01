import streamlit as st
import uuid
from datetime import date, timedelta
from supabase import create_client, Client

# ---------------- Supabase Connection ----------------
SUPABASE_URL = "https://nytkozbuegpirjfrgly.supabase.co"
SUPABASE_KEY = "sb_publishable_U-o0SnXlfYwOSKv7EkP0Vg_w8sg86uP"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="WeDo – Why we do?",
    page_icon="✅",
    layout="wide"
)

st.title("WeDo")
st.caption("Why we do? – Simple group project tracker")

# ---------------- Helper Functions ----------------
def get_project(project_id: str):
    response = supabase.table("projects").select("*").eq("id", project_id).execute()
    if response.data:
        return response.data[0]
    return None

def create_project(name: str, password: str):
    project_id = str(uuid.uuid4())[:8]
    data = {
        "id": project_id,
        "name": name,
        "password": password,
        "members": [],
        "tasks": []
    }
    supabase.table("projects").insert(data).execute()
    return project_id

def update_project(project_id: str, members=None, tasks=None):
    update_data = {}
    if members is not None:
        update_data["members"] = members
    if tasks is not None:
        update_data["tasks"] = tasks
    if update_data:
        supabase.table("projects").update(update_data).eq("id", project_id).execute()

def ensure_demo_project():
    """Make sure the permanent demo project exists"""
    demo = get_project("demo2027")
    if not demo:
        demo_data = {
            "id": "demo2027",
            "name": "Demo Project – Group Assignment",
            "password": "wedo123",
            "members": ["Thabo", "Lerato", "Sipho", "Naledi"],
            "tasks": [
                {
                    "id": "t1",
                    "title": "Research the topic",
                    "assigned_to": "Thabo",
                    "due_date": str(date.today() + timedelta(days=2)),
                    "status": "Done"
                },
                {
                    "id": "t2",
                    "title": "Create the presentation slides",
                    "assigned_to": "Lerato",
                    "due_date": str(date.today() + timedelta(days=4)),
                    "status": "In Progress"
                },
                {
                    "id": "t3",
                    "title": "Write the report introduction",
                    "assigned_to": "Sipho",
                    "due_date": str(date.today() + timedelta(days=3)),
                    "status": "To Do"
                },
                {
                    "id": "t4",
                    "title": "Prepare the conclusion & references",
                    "assigned_to": "Naledi",
                    "due_date": str(date.today() + timedelta(days=5)),
                    "status": "To Do"
                }
            ]
        }
        supabase.table("projects").insert(demo_data).execute()

# Ensure demo project exists
ensure_demo_project()

# ---------------- Session State ----------------
if "current_project" not in st.session_state:
    st.session_state.current_project = None

# ========== HOME SCREEN ==========
if st.session_state.current_project is None:

    st.info("💡 **For testers / reviewers:** Use Project Code `demo2027` and Password `wedo123`")

    tab1, tab2 = st.tabs(["Create New Project", "Join Existing Project"])

    with tab1:
        st.subheader("Create a new project")
        project_name = st.text_input("Project name", placeholder="e.g. Marketing Assignment")
        password = st.text_input("Project password", type="password", placeholder="Choose a simple password")

        if st.button("Create Project", type="primary"):
            if project_name and password:
                project_id = create_project(project_name, password)
                st.session_state.current_project = project_id
                st.success(f"Project created! Your project code is: **{project_id}**")
                st.rerun()
            else:
                st.error("Please enter both project name and password")

    with tab2:
        st.subheader("Join an existing project")
        join_code = st.text_input("Project code", placeholder="e.g. demo2027")
        join_password = st.text_input("Password", type="password")

        if st.button("Join Project"):
            project = get_project(join_code)
            if project and project["password"] == join_password:
                st.session_state.current_project = join_code
                st.success("Joined successfully!")
                st.rerun()
            else:
                st.error("Incorrect code or password")

# ========== INSIDE A PROJECT ==========
else:
    project_id = st.session_state.current_project
    project = get_project(project_id)

    if not project:
        st.error("Project not found.")
        st.session_state.current_project = None
        st.rerun()

    # Header
    col1, col2 = st.columns([5, 1])
    with col1:
        st.subheader(f"📁 {project['name']}")
        st.caption(f"Project code: `{project_id}`  •  Share this code + password with your group")
    with col2:
        if st.button("Leave Project"):
            st.session_state.current_project = None
            st.rerun()

    st.divider()

    # ----- Members Section -----
    st.subheader("👥 Members")

    with st.form("add_member_form", clear_on_submit=True):
        new_member = st.text_input("Add member name", placeholder="e.g. Thabo")
        submitted = st.form_submit_button("Add Member")
        if submitted and new_member.strip():
            members = project.get("members") or []
            if new_member.strip() not in members:
                members.append(new_member.strip())
                update_project(project_id, members=members)
                st.success(f"Added {new_member.strip()}")
                st.rerun()
            else:
                st.warning("This member already exists")

    members = project.get("members") or []
    if members:
        st.write("**Current members:** " + " • ".join(members))
    else:
        st.info("No members yet. Add the people in your group above.")

    st.divider()

    # ----- Tasks Section -----
    st.subheader("✅ Tasks")

    with st.expander("➕ Add New Task", expanded=False):
        with st.form("add_task_form", clear_on_submit=True):
            task_title = st.text_input("Task title", placeholder="e.g. Design the homepage")
            assigned_to = st.selectbox("Assign to", options=["Unassigned"] + members)
            due_date = st.date_input("Due date", value=date.today())
            add_task = st.form_submit_button("Add Task", type="primary")

            if add_task and task_title.strip():
                tasks = project.get("tasks") or []
                new_task = {
                    "id": str(uuid.uuid4())[:8],
                    "title": task_title.strip(),
                    "assigned_to": assigned_to,
                    "due_date": str(due_date),
                    "status": "To Do"
                }
                tasks.append(new_task)
                update_project(project_id, tasks=tasks)
                st.success("Task added!")
                st.rerun()

    tasks = project.get("tasks") or []

    if not tasks:
        st.info("No tasks yet. Add your first task above.")
    else:
        status_order = {"To Do": 0, "In Progress": 1, "Done": 2}
        sorted_tasks = sorted(tasks, key=lambda x: status_order.get(x.get("status", "To Do"), 0))

        for task in sorted_tasks:
            with st.container(border=True):
                cols = st.columns([4, 2, 2, 2, 1])

                with cols[0]:
                    st.markdown(f"**{task['title']}**")
                with cols[1]:
                    st.caption(f"👤 {task.get('assigned_to', 'Unassigned')}")
                with cols[2]:
                    st.caption(f"📅 {task.get('due_date', '')}")

                with cols[3]:
                    current_status = task.get("status", "To Do")
                    new_status = st.selectbox(
                        "Status",
                        options=["To Do", "In Progress", "Done"],
                        index=["To Do", "In Progress", "Done"].index(current_status),
                        key=f"status_{task['id']}",
                        label_visibility="collapsed"
                    )
                    if new_status != current_status:
                        # Update this task's status
                        for t in tasks:
                            if t["id"] == task["id"]:
                                t["status"] = new_status
                                break