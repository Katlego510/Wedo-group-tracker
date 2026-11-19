import streamlit as st
import uuid
from datetime import date

st.set_page_config(
    page_title="WeDo – Why we do?",
    page_icon="✅",
    layout="wide"
)

st.title("WeDo")
st.caption("Why we do? – Simple group project tracker")

# Initialize storage
if "projects" not in st.session_state:
    st.session_state.projects = {}

# ---------------- Helper functions ----------------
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

# ---------------- Main App ----------------
if "current_project" not in st.session_state:
    st.session_state.current_project = None

# ========== NOT INSIDE A PROJECT ==========
if st.session_state.current_project is None:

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
        join_code = st.text_input("Project code")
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

    # ----- Tasks Section -----
    st.subheader("✅ Tasks")

    # Add new task
    with st.expander("➕ Add New Task", expanded=True):
        with st.form("add_task_form", clear_on_submit=True):
            task_title = st.text_input("Task title", placeholder="e.g. Design the homepage")
            assigned_to = st.selectbox(
                "Assign to",
                options=["Unassigned"] + project["members"]
            )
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

    # Display tasks
    if not project["tasks"]:
        st.info("No tasks yet. Add your first task above.")
    else:
        # Sort tasks: To Do → In Progress → Done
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
                    status_color = {
                        "To Do": "🔴",
                        "In Progress": "🟡",
                        "Done": "🟢"
                    }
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

                # Small status indicator under the title
                st.caption(f"{status_color.get(task['status'], '')} {task['status']}")