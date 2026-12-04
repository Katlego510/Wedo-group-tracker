import streamlit as st
import uuid
from datetime import date, timedelta

st.set_page_config(
    page_title="WeDo – Why we do?",
    page_icon="✅",
    layout="wide"
)

# ---------- Strong Header ----------
st.markdown("""
    <style>
        .main-title {
            font-size: 3.8rem !important;
            font-weight: 800 !important;
            text-align: center;
            margin-bottom: 0.2rem !important;
            color: white;
        }
        .sub-title {
            font-size: 1.3rem !important;
            text-align: center;
            color: #aaaaaa;
            margin-bottom: 1.5rem !important;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">WeDo</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Why we do? – Simple group project tracker for students</p>', unsafe_allow_html=True)

# Big full-width group image
st.image(
    "https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=1400&q=80",
    use_container_width=True
)

st.markdown("<br>", unsafe_allow_html=True)

# ---------- Initialize storage + Demo Project ----------
if "projects" not in st.session_state:
    st.session_state.projects = {}

    st.session_state.projects["demo2027"] = {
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

def create_project(name, password):
    project_id = str(uuid.uuid4())[:8]
    st.session_state.projects[project_id] = {
        "name": name,
        "password": password,
        "members": [],
        "tasks": []
    }
    return project_id

def get_project(project_id):
    return st.session_state.projects.get(project_id)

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

    col1, col2 = st.columns([5, 1])
    with col1:
        st.subheader(f"📁 {project['name']}")
        st.caption(f"Project code: `{project_id}`  •  Share this code + password with your group")
    with col2:
        if st.button("Leave Project"):
            st.session_state.current_project = None
            st.rerun()

    st.divider()

    # Members
    st.subheader("👥 Members")

    with st.form("add_member_form", clear_on_submit=True):
        new_member = st.text_input("Add member name", placeholder="e.g. Thabo")
        submitted = st.form_submit_button("Add Member")
        if submitted and new_member.strip():
            if new_member.strip() not in project["members"]:
                project["members"].append(new_member.strip())
                st.success(f"Added {new_member.strip()}")
                st.rerun()
            else:
                st.warning("This member already exists")

    if project["members"]:
        st.write("**Current members:** " + " • ".join(project["members"]))
    else:
        st.info("No members yet. Add the people in your group above.")

    st.divider()

    # Tasks
    st.subheader("✅ Tasks")

    with st.expander("➕ Add New Task", expanded=False):
        with st.form("add_task_form", clear_on_submit=True):
            task_title = st.text_input("Task title", placeholder="e.g. Design the homepage")
            assigned_to = st.selectbox("Assign to", options=["Unassigned"] + project["members"])
            due_date = st.date_input("Due date", value=date.today())
            add_task = st.form_submit_button("Add Task", type="primary")

            if add_task and task_title.strip():
                new_task = {
                    "id": str(uuid.uuid4())[:8],
                    "title": task_title.strip(),
                    "assigned_to": assigned_to,
                    "due_date": str(due_date),
                    "status": "To Do"
                }
                project["tasks"].append(new_task)
                st.success("Task added!")
                st.rerun()

    if not project["tasks"]:
        st.info("No tasks yet. Add your first task above.")
    else:
        status_order = {"To Do": 0, "In Progress": 1, "Done": 2}
        sorted_tasks = sorted(project["tasks"], key=lambda x: status_order.get(x["status"], 0))

        for task in sorted_tasks:
            with st.container(border=True):
                cols = st.columns([4, 2, 2, 2, 1])

                with cols[0]:
                    st.markdown(f"**{task['title']}**")
                with cols[1]:
                    st.caption(f"👤 {task['assigned_to']}")
                with cols[2]:
                    st.caption(f"📅 {task['due_date']}")

                with cols[3]:
                    new_status = st.selectbox(
                        "Status",
                        options=["To Do", "In Progress", "Done"],
                        index=["To Do", "In Progress", "Done"].index(task["status"]),
                        key=f"status_{task['id']}",
                        label_visibility="collapsed"
                    )
                    if new_status != task["status"]:
                        task["status"] = new_status
                        st.rerun()

                with cols[4]:
                    if st.button("🗑️", key=f"delete_{task['id']}", help="Delete task"):
                        project["tasks"] = [t for t in project["tasks"] if t["id"] != task["id"]]
                        st.rerun()

                status_color = {
                    "To Do": "🔴 To Do",
                    "In Progress": "🟡 In Progress",
                    "Done": "🟢 Done"
                }
                st.caption(status_color.get(task["status"], task["status"]))