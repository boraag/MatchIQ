"""MatchIQ 0.8 — keep stadium.png beside app.py in your MatchIQ folder."""
from html import escape
import re
import base64

import pandas as pd
import requests
import streamlit as st
import plotly.graph_objects as go

from football_data import choose_data, API_TOKEN
from math import exp, factorial
from team_stats import calculate_statistics
from prediction import predict_match

st.set_page_config(page_title="MatchIQ • Match centre", page_icon="⚽",
                   layout="wide", initial_sidebar_state="expanded")

# Settings and demo names from v0.5
LEAGUES = {
    "Turkish Super Lig": ["Beşiktaş", "Fenerbahçe", "Galatasaray", "Trabzonspor", "Başakşehir"],
    "Premier League": ["Arsenal", "Chelsea", "Liverpool", "Manchester City", "Manchester United"],
    "La Liga": ["Real Madrid", "Barcelona", "Atletico Madrid", "Sevilla"],
    "Serie A": ["Inter", "AC Milan", "Juventus", "Napoli", "Roma"],
    "Bundesliga": ["Bayern Munich", "Borussia Dortmund", "Bayer Leverkusen", "RB Leipzig"],
    "Ligue 1": ["Paris Saint-Germain", "Marseille", "Lyon", "Monaco"]
}
CODES = {"Premier League":"PL", "La Liga":"PD", "Serie A":"SA", "Bundesliga":"BL1", "Ligue 1":"FL1"}
LIME, BLUE, GREY = "#baff45", "#65baff", "#94a4bd"


def html(content):
    st.markdown(content, unsafe_allow_html=True)


