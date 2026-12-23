import streamlit as st
import pandas as pd
import requests
import os

from dotenv import load_dotenv
from pathlib import Path


# LOAD API TOKEN
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

API_TOKEN = os.getenv("FOOTBALL_DATA_TOKEN")


# LEAGUE CODES
LEAGUES = {
    "Turkish Super Lig": {
        "api": None,
        "github": "tr"
    },
    "Premier League": {
        "api": "PL",
        "github": "en"
    },
    "La Liga": {
        "api": "PD",
        "github": "es"
    },
    "Serie A": {
        "api": "SA",
        "github": "it"
    },
    "Bundesliga": {
        "api": "BL1",
        "github": "de"
    },
    "Ligue 1": {
        "api": "FL1",
        "github": "fr"
    }
}


# LOCAL CACHE
CACHE_DIR = BASE_DIR / "match_cache"


# FOOTBALL-DATA.ORG API
@st.cache_data(ttl=1800)
def get_api_matches(code, season, _token):

    url = (
        "https://api.football-data.org/v4/"
        f"competitions/{code}/matches"
    )

    headers = {
        "X-Auth-Token": _token
    }

    params = {
        "season": season[:4],
        "status": "FINISHED"
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=15,
        allow_redirects=False
    )

    response.raise_for_status()

    data = response.json()

    matches = []

    for match in data["matches"]:

        home_goals = match["score"]["fullTime"]["home"]
        away_goals = match["score"]["fullTime"]["away"]

        if home_goals is None or away_goals is None:
            continue

        matches.append({
            "Date": match["utcDate"][:10],
            "HomeTeam": match["homeTeam"]["name"],
            "AwayTeam": match["awayTeam"]["name"],
            "FTHG": home_goals,
            "FTAG": away_goals
        })

    if not matches:
        raise ValueError("No completed matches found.")

    df = pd.DataFrame(matches)

    df["Date"] = pd.to_datetime(df["Date"])

    return df.sort_values("Date")


# GITHUB OPENFOOTBALL
@st.cache_data(ttl=3600)
def get_github_matches(country, season):

    season_folder = season.replace("/", "-")

    url = (
        "https://raw.githubusercontent.com/"
        "openfootball/football.json/master/"
        f"{season_folder}/{country}.1.json"
    )

    response = requests.get(
        url,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    matches = []

    for match in data["matches"]:

        if not isinstance(match, dict):
            continue

        score = match.get("score")

        if isinstance(score, dict):
            score = score.get("ft")

        if not isinstance(score, list):
            continue

        if len(score) != 2:
            continue

        if not all(
            type(g) is int and g >= 0
            for g in score
        ):
            continue
        

        

        matches.append({
            "Date": match["date"],
            "HomeTeam": match["team1"],
            "AwayTeam": match["team2"],
            "FTHG": score[0],
            "FTAG": score[1]
        })

    if not matches:
        raise ValueError("No completed matches found.")

    df = pd.DataFrame(matches)

    df["Date"] = pd.to_datetime(df["Date"])

    return df.sort_values("Date")


# LAST FIVE MATCHES
def last_five(df, team):

    team_matches = df[
        (df["HomeTeam"] == team) |
        (df["AwayTeam"] == team)
    ].sort_values("Date").tail(5)

    results = []

    for _, match in team_matches.iterrows():

        if match["HomeTeam"] == team:

            scored = int(match["FTHG"])
            conceded = int(match["FTAG"])

        else:

            scored = int(match["FTAG"])
            conceded = int(match["FTHG"])

        results.append((scored, conceded))

    return results


# DATA SOURCE SELECTION
def choose_data(league, demo_teams):

    mode = st.radio(
        "Data Source",
        ["League Results", "Demo"],
        horizontal=True
    )

    if mode == "Demo":

        st.warning(
            "Demo Mode - Fictional match data"
        )

        return demo_teams, None

    # SEASON SELECTION
    if league == "Turkish Super Lig":
        seasons = ["2025/26", "2026/27"]
    else:
        seasons = ["2026/27", "2025/26"]

    season = st.selectbox(
        "Select Season",
        seasons
    )

    api_code = LEAGUES[league]["api"]
    country = LEAGUES[league]["github"]

    cache_file = CACHE_DIR / (
        f"{country}_{season.replace('/', '-')}.csv"
    )

    df = None
    source = None

    # REFRESH BUTTON
    if st.button("🔄 Refresh Results"):

        get_api_matches.clear()
        get_github_matches.clear()

    # TRY API FIRST
    if api_code is not None:

        if API_TOKEN:

            try:

                with st.spinner(
                    "Loading Football-data.org API..."
                ):

                    df = get_api_matches(
                        api_code,
                        season,
                        API_TOKEN
                    )

                    source = "Football-data.org API"

            except requests.HTTPError as error:

                status = error.response.status_code

                st.warning(
                    f"API Error {status}. "
                    "Trying GitHub..."
                )

            except (
                requests.RequestException,
                ValueError,
                KeyError,
                TypeError
            ):

                st.warning(
                    "API unavailable. Trying GitHub..."
                )

        else:

            st.warning(
                "API token not found. Check your .env file."
            )

    # TRY GITHUB
    if df is None:

        try:

            with st.spinner(
                "Loading OpenFootball data..."
            ):

                df = get_github_matches(
                    country,
                    season
                )

                source = "GitHub OpenFootball"

        except (
            requests.RequestException,
            ValueError,
            KeyError,
            TypeError
        ):

            st.warning(
                "GitHub data unavailable. "
                "Checking saved results..."
            )

    # SAVE SUCCESSFUL DOWNLOAD
    if df is not None:

        try:

            CACHE_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            df.to_csv(
                cache_file,
                index=False
            )

        except OSError:

            st.warning(
                "Could not save offline copy."
            )

    # LOAD OFFLINE DATA
    elif cache_file.exists():

        try:

            df = pd.read_csv(
                cache_file,
                parse_dates=["Date"]
            )

            source = "Offline Saved Data"

            st.warning(
                "Using previously downloaded results."
            )

        except (OSError, ValueError):

            df = None

    # NO DATA AVAILABLE
    if df is None or df.empty:

        st.error(
            "Could not load match data. "
            "Try another season or select Demo."
        )

        st.stop()

    # CREATE TEAM LIST
    teams = sorted(
        set(df["HomeTeam"]) |
        set(df["AwayTeam"])
    )

    if len(teams) < 2:

        st.error("Not enough teams available.")
        st.stop()

    # DATA INFORMATION
    latest_date = df["Date"].max()

    st.success(
        f"Data loaded successfully | {source}"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Total Matches",
            len(df)
        )

    with col2:

        st.metric(
            "Total Teams",
            len(teams)
        )

    with col3:

        st.metric(
            "Latest Match",
            latest_date.strftime("%d/%m/%Y")
        )

    st.caption(
        "Data sources: Football-Data.org and OpenFootball"
    )

    return teams, df