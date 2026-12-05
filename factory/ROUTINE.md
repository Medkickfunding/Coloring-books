# Routines for the book chain

The old Monday and Thursday routine is replaced by three routines and one approval step.
Each prompt is in factory/agents/:

- Book planner: Sun, Tue, Thu at 4 PM New York -> agents/1_planner.md
- Book checker: Mon to Sat at 1 PM New York -> agents/2_checker.md
- Book sales: every day at 7 PM New York -> agents/4_sales.md
- Uploader: no schedule. Started when Sadik approves a book -> agents/3_uploader.md

All of them post in the book-ai-projects chat, never by email.
