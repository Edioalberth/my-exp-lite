---
name: cv-import-analysis
description: "Use when: analyzing imported CV text or mock extraction output and mapping it into the myExpLite collaborator CV model."
---

# CV Import Analysis

Extract and map imported CV content into these sections: profile, studies, certifications, courses, tools and technologies, languages, functional skills, personal skills, and professional experience.

Use the myExpLite UI model rather than binding directly to the raw `full-cv.json` shape. Normalize display quirks in mapper/service logic, mark ambiguous extracted fields for review, and preserve existing user-entered data unless the user explicitly confirms replacement.
