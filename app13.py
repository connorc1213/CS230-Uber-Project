"""
CS230-2 Final Project: NYC Uber Pickup Analysis
Name: Connor Chiasson
Dataset: uber_nyc_pickups_april2014_sample.csv

Description:
This Streamlit application analyzes Uber pickup data from
New York City in April 2014. The primary purpose of this app 
is to help Uber drivers identify busy times and locations for pickups,
indicating ideal times and areas for them to work

This application answers three questions:

1. Which hours of the day have the most Uber pickups
   on selected days of the week?
   - Displays a bar chart of hourly pickup counts

2. Where are Uber pickups occurring during a selected
   hour range for a selected base?
   - Displays an interactive heat map

3. How many Uber pickups occur within a selected
   radius of a NYC landmark during a selected hour range?
   - Displays a pickup count and an interactive map
     showing the landmark, radius, and pickup locations

Run with: streamlit run app13.py
LLMs Used: Microsoft Copilot and Claude
"""

#[DEPLOY] IDENTIFY & EXPLAIN
# Link: https://cs230-uber-project-dchukaw8mbttmwalcnsyo5.streamlit.app/
#
# I deployed my NYC Uber Pickup Analysis app
# using GitHub and Streamlit Community Cloud.
# I created a requirements.txt file containing
# the Python packages needed to run my application.
# I also included my Uber CSV dataset in the Data
# folder so the application can access it online.
# Then, I tested the deployed application and confirmed
# that all three questions and models worked correctly.

from pathlib import Path
import streamlit as st
import pandas as pd
import math
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

# Load data
@st.cache_data
def load_data():

    file_path = Path(__file__).parent / "Data" / "uber_nyc_pickups_april2014_sample.csv"
    df = pd.read_csv(file_path)

    # Convert date and time
    df["Date/Time"] = pd.to_datetime(df["Date/Time"])

    # Create hour and day columns
    df["Hour"] = df["Date/Time"].dt.hour
    df["Day"] = df["Date/Time"].dt.day_name()

    #[STR_CLEAN] AUGMENT
    # I added this code to clean the Base column before it is used in the heat map's base selection.
    # The strip() method removes extra spaces, while upper() makes all letters uppercase.
    # For example, " b02512 " becomes "B02512".
    # This prevents inconsistent Base values from appearing separately in the dropdown
    
    df["Base"] = df["Base"].astype("string").str.strip().str.upper()


    return df

# ----------------------------------------------------------------

# INITIAL INPUTS USED IN MODELS

df = load_data()
#[REUSE_FUNC] REVISE / REWRITE
# I revised my original code by creating a reusable function
# that filters Uber pickups based on a selected hour range.
# Instead of repeating the same filtering code in Questions
# 2 and 3, both sections now call this function.
# The function also has default values of 0 and 23, so
# it includes the entire day if no hours are specified.
# For example, entering 8 and 12 returns pickups occurring
# between 8 AM and 12 PM.
# This makes my code shorter and easier to maintain.

# Function to filter Uber pickups by hour
def filter_by_hour(data, start_hour=0, end_hour=23):

    filtered_data = data[(data["Hour"] >= start_hour) & (data["Hour"] <= end_hour)]

    return filtered_data

# Title
st.title("NYC Uber Pickup Analysis")

# User inputs
days = st.multiselect("Select Day of Week", options=sorted(df["Day"].unique()), default=["Friday"])

# Check if the user selected any days
if len(days) == 0:
    st.warning("Please select at least one day of the week.")
    st.stop()

hour_range = st.slider(
    "Select Hour Range",
    min_value=0,
    max_value=23,
    value=(0, 23)
)

# Convert hours to AM/PM format
def format_hour(hour):
    if hour == 0:
        return "12 AM"
    elif hour < 12:
        return f"{hour} AM"
    elif hour == 12:
        return "12 PM"
    else:
        return f"{hour - 12} PM"

# Display selected hours
st.write(
    "Selected Time Range:",
    format_hour(hour_range[0]),
    "to",
    format_hour(hour_range[1])
)

# Filter data
filtered_df = df[
    (df["Day"].isin(days)) &
    (df["Hour"] >= hour_range[0]) &
    (df["Hour"] <= hour_range[1])
]

# ----------------------------------------------------------------

# BAR CHART CREATION

