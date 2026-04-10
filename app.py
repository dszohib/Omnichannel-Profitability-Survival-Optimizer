import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Soap Brand Survival Suite", layout="wide")
st.title("🧼 Handmade Soap Brand Profitability & Survival Optimizer")

@st.cache_data
def load_data():
    df = pd.read_csv('soap_brand_sales.csv', parse_dates=['date'])
    return df

df = load_data()

st.sidebar.header("Scenario Parameters")
price_change = st.sidebar.slider("Price change (%)", -20, 20, 0) / 100
ad_change = st.sidebar.slider("Ad spend change (%)", -50, 50, 0) / 100

# Apply changes to Amazon channel
amazon = df[df['channel']=='Amazon'].copy()
amazon['new_price'] = amazon['price'] * (1 + price_change)
elasticity = -1.5
amazon['new_volume'] = amazon['volume'] * (amazon['new_price'] / amazon['price']) ** elasticity
amazon['new_profit'] = amazon['new_volume'] * (amazon['new_price'] - amazon['cost'] - amazon['fees_total']) - amazon['ad_spend'] * (1 + ad_change)
original_profit = amazon['profit'].sum()
new_profit = amazon['new_profit'].sum()

st.subheader("Profit Impact on Amazon")
col1, col2 = st.columns(2)
col1.metric("Current Amazon Profit", f"₹{original_profit:,.0f}")
col2.metric("New Amazon Profit", f"₹{new_profit:,.0f}", delta=f"{new_profit - original_profit:,.0f}")

st.subheader("Profit by Channel")
channel_profit = df.groupby('channel')['profit'].sum().reset_index()
fig = px.bar(channel_profit, x='channel', y='profit', title='Total Profit by Channel')
st.plotly_chart(fig)

st.subheader("Daily Profit Trend")
daily_profit = df.groupby('date')['profit'].sum().reset_index()
fig2 = px.line(daily_profit, x='date', y='profit', title='Daily Profit Trend')
st.plotly_chart(fig2)

st.subheader("Cash Burn Simulation")
cash_reserve = st.number_input("Current Cash Reserve (₹)", 100000, 1000000, 500000)
daily_mean = df.groupby('date')['profit'].sum().mean()
daily_std = df.groupby('date')['profit'].sum().std()
sim_days = []
for _ in range(500):
    cash = cash_reserve
    days = 0
    while cash > 0 and days < 365:
        cash += np.random.normal(daily_mean, daily_std)
        days += 1
    sim_days.append(days)
st.metric("Median Survival Days", f"{np.median(sim_days):.0f} days")