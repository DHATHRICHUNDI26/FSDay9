
from pathlib import Path
from ticket_manager import Task, Ticket, save_tickets, load_tickets


# Create a Task object
task = Task("Complete Python module")
task.mark_completed()

print("Task completed:", task.completed)


# Create Ticket objects
tickets = [
    Ticket(
        ticket_id=101,
        title="Login issue",
        description="Unable to log in to the application"
    ),
    Ticket(
        ticket_id=102,
        title="Payment issue",
        description="Payment transaction failed",
        status="in_progress"
    )
]


# Define the JSON file path
file_path = Path("tickets.json")


# Save tickets
save_tickets(tickets, file_path)
print("Tickets saved successfully")


# Load tickets
loaded_tickets = load_tickets(file_path)

for ticket in loaded_tickets:
    print(ticket)