# Display chart
st.header("Pickups by Hour")

#[LOOP_VS_PANDAS] IDENTIFY & EXPLAIN
# This code calculates how many Uber pickups occur during
# each hour of the day using two different methods.
#
# The first method uses a loop and dictionary to count
# how many pickups happen during each hour.
#
# The second method uses Pandas groupby() to count
# the pickups for each hour.
#
# Both methods should give the same results because
# they use the same filtered dataset and count
# the same pickup records.
#
# For example, if the pickup hours are [8, 8, 9, 10, 10],
# both methods should return:
# Hour 8 = 2 pickups
# Hour 9 = 1 pickup
# Hour 10 = 2 pickups

# METHOD 1: Loop and Dictionary

loop_counts = {}

# Create a dictionary with all 24 hours
for hour in range(24):
    loop_counts[hour] = 0

# Count pickups using a loop
for hour in filtered_df["Hour"]:
    loop_counts[hour] += 1


# METHOD 2: Pandas

pandas_counts = (
    filtered_df.groupby("Hour")
    .size()
    .reindex(range(24), fill_value=0)
)
# Compare both methods
same_results = True

for hour in range(24):
    if loop_counts[hour] != pandas_counts[hour]:
        same_results = False

# # Verification check
# if same_results:
#     st.success("Loop and Pandas calculations match!")
# else:
#     st.error("Loop and Pandas calculations do not match!")

# Convert Pandas results into a DataFrame for the chart
pickup_counts = pandas_counts.reset_index(name="Pickups")

#[MANUAL_CALC] AUGMENT
# I added this code to calculate the average number of Uber
# pickups per hour using a for loop.
# The loop adds together the pickup counts for all 24 hours.
# I then divided the total by 24 to find the average.
# For example, if there are 240 pickups across 24 hours,
# the average would be 10 pickups per hour.
# Then I compared my result with Pandas .mean() to make sure
# my manual calculation is correct.

# Calculate average pickups manually
total = 0

for pickups in loop_counts.values():
    total += pickups

manual_average = total / 24

# Compare with Pandas
pandas_average = pandas_counts.mean()

# Check results
# if manual_average == pandas_average:
#     st.success("Both averages match!")

st.metric("Average Pickups Per Hour", f"{manual_average:.2f}")

# Create AM/PM labels
hour_labels = [
    "12 AM", "1 AM", "2 AM", "3 AM", "4 AM", "5 AM",
    "6 AM", "7 AM", "8 AM", "9 AM", "10 AM", "11 AM",
    "12 PM", "1 PM", "2 PM", "3 PM", "4 PM", "5 PM",
    "6 PM", "7 PM", "8 PM", "9 PM", "10 PM", "11 PM"
]

pickup_counts["Time"] = pd.Categorical(
    hour_labels,
    categories=hour_labels,
    ordered=True
)

st.bar_chart(
    pickup_counts,
    x="Time",
    y="Pickups",
    color="#87CEEB",
    x_label="Hour of Day",
    y_label="Number of Pickups"
)

# Find the hour with the most pickups
busiest_hour = pickup_counts.loc[pickup_counts["Pickups"].idxmax(), "Hour"]

# Find the number of pickups
most_pickups = pickup_counts["Pickups"].max()

# Display result
st.metric("Busiest Hour", format_hour(busiest_hour))

st.write("Number of Pickups:", most_pickups)

# ----------------------------------------------------------------

# HEAT MAP CREATION

st.header("Pickup Heat Map")

# Base selector
selected_base = st.selectbox(
    "Select Base",
    sorted(df["Base"].unique())
)

#[REUSE_FUNC] - Filter pickups using reusable function
heat_df = filter_by_hour(df, hour_range[0], hour_range[1])

# Filter by selected base
heat_df = heat_df[heat_df["Base"] == selected_base]

# Create map
pickup_map = folium.Map(
    location=[40.75, -73.98],
    zoom_start=12
)

# Add heatmap if data exists
if len(heat_df) > 0:
    HeatMap(
        heat_df[["Lat", "Lon"]].values.tolist(),
        radius=10
    ).add_to(pickup_map)

    st.success(f"Showing {len(heat_df)} pickups for base {selected_base}")
else:
    st.warning("No pickups found for these filters.")

# Display map
st_folium(pickup_map, width=700, height=500)

