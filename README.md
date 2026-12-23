# MatchIQ

**Football analytics and match prediction** · Python 3.12 · Streamlit · pandas · Plotly

MatchIQ compares two clubs from the same league and estimates the probability of a home win, draw or away win. You can trace each prediction back to the matches behind it, then change the sample to see how much recent form and venue affect the result.

![MatchIQ dashboard showing Athletic Club and FC Barcelona, their recent form, match probabilities and latest results](matchiq-overview.webp)

*Athletic Club vs FC Barcelona · La Liga · Five matches per club, all venues*

[Run locally](#run-locally) · [Data sources](#data-sources) · [How predictions work](#how-predictions-work)

## Explore a match

Select a league, choose **League Results** or **Demo**, pick two clubs and click **Analyze Match**.

| Tab | What you can explore |
| --- | --- |
| Overview | Match probabilities, win rates and recent scores from each club’s perspective |
| Statistics | Wins, draws, losses and a chart comparing goals scored and conceded |
| Predictions | Three most likely scores, a score probability heatmap, clean sheets, both teams scoring and goal totals above or below 2.5 and 3.5 |
| Standings | A league table calculated from completed matches, with both clubs highlighted and a CSV download |
| Head-to-head | Previous meetings between the clubs in the selected league season |

**Try a comparison.** Start with five matches at all venues. Switch to ten matches and run the analysis again. Then enable **Use home / away form** to include only home games for the host and away games for the visitor. The form badges always show the latest five results, oldest first.

## Run locally

Download and extract the repository ZIP, or clone it with Git.

```bash
git clone https://github.com/boraag/MatchIQ.git
cd MatchIQ
```

Open a terminal in the folder containing `app.py` and `requirements.txt`. Keep `stadium.png` beside `app.py`.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### macOS or Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually [localhost:8501](http://localhost:8501). Select **Demo** to try five fictional results per club without an API token. Standings and head-to-head records require league results.

## Data sources

| Leagues | Primary source |
| --- | --- |
| Premier League, La Liga, Serie A, Bundesliga and Ligue 1 | [Football-Data.org](https://www.football-data.org/) |
| Turkish Süper Lig | [OpenFootball](https://github.com/openfootball/football.json) |

Football data provided by the [Football-Data.org API](https://www.football-data.org/). MatchIQ also tries OpenFootball when the API is unavailable. Successful downloads are saved by league and season in `match_cache/`. If both online sources fail, the app looks for a saved copy. Check **Latest Match** to see how recent the results are.

### Configure the API

1. [Register for a Football-Data.org token](https://www.football-data.org/client/register).
2. Create a file named `.env` next to `app.py` and replace the placeholder below with your own token.
3. Restart Streamlit and select **League Results**.

```dotenv
FOOTBALL_DATA_TOKEN=your_token_here
```

Keep `.env` private and out of version control. Season coverage and crest availability vary by provider. If either team has too few results, choose five matches, disable the venue filter or select another season.

## How predictions work

MatchIQ estimates each team’s scoring rate by averaging its goals scored per game with its opponent’s goals conceded per game. The screenshot above gives a worked example.

| Club | Goals scored per game | Opponent conceded per game | Estimated goals |
| --- | ---: | ---: | ---: |
| Athletic Club | 2.60 | 0.60 | **1.60** |
| FC Barcelona | 4.00 | 1.20 | **2.60** |

The model treats the two goal counts as independent Poisson variables. It multiplies their probabilities for every score from 0–0 to 15–15, then normalizes the 256 results. Adding the probabilities of all scores where the away club scores more gives Barcelona a **59.2%** chance of winning in this example. The single most likely score, **1–2**, has an **8.11%** probability.

The heatmap shows zero to six goals per team. The outcome totals also include higher scores within the model’s range. Displayed percentages may differ slightly from 100% due to rounding.

### Limitations

- A short run of matches can skew the estimates. The model uses past scores and does not measure shot quality, injuries or expected lineups.
- The venue filter changes which games enter the sample. It adds no fixed home advantage.
- Standings use points, goal difference, goals scored and club name. League-specific tie-breaks and point deductions can change the official order.

## Project files

| File | Responsibility |
| --- | --- |
| `app.py` | Streamlit interface, match filters, visualizations and standings |
| `football_data.py` | API requests, OpenFootball downloads and local results cache |
| `team_stats.py` | Form, goal averages, win rates and demo data |
| `prediction.py` | Poisson probabilities, match outcomes and score ranking |
| `stadium.png` | Match banner background |
| `requirements.txt` | Python dependencies |
