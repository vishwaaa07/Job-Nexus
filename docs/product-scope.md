# Product scope

JobNexus checks skills against job roles in any field.

## Pages

- JobNexus: a learner or an institute adds a resume or syllabus (or types skills), names one or more target roles, and sees met requirements, gaps, and study topics.
- District Planner: enter a district and roles to see which skills job postings there ask for.

## How requirements are found

- With a job-search key, the app fetches current postings for the role and place, and the model counts the skills they ask for.
- Without a key, the model lists the skills usually required, and the result is labelled as general knowledge.
- Results are saved for 7 days so free quotas last.

## AI boundary

The model suggests skills and each suggestion must quote a phrase from the document. It does not judge proficiency. Levels are entered by the person.