st.header("Pickups Near a Landmark")

# -----------------------------------------------------------------

# LANDMARK MAP CREATION

#[DICT_DRIVEN] AUGMENT
# I added descriptions to the original landmark dictionary
# so it controls more than just the coordinates.
# Each landmark now has a latitude, longitude, and description.
# When a user selects a landmark, the program retrieves
# the corresponding information from the dictionary.
# For example, selecting Times Square retrieves its
# coordinates and displays its description.
# This makes the landmark selection more informative.

# NYC landmarks
landmarks = {
    "Times Square": {
        "lat": 40.7580,
        "lon": -73.9855,
        "description": "Popular tourist destination in Midtown Manhattan"
    },

    "Central Park": {
        "lat": 40.7829,
        "lon": -73.9654,
        "description": "Large public park in Manhattan"
    },

    "Empire State Building": {
        "lat": 40.7484,
        "lon": -73.9857,
        "description": "Famous skyscraper in Midtown Manhattan"
    },

    "Brooklyn Bridge": {
        "lat": 40.7061,
        "lon": -73.9969,
        "description": "Historic bridge connecting Manhattan and Brooklyn"
    },

    "Wall Street": {
        "lat": 40.7064,
        "lon": -74.0094,
        "description": "Financial district in Lower Manhattan"
    }
}

# User inputs
selected_landmark = st.selectbox("Choose a Landmark", list(landmarks.keys()))

# Get information for selected landmark
landmark_info = landmarks[selected_landmark]

# Get coordinates
landmark_lat = landmark_info["lat"]
landmark_lon = landmark_info["lon"]

# Display description
st.info(landmark_info["description"])

# Display selected hours
st.write("Selected Time Range:", format_hour(hour_range[0]), "to", format_hour(hour_range[1]))

# Allow users to enter a radius
radius_input = st.text_input("Enter Radius (0-5 Miles)", value="1")

#[INPUT_CHECK] AUGMENT
# I added this code to make sure users enter a valid
# radius when searching for Uber pickups near landmarks.
# The try/except checks whether the input can be converted
# into a number, while the if statement checks that the
# radius is greater than 0 and no more than 5 miles.
# For example, entering "hello" displays an error,
# while entering 2 allows the map to show pickups
# within a 2-mile radius.
# This prevents invalid inputs from affecting the map.

# Check if the radius is valid
try:
    radius = float(radius_input)

    # Check if radius is within the allowed range
    if radius <= 0 or radius > 5:
        st.warning("Please enter a radius between 0 and 5 miles.")
        st.stop()

except ValueError:
    st.error("Invalid input. Please enter a number.")
    st.stop()

#[REUSE_FUNC] - Filter pickups using the same reusable function
filtered_df = filter_by_hour(df, hour_range[0], hour_range[1]).copy()

# Distance function
def distance_miles(lat1, lon1, lat2, lon2):
    return math.sqrt(
        (lat1 - lat2) ** 2 +
        (lon1 - lon2) ** 2
    ) * 69

# Calculate distance for each pickup
distances = []

for index, row in filtered_df.iterrows():
    distance = distance_miles(row["Lat"], row["Lon"], landmark_lat, landmark_lon)
    distances.append(distance)

filtered_df["Distance"] = distances

# Keep pickups within radius
nearby_df = filtered_df[filtered_df["Distance"] <= radius]

# Pickup count
pickup_count = len(nearby_df)

st.metric("Pickups Within Radius", pickup_count)

# Create map
pickup_map = folium.Map(location=[landmark_lat, landmark_lon], zoom_start=13)

# Radius circle
folium.Circle(
    location=[landmark_lat, landmark_lon],
    radius=radius * 1609,
    color="blue",
    fill=True,
    fill_opacity=0.2,
    popup=f"{radius} mile radius"
).add_to(pickup_map)

# Landmark marker
folium.Marker(
    [landmark_lat, landmark_lon],
    popup=selected_landmark,
    tooltip=selected_landmark
).add_to(pickup_map)

# Pickup markers
for _, row in nearby_df.iterrows():
    folium.CircleMarker(
        location=[row["Lat"], row["Lon"]],
        radius=2,
        color="red",
        fill=True
    ).add_to(pickup_map)

# Display map
st_folium(
    pickup_map,
    width=700,
    height=500
)
