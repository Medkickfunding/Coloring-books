# Routines for the book chain

Four routines, each in its own session. Each prompt is in factory/agents/:

- Book planner: Sun, Tue, Thu at 4 PM New York -> agents/1_planner.md
- Book checker: Mon to Sat at 1 PM New York -> agents/2_checker.md
- Book reviewer (and Saver): Mon to Sat at 3 PM New York -> agents/3_reviewer.md
- Book sales and daily numbers: every day at 7 PM New York -> agents/4_sales.md

No upload agent: Sadik uploads each ready book to KDP by hand with factory/KDP_UPLOAD.md, then tells the chat
"uploaded [title]", and the channel runs `python3 factory/factory.py uploaded KEY`.

All of them post in the book-ai-projects chat, never by email.
