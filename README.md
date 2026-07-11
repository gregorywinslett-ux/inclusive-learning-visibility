# Inclusive Learning Design: Minimum Useful Visibility

A very simple, meeting-friendly Streamlit prototype for selecting the smallest useful set of lightweight artefacts for an Inclusive Learning Design initiative.

The canvas is deliberately not a formal reporting system. Charlotte makes the first judgement about which project resources are worthwhile, the group rates usefulness and effort in a compact table, and a drag-and-drop calendar supports lightweight scheduling.

## Run locally

From this folder:

```bash
python3 -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local address, usually `http://localhost:8501`.

## What is included

- Three-screen flow with clear next buttons
- Editable, synthetic starter content
- A research-informed 20-resource shortlist covering direction, delivery, people and adoption, evaluation, quality and transition
- A single-column resource list with concise descriptions and right-aligned selection checkboxes
- A custom resource idea that carries Charlotte’s text into the next screen
- A compact table for Charlotte, Greg and stakeholder usefulness ratings, effort and time on task
- Optional activity prompts from the earlier IAC update
- A drag-and-drop calendar from the current month to December, with four week positions per month
- Proportional coloured bars where seven days equals one week position
- Optional snapping to the exact end of another activity, plus one-click sequential arrangement
- A compact preferred catch-up cadence and attendee selection for Charlotte
- Large-room styling, current-week highlighting, keyboard movement and a full-screen board control
- A CSV download generated from the dragged calendar positions

## Calendar model

The final screen converts time-on-task estimates into proportional bars. Seven days occupies one week position, equivalent to one quarter of a month. Resources can be dragged horizontally and placed within four weekly positions for each month.

The resource-bank coverage was checked against higher-education transformation, quality and evaluation guidance from Jisc, TEQSA and the Australian Department of Education, alongside public project-delivery guidance on benefits, organisational change and transition.
- Clipboard, Markdown and plain-text export
- Session persistence through `st.session_state`

## Use and privacy

The app stores entries only in the active Streamlit session. Refreshing or restarting the server may clear them. Download the final agreement if it needs to be retained.

Avoid entering sensitive personal, health, HR or student information. The included content is synthetic starter text and should be corrected by the people closest to the work.