html("""<style>
.stApp, [data-testid="stHeader"]{background:#080f1c;color:#f4f8ff}
[data-testid="stSidebar"]{background:#0e1828;border-right:1px solid #203047}
[data-testid="stSidebarContent"]{background:#0e1828}
[data-testid="stSidebarUserContent"]{padding:3.6rem 1.15rem 2rem}
[data-testid="stMainBlockContainer"]{max-width:1390px;padding:4.2rem 3.2vw 3rem}
[data-testid="stVerticalBlock"]{gap:.85rem}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.64rem}
.stApp :is(h1,h2,h3,p,label,[data-testid="stMetricValue"]){color:#ecf2fa}
.stApp [data-testid="stCaptionContainer"] p{color:#a6b6cc;font-size:.79rem}
.stApp [data-baseweb="select"]>div{background:#152238;color:white;border:1px solid #2b3c55;border-radius:10px}
.stApp [data-baseweb="select"] svg{fill:#baccdf}
.stApp [data-testid="stButton"] button{background:#192941;color:white;border:1px solid #334661;border-radius:9px}
.stApp [data-testid="stButton"] button[kind="primary"]{background:#baff45;border:0;width:100%}
.stApp button[kind="primary"] p{color:#0a1a0d;font-weight:800}
.stApp [data-testid="stSidebar"] [data-testid="stMetricValue"]{font-size:1.04rem}
.stApp [data-testid="stSidebar"] [data-testid="stMetricLabel"] p{font-size:.70rem;color:#a6b5c8}
.stApp [data-testid="stSidebar"] [data-testid="stHorizontalBlock"]{gap:.25rem}
.stApp [data-testid="stAlert"] p{font-size:.83rem}
.stApp [data-baseweb="tab-list"]{gap:1.65rem;overflow:auto}
.stApp [data-baseweb="tab"] p{font-size:.92rem;font-weight:600;color:#9daec5}
.stApp [data-baseweb="tab"][aria-selected="true"] p{color:#baff45}
.stApp [data-baseweb="tab-highlight"]{background:#baff45}
.stApp [data-baseweb="tab-border"]{background:#233248}
.stApp [data-baseweb="tab-panel"]{padding-top:1rem}
.brand{font:bold italic 30px Arial;letter-spacing:-1.6px;color:white;margin-bottom:14px}
.brand b,.hi{color:#baff45}
.brand i{display:inline-block;background:#baff45;transform:skew(-20deg);width:6px;height:20px;margin:0 12px 0 6px;box-shadow:-9px 0 #baff45}
.tiny{font:700 11px Arial;letter-spacing:1.45px;text-transform:uppercase;color:#9cabbe}
.headline{display:flex;justify-content:space-between;align-items:center;gap:12px}
.headline strong{font:800 clamp(24px,3vw,34px) Arial;letter-spacing:-1.2px;color:white}
.pill{padding:7px 12px;border:1px solid #384e35;background:#1a3025;color:#c3ff71;border-radius:99px;font:700 11px Arial;letter-spacing:.7px}
.pitch{overflow:hidden;position:relative;border-radius:18px;border:1px solid #304464;
background:radial-gradient(ellipse at 12% 130%,#244638,transparent 58%),radial-gradient(ellipse at 93% 120%,#183f62,transparent 58%),repeating-linear-gradient(116deg,#ffffff03 0 34px,transparent 34px 68px),#121e31;
display:grid;grid-template-columns:1fr 15% 1fr;align-items:center;text-align:center;padding:22px 6px}
.pitch:before{content:'';position:absolute;inset:0 auto 0 50%;border-left:1px solid #ffffff15}
.mid,.team{position:relative;min-width:0}
.mid b{display:grid;place-items:center;width:clamp(44px,7vw,94px);aspect-ratio:1;border:1px solid #ffffff22;border-radius:50%;margin:auto;background:#111f32;font:bold italic 24px Arial;color:#e4edf9}
.team strong{display:block;color:white;font:800 clamp(17px,2vw,28px) Arial;letter-spacing:-.5px;margin:6px 0 9px;overflow-wrap:anywhere}
.badge{display:grid;place-items:center;margin:8px auto;width:62px;height:67px;font:900 italic 19px Arial;color:#0a1726;clip-path:polygon(50% 0,97% 13%,90% 72%,50% 100%,10% 72%,3% 13%)}
.crest{height:67px;width:70px;object-fit:contain;display:block;margin:8px auto}
.formrow{display:flex;justify-content:center;gap:4px}
.formrow span{border-radius:5px;width:23px;font:700 11px/22px Arial}
.W{background:#175041;color:#74f1b3}.D{background:#3a4659;color:#dde6f3}.L{background:#562c3e;color:#ffa5b4}
.panel{padding:19px 21px;background:#111d30;border:1px solid #23344c;border-radius:15px;color:white}
.panel h4{margin:0 0 16px;padding:0;font:700 17px Arial;color:white}
.thirds{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.value{font:bold clamp(20px,2.4vw,31px) Arial;letter-spacing:-.7px;margin-top:5px}
.bar{display:flex;height:10px;border-radius:8px;overflow:hidden;gap:3px;margin:14px 0 0}
.note{color:#a2b3cc;font:13px/1.5 Arial;margin-top:12px}
.line{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:9px 0;font:14px Arial;border-bottom:1px solid #24344b}
.line:last-child{border:0}.line small{color:#a9bad3;font-size:13px}
.line strong{color:white;white-space:nowrap}.line span{flex:1;overflow-wrap:anywhere}
@media(max-width:680px){.panel{padding:14px}.tiny{font-size:9px;letter-spacing:.65px}.formrow span{width:18px}.formrow{gap:2px}.mid b{font-size:16px}.headline strong{font-size:21px}.pill{font-size:9px}.stApp [data-baseweb="tab-list"]{gap:1rem}}
.headline{margin-bottom:14px}.pitch{margin-bottom:10px}.brand{margin-top:-26px}.brand+.tiny{margin-bottom:10px}
.stApp [data-testid="stSelectbox"] input{color:white}.stApp [data-testid="stSelectbox"] [role="combobox"]{color:white}
.stApp [data-testid="stSidebar"] [data-testid="stMetricValue"]{font-size:.82rem}.stApp [data-testid="stSidebar"] [data-testid="stMetricLabel"] p{font-size:.65rem}

.stApp [role="tab"][aria-selected="true"] {border-bottom:3px solid #baff45!important;box-shadow:none!important}
.stApp [role="tab"][aria-selected="true"] p{color:#baff45!important}
.stApp [role="tab"]:focus-visible{outline:2px solid #baff45!important}
.stApp [data-baseweb="tab-highlight"],.stApp [data-testid="stTabs"] [role="tablist"]>div:not(:has(button)){background-color:transparent!important}
.crest{height:74px;width:78px}.formrow{flex-wrap:wrap}
.panel{margin-bottom:10px}
.stApp [data-testid="stCaptionContainer"] p{color:#c0cde0}
.grid7{display:grid;grid-template-columns:20px repeat(7,minmax(0,1fr));gap:4px;align-items:center;text-align:center}
.grid7 div{font:bold clamp(10px,1vw,15px) Arial;padding:12px 0;border-radius:6px}
.grid7 b{font:700 12px Arial;color:#acbdd6}
.matrix{overflow:auto}.matrix .grid7{min-width:345px}
.scorechip{border:1px solid #324461;border-radius:11px;background:#172941;padding:10px;text-align:center}
.scorechip:first-child{border-color:#baff45;background:#22382b}
.scorechip b{font:800 23px Arial;display:block;margin:4px 0}
.scorechip small{color:#c5d5ea}
.fill{margin:5px 0 11px;height:5px;background:#2c3c55;border-radius:4px;overflow:hidden}
.fill div{height:100%}.meter{display:flex;justify-content:space-between;font:14px Arial;gap:8px}
.ranking{overflow:auto;max-height:520px}
.ranking table{width:100%;font-size:14px;border-collapse:collapse;white-space:nowrap;color:#c5d6e8}
.ranking td,.ranking th{padding:10px;border:none;border-bottom:1px solid #273951;text-align:right}
.ranking th{position:sticky;top:0;background:#1a2a42;color:white}
.ranking td:nth-child(2),.ranking th:nth-child(2){text-align:left}
.ranking td:last-child{font-weight:bold}
@media(max-width:750px){.formrow span{width:16px}.formrow{max-width:100px;margin:auto}.panel{padding:12px}.scorechip{padding:6px}}
</style>""")


