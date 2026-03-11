import streamlit as st
import json
import datetime
import uuid
import os
from openai import OpenAI
from streamlit.errors import StreamlitSecretNotFoundError

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
    except StreamlitSecretNotFoundError:
        api_key = None

client = OpenAI(api_key=api_key) if api_key else None

st.title("Student Deadline Tracker")

TASKS_FILE = "tasks.json"

# Load existing tasks from the JSON file when the app starts

def load_tasks():
    try: # Code you want to run
        with open(TASKS_FILE, "r") as f: # open the file in read mode
            tasks = json.load(f) # load the tasks from the file
        return tasks if isinstance(tasks, list) else [] # return the tasks if its a list
    except (FileNotFoundError, json.JSONDecodeError): # Code to handle the error
        return []

# Save tasks to the JSON file

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

# Save new tasks to the JSON file when the user clicks the "Save Task" button

tasks = load_tasks()
# Ensure every task has an ID (for older tasks saved before IDs existed)
updated = False
for task in tasks:
    if "id" not in task:
        task["id"] = str(uuid.uuid4())
        updated = True
if updated: 
    save_tasks(tasks)

course_name = st.text_input("Course Name", key="course_name")
course_code = st.text_input("Course Code", key="course_code")
term = st.text_input("Term", key="term")
title = st.text_input("Task Title", key="title")
due_date = st.date_input("Due Date", key="due_date")
priority = st.selectbox("Priority", ["Low", "Medium", "High"], key="priority")
status = st.selectbox("Status", ["Not Started", "In Progress", "Completed"], key="status")

save_button = st.button("Save Task")

if save_button:
    # validate required fields first
    if not course_name.strip() or not title.strip():
        st.error("Course Name and Task Title are required.")
        st.stop()
    else:  
    #create one task record
        task = {
            "id": str(uuid.uuid4()),
            "course_name": course_name,
            "course_code": course_code,
            "term": term,
            "title": title,
            "due_date": due_date.strftime("%Y-%m-%d"),
            "priority": priority,
            "status": status,
            "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
        }
        tasks.append(task)
        save_tasks(tasks)
        st.success("Task saved successfully!")

# Display tasks and allow actions (done / edit / delete)

st.subheader("Your Tasks")

show_completed = st.checkbox("Show Completed Tasks")

if show_completed == False:
    filtered_tasks = [task for task in tasks if task["status"] != "Completed"] 
else:
   filtered_tasks = tasks
   
if len(filtered_tasks) == 0:
    st.info("No tasks to show.")
else:
    for task in filtered_tasks:
        text_col, done_col, edit_col, delete_col = st.columns([5, 1, 1, 1])

        text_col.write(
            f"{task['course_name']} - {task['title']}"
            f" (Due: {task['due_date']}, Priority: {task['priority']}, Status: {task['status']})"
        )
        done_clicked = done_col.button("Mark as Done", key=f"done_{task['id']}")
        edit_clicked = edit_col.button("Edit Task", key=f"edit_{task['id']}")
        delete_clicked = delete_col.button("Delete Task", key=f"delete_{task['id']}")

        if done_clicked:
            task["status"] = "Completed"
            save_tasks(tasks)
            st.rerun()
        elif edit_clicked:
            st.session_state["edit_task_id"] = task["id"]
            st.rerun()
        elif delete_clicked:
            tasks = [t for t in tasks if t["id"] != task["id"]]
            save_tasks(tasks)
            st.rerun()
        
edit_task_id = st.session_state.get("edit_task_id")
if edit_task_id:
    selected_task = next((t for t in tasks if t["id"] == edit_task_id), None)
    if not selected_task:
        st.error("Task not found.")
        del st.session_state["edit_task_id"]
        st.stop()

    st.write("Editing Task:")
    edited_title = st.text_input("Task Title", value=selected_task["title"], key="edit_title")
    edited_due_date = st.date_input(
        "Due Date",
        value=datetime.datetime.strptime(selected_task["due_date"], "%Y-%m-%d").date(),
        key="edit_due_date",
    )
    edited_priority = st.selectbox(
        "Priority",
        ["Low", "Medium", "High"],
        index=["Low", "Medium", "High"].index(selected_task["priority"]),
        key="edit_priority",
    )
    edited_status = st.selectbox(
        "Status",
        ["Not Started", "In Progress", "Completed"],
        index=["Not Started", "In Progress", "Completed"].index(selected_task["status"]),
        key="edit_status",
    )
    cancel_button = st.button("Cancel", key="cancel_edit")
    if cancel_button:
        if "edit_task_id" in st.session_state:
            del st.session_state["edit_task_id"]
        st.rerun()

    update_button = st.button("Update Task", key="update_task")
    if update_button:
        selected_task["title"] = edited_title
        selected_task["due_date"] = edited_due_date.strftime("%Y-%m-%d")
        selected_task["priority"] = edited_priority
        selected_task["status"] = edited_status
        save_tasks(tasks)
        del st.session_state["edit_task_id"]
        st.rerun()

