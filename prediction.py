import streamlit as st
from math import exp, factorial


# POISSON PROBABILITY FUNCTION
def poisson_probability(goals, expected_goals):

    return (
        exp(-expected_goals)
        * expected_goals ** goals
        / factorial(goals)
    )


# MATCH PREDICTION FUNCTION
def predict_match(home_stats, away_stats):

    # Calculate expected goals
    home_expected = (
        home_stats["avg_scored"]
        + away_stats["avg_conceded"]
    ) / 2

    away_expected = (
        away_stats["avg_scored"]
        + home_stats["avg_conceded"]
    ) / 2

    home_win = 0
    draw = 0
    away_win = 0

    scores = []

    # Calculate possible score probabilities
    for home_goals in range(16):

        for away_goals in range(16):

            home_probability = poisson_probability(
                home_goals,
                home_expected
            )

            away_probability = poisson_probability(
                away_goals,
                away_expected
            )

            probability = (
                home_probability * away_probability
            )

            scores.append(
                (home_goals, away_goals, probability)
            )

            if home_goals > away_goals:
                home_win += probability

            elif home_goals == away_goals:
                draw += probability

            else:
                away_win += probability

    # Normalize probabilities
    total = home_win + draw + away_win

    home_win = (home_win / total) * 100
    draw = (draw / total) * 100
    away_win = (away_win / total) * 100

    # Sort scores by probability
    scores.sort(
        key=lambda score: score[2],
        reverse=True
    )

    top_scores = [
        (h, a, p / total)
        for h, a, p in scores[:3]
    ]

    return {
        "home_win": home_win,
        "draw": draw,
        "away_win": away_win,
        "home_expected": home_expected,
        "away_expected": away_expected,
        "top_scores": top_scores
    }


# DISPLAY PREDICTION RESULTS
def show_prediction(
    home_team,
    away_team,
    home_stats,
    away_stats
):

    prediction = predict_match(
        home_stats,
        away_stats
    )

    st.divider()

    st.header("🎯 Match Prediction")

    st.caption("Poisson Probability Model")

    # MATCH OUTCOME PROBABILITIES
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            f"{home_team} Win",
            f"{prediction['home_win']:.1f}%"
        )

        st.progress(
            prediction["home_win"] / 100
        )

    with col2:
        st.metric(
            "Draw",
            f"{prediction['draw']:.1f}%"
        )

        st.progress(
            prediction["draw"] / 100
        )

    with col3:
        st.metric(
            f"{away_team} Win",
            f"{prediction['away_win']:.1f}%"
        )

        st.progress(
            prediction["away_win"] / 100
        )

    st.divider()

    # EXPECTED GOALS
    st.subheader("⚽ Expected Goals")

    left, right = st.columns(2)

    with left:
        st.metric(
            home_team,
            f"{prediction['home_expected']:.2f}"
        )

    with right:
        st.metric(
            away_team,
            f"{prediction['away_expected']:.2f}"
        )

    st.divider()

    # MOST LIKELY SCORES
    st.subheader("🏆 Most Likely Scores")

    score_columns = st.columns(3)

    for index, score in enumerate(
        prediction["top_scores"]
    ):

        home_goals, away_goals, probability = score

        with score_columns[index]:

            st.metric(
                f"Prediction #{index + 1}",
                f"{home_goals} - {away_goals}"
            )

            st.write(
                f"Probability: {probability * 100:.2f}%"
            )

    st.divider()

    # MODEL INFORMATION
    with st.expander("How does our model work?"):

        st.write(
            "MatchIQ uses the Poisson distribution "
            "to calculate football match probabilities."
        )

        st.write(
            "Expected goals are calculated using "
            "each team's scoring and conceding averages."
        )

        st.write(
            "The model calculates 256 possible "
            "score combinations from 0 to 15 goals "
            "for each team."
        )

        st.write(
            "These predictions are based on historical "
            "or demo match data and do not guarantee results."
        )
        