# Optional badges. Only the API host receives the token.
@st.cache_data(ttl=86400, show_spinner=False)
def crest_urls(code, year, _token):
    response = requests.get(
        f"https://api.football-data.org/v4/competitions/{code}/teams",
        params={"season": year}, headers={"X-Auth-Token": _token},
        timeout=4, allow_redirects=False)
    response.raise_for_status()
    return {t["name"]: t.get("crest") for t in response.json()["teams"]}


@st.cache_data(ttl=86400, show_spinner=False)
def crest_image(url):
    if not re.fullmatch(r"https://crests\.football-data\.org/[\w.-]+", url or ""):
        return ""
    r = requests.get(url, timeout=3, allow_redirects=False)
    if r.status_code != 200 or len(r.content) > 800000:
        return ""
    mime = r.headers.get("Content-Type","").split(";")[0]
    if mime not in ("image/png", "image/jpeg", "image/webp", "image/svg+xml"):
        return ""
    return f"data:{mime};base64," + base64.b64encode(r.content).decode()


def badge(name, color, urls):
    try:
        src = crest_image(urls.get(name))
        if src:
            return f'<img class="crest" alt="" src="{src}">'
    except requests.RequestException:
        pass
    words = [w for w in name.split() if w not in ("FC","AFC","SK","CF","SC")]
    short = "".join(w[0] for w in words[:3]) if len(words)>1 else (words or [name])[0][:3]
    short = {"Beşiktaş":"BJK","Fenerbahçe":"FB","Galatasaray":"GS"}.get(name,short.upper())
    return f'<div class="badge" style="background:{color}">{escape(short)}</div>'


def team_card(name, stats, side, color, urls):
    form = "".join(f'<span class="{x}">{x}</span>' for x in stats["form"][-5:])
    return (f'<div class="team"><div class="tiny" style="color:{color}">{side}</div>'
            + badge(name,color,urls) + f'<strong>{escape(name)}</strong><div class="formrow">{form}</div></div>')


