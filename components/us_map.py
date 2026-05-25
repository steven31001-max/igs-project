import plotly.express as px
import pandas as pd
import streamlit as st

# Standard 50 US State Codes + DC
US_STATES = [
    'AL','AK','AZ','AR','CA','CO','CT','DE','FL','GA',
    'HI','ID','IL','IN','IA','KS','KY','LA','ME','MD',
    'MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ',
    'NM','NY','NC','ND','OH','OK','OR','PA','RI','SC',
    'SD','TN','TX','UT','VT','VA','WA','WV','WI','WY','DC'
]

def render_us_map(state_summary: dict):
    """
    Renders an interactive US choropleth map.
    Returns the clicked state code if any.
    """
    # Create DataFrame for all states
    data = []
    for state in US_STATES:
        summary = state_summary.get(state, {"count": 0, "市場資訊": 0, "法規資訊": 0, "競品動態": 0})
        data.append({
            "State": state,
            "Total Intelligence": summary["count"],
            "市場資訊": summary["市場資訊"],
            "法規資訊": summary["法規資訊"],
            "競品動態": summary["競品動態"],
            "ColorValue": summary["count"] if summary["count"] > 0 else 0.05  # slightly color active states
        })
    
    df = pd.DataFrame(data)

    # Custom scale: active states will show beautiful cyan-blue gradient, inactive will be dark
    fig = px.choropleth(
        df,
        locations="State",
        locationmode="USA-states",
        color="Total Intelligence",
        scope="usa",
        hover_data={
            "State": True,
            "Total Intelligence": True,
            "市場資訊": True,
            "法規資訊": True,
            "競品動態": True
        },
        color_continuous_scale=[
            [0, "rgba(40, 44, 52, 0.4)"],        # No intelligence (almost transparent dark)
            [0.01, "rgba(0, 122, 255, 0.2)"],   # Low intelligence (light blue)
            [0.5, "rgba(0, 212, 255, 0.6)"],    # Medium intelligence (teal)
            [1.0, "rgba(255, 59, 48, 0.8)"]     # High intelligence (red/amber)
        ],
        labels={"Total Intelligence": "情報總量"}
    )

    fig.update_layout(
        geo=dict(
            bgcolor="rgba(0,0,0,0)",
            lakecolor="rgba(0,0,0,0)",
            landcolor="rgba(26, 28, 35, 0.65)",
            subunitcolor="rgba(255, 255, 255, 0.15)",
            showlakes=True,
            projection_type="albers usa"
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False
    )

    # Render in Streamlit and capture selection event
    selection = st.plotly_chart(
        fig, 
        use_container_width=True, 
        on_select="rerun",
        key="us_war_map"
    )

    # Extract clicked state from selection
    clicked_state = None
    if selection and "selection" in selection and "points" in selection["selection"]:
        points = selection["selection"]["points"]
        if points:
            clicked_state = points[0].get("location")
            
    return clicked_state