# AI “what to do now” assistant

st.title("AI Assistant: What to Do Now?")

def build_today_plan(tasks):
    scored_tasks = []


    for task in tasks:
        if task["status"] == "Completed":
            continue

        due_date = datetime.datetime.strptime(task["due_date"], "%Y-%m-%d").date()
        days_left = (due_date - datetime.date.today()).days

        score = 0
        if days_left < 0:
            score += 100
        elif days_left == 0:
            score += 80
        elif days_left == 1:
            score += 60
        elif days_left <= 3:
            score += 40

        if task["priority"] == "High":
            score += 20
        elif task["priority"] == "Medium":
            score += 10
        elif task["priority"] == "Low":
            score += 0

        scored_tasks.append((task, score, days_left))

    scored_tasks.sort(key=lambda x: x[1], reverse=True)
    return scored_tasks[:5]  # Return top 5 tasks

def urgency_labels(days_left):
    if days_left < 0:
        urgency = "Overdue"
    elif days_left == 0:
        urgency = "Due Today"
    elif days_left == 1:
        urgency = "Due Tomorrow"
    elif days_left <= 3:
        urgency = "Due Soon"
    else:
        urgency = "Not Urgent"
    return urgency

# Add real AI text generation

def generate_ai_today_text(top_tasks):
    task_lines = [
        f"- {t['course_name']} | {t['title']} | due {t['due_date']} | priority {t['priority']}"
        for t, score, days_left in top_tasks
    ]
    prompt = (
        "You are a study planning assistant. "
        "Use only these tasks. Return exactly these headings on separate lines: "
        "Do First:, Do Next:, If Time Left:. "
        "Under each heading, provide 1-3 short bullet points.\n\n"
        + "\n".join(task_lines)
    )

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )
    return response.output_text

def parse_ai_sections(ai_text):
    sections = {"do_first": [], "do_next": [], "if_time_left": []}
    current = None

    for raw_line in ai_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        normalized = (
            line.replace("*", "")
            .replace("🔥", "")
            .replace("⚡", "")
            .replace("🕒", "")
            .strip()
            .lower()
            .rstrip(":")
        )

        if normalized == "do first":
            current = "do_first"
            continue
        if normalized == "do next":
            current = "do_next"
            continue
        if normalized == "if time left":
            current = "if_time_left"
            continue

        if current:
            sections[current].append(line.lstrip("-• ").strip())

    return sections

def render_ai_sections(ai_text):
    sections = parse_ai_sections(ai_text)

    st.markdown("### 🔥 Do First")
    if sections["do_first"]:
        for item in sections["do_first"]:
            st.markdown(f"- {item}")
    else:
        st.markdown("- No immediate high-priority task.")

    st.markdown("### ⚡ Do Next")
    if sections["do_next"]:
        for item in sections["do_next"]:
            st.markdown(f"- {item}")
    else:
        st.markdown("- No additional tasks right now.")

    st.markdown("### 🕒 If Time Left")
    if sections["if_time_left"]:
        for item in sections["if_time_left"]:
            st.markdown(f"- {item}")
    else:
        st.markdown("- Use extra time for review or prep.")

if st.button("Generate Today's Plan for me"):
    top_tasks = build_today_plan(tasks)

    if not top_tasks:
        st.info("No tasks to focus on today!")
    else:
        if client is None:
            st.warning("API key missing. Showing rule-based plan.")
            # show your existing non-AI list
        else:
            try:
                ai_text = generate_ai_today_text(top_tasks)
                render_ai_sections(ai_text)
            except Exception as e:
                st.warning("AI unavailable. Showing rule-based plan.")
                st.caption(f"Error: {e}")
                # show your existing non-AI list