def standings(df):
    # Each match contributes one row per team.
    rows = []
    for m in df.itertuples():
        for team, gf, ga in [(m.HomeTeam,m.FTHG,m.FTAG),(m.AwayTeam,m.FTAG,m.FTHG)]:
            rows.append([team,1,int(gf>ga),int(gf==ga),int(gf<ga),int(gf),int(ga)])
    table = pd.DataFrame(rows,columns=["Club","P","W","D","L","GF","GA"]).groupby("Club").sum()
    table["GD"] = table.GF - table.GA
    table["Pts"] = 3*table.W + table.D
    table = table.reset_index().sort_values(["Pts","GD","GF","Club"],ascending=[False,False,False,True])
    table.insert(0,"#",range(1,len(table)+1))
    return table


def fixtures(df):
    view = df.sort_values("Date",ascending=False).copy()
    view["Score"] = view.FTHG.astype(int).astype(str)+" – "+view.FTAG.astype(int).astype(str)
    view["Date"] = view.Date.dt.strftime("%d %b %Y")
    st.dataframe(view[["Date","HomeTeam","Score","AwayTeam"]].rename(
        columns={"HomeTeam":"Home","AwayTeam":"Away"}),hide_index=True,width="stretch")


def panel(title, body):
    html(f'<div class="panel"><h4>{escape(title)}</h4>{body}</div>')


def line(a,label,b):
    return f'<div class="line"><strong>{a}</strong><small>{label}</small><strong>{b}</strong></div>'


def sample(df, name, at_home, n, split):
    if split:
        mask = df.HomeTeam.eq(name) if at_home else df.AwayTeam.eq(name)
    else:
        mask = df.HomeTeam.eq(name) | df.AwayTeam.eq(name)
    return df[mask].sort_values("Date").tail(n)


def scores(df, name):
    return [(int(m.FTHG),int(m.FTAG)) if m.HomeTeam==name else
            (int(m.FTAG),int(m.FTHG)) for m in df.itertuples()]


def score_grid(x,y):
    # Same 0–15 range as prediction.py. Only the 0–6 section is displayed.
    def poisson(rate):
        return [exp(-rate)*rate**i/factorial(i) for i in range(16)]
    u,v = poisson(x),poisson(y)
    return {(i,j):a*b/(sum(u)*sum(v)) for i,a in enumerate(u) for j,b in enumerate(v)}


def heatmap(grid):
    peak = max(grid.values())
    cells = "<b>↘</b>" + "".join(f"<b>{j}</b>" for j in range(7))
    for i in range(7):
        cells += f"<b>{i}</b>"
        for j in range(7):
            prob = grid[i,j]
            intensity = prob/peak
            rgb = tuple(round(a+(b-a)*intensity) for a,b in zip((25,42,66),(186,255,69)))
            ink = "#091425" if intensity>.48 else "#f2f7ff"
            text = "&lt;0.1%" if 0<prob<.001 else f"{prob:.1%}"
            cells += (f'<div title="{i} – {j} · {prob:.3%}" style="color:{ink};background:rgb{rgb}">{text}</div>')
    return '<div class="matrix"><div class="grid7">'+cells+'</div></div>'


def meter(label,value,color):
    return (f'<div class="meter"><span>{escape(label)}</span><b>{value:.1%}</b></div>'
            f'<div class="fill"><div style="width:{value*100}%;background:{color}"></div></div>')


def recent(name):
    if demo:
        st.caption("Opponent details are unavailable in demo mode.")
        return
    games = sample(data,name,name==home,n,split)
    body = ""
    for g in games.iloc[::-1].itertuples():
        is_home = g.HomeTeam==name
        other = g.AwayTeam if is_home else g.HomeTeam
        a,b = (g.FTHG,g.FTAG) if is_home else (g.FTAG,g.FTHG)
        color = "#74f1b3" if a>b else "#ffa5b4" if a<b else "#c6d2e6"
        body += (f'<div class="line"><small>{g.Date:%d %b} · {"H" if is_home else "A"}</small>'
                 f'<span>{escape(other)}</span><strong style="color:{color}">{int(a)} – {int(b)}</strong></div>')
    panel(name,body)



