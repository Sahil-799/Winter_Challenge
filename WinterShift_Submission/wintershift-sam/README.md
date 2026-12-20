# WinterShift | Weather-aware night duty planner
A supervisor must cover outdoor posts while sharing cold hours fairly. If a guard leaves mid-shift, WinterShift locks completed slots and revises the rest. The example is a simulated Ropar campus scenario.

## Run the submission
Install Docker Desktop (Linux containers) and AWS SAM CLI. Start Docker. In the folder containing template.yaml run:

    sam local start-api --template template.yaml --region ap-south-1

Open http://127.0.0.1:3000 in that computer's browser. The first run downloads the Lambda image. Keep the terminal open. No cloud deployment or database is required. Use fictional guard IDs.

## How it works
- AWS SAM CLI emulates API Gateway and Python 3.12 Lambda locally. GET / returns the dashboard. POST /scores receives hourly readings and returns numeric weights. Inspect the terminal during Generate roster.
- Sample mode uses eight illustrative readings, repeated for longer shifts. Today's forecast fetches Open-Meteo data near Ropar directly in the browser.
- Python computes 1 + 0.5 × max(0,15 − temperature in °C) + 0.1 × wind speed in km/h. The browser applies each location's multiplier.
- JavaScript ranks eligible guards by accumulated points each hour and assigns higher-weight posts first. Previous-hour guards cannot serve again immediately. Spread is the maximum minus minimum total. This greedy rule does not guarantee an optimal spread.
- Approval saves workload totals and occupied hours in browser localStorage. Sample hours use separate identifiers. No cross-device sync, identity management or cross-shift rest enforcement. These illustrative scores are not medical or workplace safety limits.

## Reproduce the demo
Use a fresh browser profile. Generate with defaults. Expect 16 assignments. Lock three hours and remove Rahul. Compare the first three rows and check the five future rows. Repeat with two more distinct departures to trigger a shortage. Reset absences before approval. Regenerating and approving the same hours should trigger the overlap warning.

## Credits
Weather data by Open-Meteo (https://open-meteo.com/, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/), transformed to workload points. Built with AWS SAM CLI and Docker. ChatGPT assisted with design, code generation, testing, debugging and documentation.
