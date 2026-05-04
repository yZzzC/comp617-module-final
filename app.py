import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Crunch Week Experiment", layout="wide")

st.sidebar.title("Experiment Controls")
pick_scenario = st.sidebar.radio("Select Scenario:", ["Light", "Crunch"])
# pick_scenario = st.sidebar.radio("Select Scenario:", ["Light", "Average", "Crunch"])
pick_view = st.sidebar.radio("Select Visualization:", ["Canvas Dashboard View", "Bubble Chart View"])

# load data function
def get_data(s):
    if s == "Light":
        df = pd.read_csv("data/light.csv")
    # elif s == "Average":
    #    df = pd.read_csv("data/average.csv")
    elif s == "Crunch":
        df = pd.read_csv("data/crunch.csv")
        
    # fix dates so it doesn't break
    df['Due Date'] = pd.to_datetime(df['Due Date'])
    df = df.sort_values(by='Due Date')
    
    # make a week string column
    df['Week Block'] = "WEEK " + df['Week'].astype(str)
    
    return df

df = get_data(pick_scenario)

# main title
st.title(f"Course Schedule: {pick_scenario} Month")

if pick_view == "Canvas Dashboard View":
    # loop through dates
    for date, group in df.groupby(df['Due Date'].dt.date):
        # date string formatting
        d_str = date.strftime("%A, %B %d")
        
        st.markdown(f"### {d_str}")
        st.markdown("<hr style='margin-top: 0px; margin-bottom: 15px;'>", unsafe_allow_html=True)
        
        for index, row in group.iterrows():
            card = f"""
            <div style="border: 1px solid #C7CDD1; border-radius: 4px; padding: 12px; margin-bottom: 15px; display: flex; justify-content: space-between; align-items: center; background-color: white;">
                <div>
                    <div style="font-size: 11px; color: #556572; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
                        {row['Course']}
                    </div>
                    <div style="font-size: 15px; font-weight: bold; color: #0070A6; cursor: pointer;">
                        {row['Assignment Name']}
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 16px; font-weight: bold; color: #2D3B45;">
                        {row['Grade Weight (%)']}%
                    </div>
                    <div style="font-size: 12px; color: #556572;">
                        Est. {row['Estimated Hours']} Hrs
                    </div>
                </div>
            </div>
            """
            st.markdown(card, unsafe_allow_html=True)

elif pick_view == "Bubble Chart View":
    my_colors = {
        "HIST 101": "#8FBAA7", 
        "ENG 210": "#FDCDAC",  
        "BIO 150": "#C8D6E8",  
        "MATH 220": "#EDC3C3"  
    }

    # draw the plot
    fig = px.scatter(
        df,
        x="Due Date", 
        y="Estimated Hours",
        size="Grade Weight (%)",
        color="Course",
        facet_col="Week Block",
        color_discrete_map=my_colors, 
        hover_name="Assignment Name",
        hover_data={"Due Date": "|%b %d, %Y", "Grade Weight (%)": True, "Estimated Hours": True, "Week Block": False},
        title="Assignment Workload Overview",
        size_max=40, 
        height=600,
        opacity=0.8
    )
    
    # fix the titles so it doesn't say week block=week 1
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    
    fig.update_layout(
        yaxis_title="Estimated Effort (Hours to Complete)",
        plot_bgcolor="rgba(245, 245, 245, 1)",
        paper_bgcolor="white",
        font=dict(color="#2D3B45"),
        yaxis=dict(showgrid=True, gridcolor='white', fixedrange=True) 
    )
    
    fig.update_xaxes(
        matches=None, 
        showticklabels=True,
        showgrid=True, 
        gridcolor='white', 
        fixedrange=True,
        tickformat="%b %d",
        title=""
    )
    
    # show the chart
    st.plotly_chart(fig, use_container_width=True)