# Only the match banner is themed. Keep the v0.8 gradient if the file is absent.
from pathlib import Path

@st.cache_data(show_spinner=False)
def stadium_uri(path, modified):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode("ascii")


def accent(club, default):
    name = club.casefold()
    colors = {
        "#e74246": ("athletic club", "arsenal", "liverpool", "manchester united",
                    "galatasaray", "bayern", "sevilla", "atlético", "atletico", "benfica", "milan ac", "ac milan"),
        "#2374dc": ("barcelona", "chelsea", "inter milan", "internazionale", "paris saint", "lyon"),
        "#7acbff": ("manchester city", "napoli", "marseille", "trabzonspor"),
        "#e7edf5": ("beşiktaş", "besiktas", "real madrid", "juventus", "tottenham"),
        "#ffca37": ("fenerbah", "dortmund", "leeds", "villarreal"),
        "#16ae73": ("real betis", "wolfsburg", "bremen", "konyaspor")
    }
    for color, aliases in colors.items():
        if any(alias in name for alias in aliases):
            return color
    return default


def style_match_banner(host, visitor):
    path = Path(__file__).with_name("stadium.png")
    try:
        uri = stadium_uri(str(path), path.stat().st_mtime_ns)
    except OSError:
        return
    css = """
    <style>
    .pitch{
      background:
        radial-gradient(ellipse 42% 102% at 0% 78%, HOME_COLOR38, transparent 90%),
        radial-gradient(ellipse 42% 102% at 100% 78%, AWAY_COLOR38, transparent 90%),
        linear-gradient(180deg,rgba(8,19,37,.58),rgba(7,18,36,.69) 52%,rgba(5,16,30,.80)),
        url('STADIUM_URI') center 53% / 100% 202% no-repeat #0b182c;
      padding:18px 6px;
      border-color:#31445d;
    }
    .pitch .crest{height:82px;width:86px;filter:drop-shadow(0 3px 6px #020813aa)}
    .pitch .team strong,.pitch .tiny{text-shadow:0 2px 6px #020a15,0 1px 2px #030816}
    .pitch .mid b{background:#0d192bd9;border-color:#aec6e133}
    .pitch .formrow span{box-shadow:0 1px 5px #02091373}
    @media(max-width:680px){
        .pitch .crest{height:62px;width:64px}
        .pitch .team strong{font-size:16px}
        .pitch{padding:16px 3px}
    }
    </style>
    """
    st.html(css.replace("HOME_COLOR",accent(host,"#399e86")).replace(
        "AWAY_COLOR",accent(visitor,"#2978cd")).replace("STADIUM_URI",uri))


with st.sidebar:
    html('<div class="brand"><i></i>Match<b>IQ</b></div>')
    html('<div class="tiny">Match setup</div>')
    league = st.selectbox("Select League", list(LEAGUES), key="league_select")
    teams, data = choose_data(league, LEAGUES[league])
    demo = data is None
    if len(teams)<2:
        st.warning("At least two clubs are required.")
        st.stop()
    home = st.selectbox("Home Team",teams,key="home_"+league)
    visitors = [name for name in teams if name!=home]
    away = st.selectbox("Away Team",visitors,key="away_"+league)
    n,split = 5,False
    if not demo:
        n = st.radio("Form window", [5,10], format_func=lambda x:f"{x} games", horizontal=True)
        split = st.checkbox("Use home / away form", help="Home games for the host, away games for the visitor. No fixed bonus.")
    logos = st.checkbox("Load club crests",value=True) if league in CODES and not demo else False
    clicked = st.button("Analyze Match  →",type="primary",width="stretch")
    st.caption("MatchIQ  /  0.8   ·   Badges show the latest 5, oldest first.")

