# WinterShift

WinterShift is a weather-aware duty scheduling application built for AWS Winter Hacks 2026.

## Why we built this

During winter, security guards and other outdoor workers often have to work in cold and windy conditions. Even if everyone works the same number of hours, the actual working conditions can vary throughout the night.

For example, a guard working outside at 2 AM might experience colder conditions than someone working at 8 PM. Manual scheduling also becomes difficult when someone has to leave midway through a shift.

We wanted to build a system that considers these differences while assigning duties and makes it easier for supervisors to manage unexpected changes.

## How it works

The supervisor enters the names of the guards, duty locations, staffing requirements and shift timings.

The application fetches hourly weather data from Open-Meteo and calculates a workload score based on temperature and wind speed. Each location can also have a different workload multiplier depending on how exposed it is to outdoor conditions.

The scheduler assigns duties to guards with lower accumulated workloads while ensuring that no guard is assigned consecutive outdoor shifts.

If a guard becomes unavailable, the supervisor can regenerate the remaining schedule without changing completed duties.

## Features

- Dynamic guard and location registration
- Hourly weather forecast integration
- Workload-based duty allocation
- Emergency rescheduling
- Previous workload tracking
- Insufficient staff detection
- Workload comparison between guards
- Printable duty schedules

## Scheduling logic

We initially implemented the scheduling algorithm in Python using a Min Heap to efficiently select guards with the lowest accumulated workload.

For the web application, we implemented the scheduling logic in JavaScript by ranking eligible guards based on their current workload.

The weather score is calculated using the following formula:

```text
Score = 1 + 0.5 * max(0, 15 - temperature) + 0.1 * wind_speed

Final Score = Score * location_multiplier
```

The coefficients are configurable assumptions used for this prototype. They can be improved using real-world observations and feedback from workers.

To compare workload distribution, we use the difference between the highest and lowest accumulated workload.

```text
Workload Spread = Maximum Workload - Minimum Workload
```

Our objective is to keep this difference as small as possible while satisfying staffing requirements.

## Tech stack

| Technology | Purpose |
|------------|---------|
| Python | Weather scoring and scheduling prototype |
| HTML, CSS and JavaScript | Web interface and scheduling |
| AWS SAM CLI | Local serverless development |
| AWS Lambda | Weather scoring through a locally executed Lambda function |
| Docker | Lambda execution environment |
| Open-Meteo API | Weather forecast |
| LocalStorage | Saving approved workload records |

## AWS integration

We used AWS SAM CLI along with Docker to run and test our Lambda function locally.

The application uses two API endpoints:

- `GET /` serves the web application.
- `POST /scores` processes weather data and returns hourly workload scores.

The serverless configuration is defined in `template.yaml`.

## Running the project

Make sure Docker Desktop and AWS SAM CLI are installed.

Clone the repository:

```bash
git clone https://github.com/Sahil-799/Winter_Challenge.git
```

Navigate to the application directory:

```bash
cd Winter_Challenge/WinterShift_Submission/wintershift-sam
```

Start Docker Desktop and run:

```bash
sam local start-api --template template.yaml --region ap-south-1
```

Open the following URL in your browser:

http://127.0.0.1:3000

## Example scenario

Consider a campus with six security guards and two outdoor duty locations, the main gate and the parking area.

The supervisor generates an eight-hour duty schedule starting at 10 PM. After three hours, one of the guards becomes unavailable.

The supervisor can mark that guard as unavailable and regenerate the remaining five hours of duty. The application preserves the first three hours and redistributes the remaining assignments among eligible guards.

If there are not enough guards to maintain coverage, the application displays a staffing shortage.

## Future improvements

- Store workload history using DynamoDB.
- Deploy the application on AWS.
- Add authentication for supervisors.
- Support configurable duty intervals and rest periods.
- Improve the scheduling algorithm for larger workforces.

## Team

IIT Ropar

Built during AWS Winter Hacks 2026.

## Acknowledgements

Weather data is provided by [Open-Meteo](https://open-meteo.com/)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We used ChatGPT during development to help us understand AWS services,
implement parts of the code, debug errors, test the application and
prepare documentation.
