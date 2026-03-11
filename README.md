# Student Deadline Tracker

Student Deadline Tracker is a simple Streamlit app that helps students organize assignments, track deadlines, manage task status, and get an AI-generated study plan for what to work on next.

## Features

- Add new tasks with:
  - course name
  - course code
  - term
  - task title
  - due date
  - priority
  - status
- Save tasks in a local `tasks.json` file
- View all saved tasks
- Hide or show completed tasks
- Mark tasks as completed
- Edit existing tasks
- Delete tasks
- Automatically score tasks based on urgency and priority
- Generate an AI study plan with:
  - Do First
  - Do Next
  - If Time Left

## Technologies Used

- Python
- Streamlit
- JSON
- OpenAI API

## How It Works

The app stores tasks in a local JSON file called `tasks.json`.

It uses a scoring system to rank tasks:
- overdue tasks get the highest score
- tasks due today and tomorrow get higher priority
- high-priority tasks get extra points

Then the AI feature uses the top tasks to generate a short study plan.

## Installation

1. Clone this project or download the files.
2. Install the required packages:

```bash
pip install streamlit openai