year = None
if not demo:
    start = data.Date.min()
    year = start.year if start.month >= 7 else start.year-1
season = "DEMO" if demo else f"{year}/{str(year+1)[-2:]}"
html(f'<div class="headline"><strong>Match centre</strong><span class="pill">{escape(league.upper())} &nbsp; / &nbsp; {season}</span></div>')
style_match_banner(home,away)
selection = (league,season,home,away,n,split)
scope = "home / away only" if split else "all venues"
if clicked:
    st.session_state["analysis"] = selection
if st.session_state.get("analysis") != selection:
    html(f'<div class="pitch"><div class="team">{badge(home,LIME,{})}<strong>{escape(home)}</strong></div>'
         f'<div class="mid"><b>VS</b></div><div class="team">{badge(away,BLUE,{})}<strong>{escape(away)}</strong></div></div>')
    st.info("Select your teams in the sidebar and click Analyze Match.")
    st.stop()

if demo:
    h,a = calculate_statistics(home),calculate_statistics(away)
else:
    hm = scores(sample(data,home,True,n,split),home)
    am = scores(sample(data,away,False,n,split),away)
    if min(len(hm),len(am))<n:
        st.warning(f"Need {n} matches per club ({scope}). Available: {home} {len(hm)}, {away} {len(am)}. Try five games or all venues.")
        st.stop()
    h,a = calculate_statistics(home,hm),calculate_statistics(away,am)

urls = {}
if logos and API_TOKEN:
    try:
        urls = crest_urls(CODES[league], year, API_TOKEN)
    except (requests.RequestException,ValueError,TypeError,KeyError):
        pass

html('<div class="pitch">'+team_card(home,h,"Home",LIME,urls)
     +'<div class="mid"><b>VS</b></div>'+team_card(away,a,"Away",BLUE,urls)+'</div>')
p = predict_match(h,a)
values = [p["home_win"],p["draw"],p["away_win"]]
colors = [LIME,GREY,BLUE]
overview,stats,pred,table,h2h = st.tabs(["Overview","Statistics","Predictions","Standings","Head-to-head"])

with overview:
    left,right = st.columns([1.25,1])
    with left:
        cells = "".join(f'<div><div class="tiny">{label}</div><div class="value" style="color:{c}">{v:.1f}%</div></div>'
                        for label,v,c in zip(["Home win","Draw","Away win"],values,colors))
        bar = "".join(f'<div style="flex:{v};background:{c}"></div>' for v,c in zip(values,colors))
        panel("Match probabilities",f'<div class="thirds">{cells}</div><div class="bar">{bar}</div>'
              f'<div class="note">Poisson model · Last {n} games · {scope}</div>')
    with right:
        panel("Form comparison",line(f"{h['win_rate']:.0f}%","Win rate",f"{a['win_rate']:.0f}%")
              +line(h["goals_scored"],"Goals scored",a["goals_scored"])
              +line(h["goals_conceded"],"Goals conceded",a["goals_conceded"]))
    if not demo:
        st.caption(f"LAST {n} MATCHES   /   Most recent first · Scores shown from each club’s perspective")
        left,right = st.columns(2)
        with left: recent(home)
        with right: recent(away)

with stats:
    fields = {"Matches":"matches_played","Wins":"wins","Draws":"draws","Losses":"losses",
              "Goals scored":"goals_scored","Goals conceded":"goals_conceded",
              "Scored per match":"avg_scored","Conceded per match":"avg_conceded"}
    st.dataframe(pd.DataFrame({"Statistic":list(fields),home:[h[k] for k in fields.values()],
                              away:[a[k] for k in fields.values()]}),hide_index=True,width="stretch")
    fig = go.Figure()
    for name,s,c in [(home,h,LIME),(away,a,BLUE)]:
        vals = [s["goals_scored"],s["goals_conceded"]]
        fig.add_bar(name=name,x=["Scored","Conceded"],y=vals,marker_color=c,text=vals)
    fig.update_layout(height=280,margin=dict(l=12,r=12,t=25,b=15),barmode="group",
                      paper_bgcolor="#111d30",plot_bgcolor="#111d30",font_color="white")
    st.plotly_chart(fig,width="stretch",theme=None)

with pred:
    x,y = p["home_expected"],p["away_expected"]
    grid = score_grid(x,y)
    def chance(condition):
        return sum(prob for (i,j),prob in grid.items() if condition(i,j))
    st.caption(f"HOME FIRST   /   {home} vs {away}   ·   Last {n} games per club   ·   {scope}")
    left,right=st.columns([1.25,1])
    with left:
        panel("Score probabilities", '<div class="note">Home goals ↓ &nbsp; / &nbsp; Away goals →</div>'
              +heatmap(grid)+'<div class="note">Brighter cells are more likely. Scores above 6 are included in totals.</div>')
    with right:
        cards = "".join(f'<div class="scorechip"><small>#{k}</small><b>{i} – {j}</b><small>{q:.2%}</small></div>'
                        for k,(i,j,q) in enumerate(p["top_scores"],1))
        panel("Most likely scores",f'<div class="thirds">{cards}</div>'+line(f"{x:.2f}","Model goals · Home / Away",f"{y:.2f}"))
        body = meter("Both teams score",chance(lambda i,j:i>0 and j>0),LIME)
        for threshold in [2,3]:
            over = chance(lambda i,j:i+j>threshold)
            body += meter(f"Over {threshold}.5 goals",over,BLUE)
            body += meter(f"Under {threshold}.5 goals",1-over,GREY)
        body += meter("Home clean sheet",chance(lambda i,j:j==0),LIME)
        body += meter("Away clean sheet",chance(lambda i,j:i==0),BLUE)
        panel("Goal probabilities",body)
    with st.expander("How the model works"):
        st.write(f"The model uses {n} completed games per club ({scope}). Each goal estimate averages a club’s scoring rate and its opponent’s conceding rate. Independent Poisson probabilities are normalized over 256 scorelines. Venue filtering changes the sample without adding a fixed bonus. No shot-based xG is used.")
        st.caption("Model estimates only. Small samples can produce extreme probabilities.")

with table:
    if demo:
        st.info("Select League Results for the league table.")
    else:
        ranking=standings(data)
        st.caption("Full loaded season · Ranked by points, goal difference, goals scored and name. Official tie-breaks and deductions may differ.")
        rows = ""
        for row in ranking.itertuples(index=False,name=None):
            club=row[1]
            style = ("background:#233e34;color:#c4ff79" if club==home else
                     "background:#183853;color:#94d6ff" if club==away else "")
            rows += f'<tr style="{style}">'+''.join(f'<td>{escape(str(v))}</td>' for v in row)+'</tr>'
        thead="".join(f"<th>{col}</th>" for col in ranking.columns)
        panel("League standings",f'<div class="ranking"><table><thead><tr>{thead}</tr></thead><tbody>{rows}</tbody></table></div>')
        st.download_button("Download standings CSV",ranking.to_csv(index=False).encode("utf-8-sig"),"standings.csv","text/csv")

with h2h:
    if demo:
        st.info("Select League Results for head-to-head matches.")
    else:
        games = data[((data.HomeTeam==home)&(data.AwayTeam==away))|
                     ((data.HomeTeam==away)&(data.AwayTeam==home))]
        if games.empty:
            st.info(f"No completed meetings in the loaded {season} league results.")
        else:
            results = scores(games,home)
            counts = [sum(i>j for i,j in results),sum(i==j for i,j in results),sum(i<j for i,j in results)]
            cards = "".join(f'<div><div class="tiny">{escape(label)}</div><div class="value" style="color:{color}">{wins}</div></div>'
                            for label,color,wins in zip([home+" wins","Draws",away+" wins"],colors,counts))
            panel(f"{season} · {len(games)} league meeting"+("s" if len(games)>1 else ""),f'<div class="thirds">{cards}</div>')
            st.caption("Completed league games in this season only · The home club for each match is shown first.")
            fixtures(games)
