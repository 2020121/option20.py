import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# -------------------------
# Streamlit Page Setup
# -------------------------
st.set_page_config(page_title="Algo vs Human - Non-Liquid Option Simulation", layout="centered")

st.title("📊 Algo vs Human in a Non-Liquid Option Market")
st.write("""
This simulation shows how an **algorithmic trader (algo)** manipulates prices in a **non-liquid option**,  
causing a **human buyer** to buy at an inflated price and end up with a **loss**.
""")

# -------------------------
# Simulation Parameters
# -------------------------
fair_price = 40
bid_start = 20
ask_start = 80
ask_reset = 100
algo_bid = bid_start
algo_ask = ask_start

time_steps = []
bids = []
asks = []
trades = []

# Initial state (non-liquid)
t = 0
time_steps.append(t)
bids.append(algo_bid)
asks.append(algo_ask)

# Step 1: Human enters with buy order at 21
t += 1
human_price = 21
algo_bid = 22  # Algo moves up its bid
time_steps.append(t)
bids.append(algo_bid)
asks.append(algo_ask)
trades.append({'time': t, 'who': 'Human Buy', 'price': human_price})

# Step 2: Algo keeps lifting price until it goes above fair value (40)
while algo_bid < 48:
    t += 1
    algo_bid += 2
    algo_ask = algo_bid + 5
    time_steps.append(t)
    bids.append(algo_bid)
    asks.append(algo_ask)

# Step 3: Algo sells to human at 20% above fair (48)
t += 1
sell_price = fair_price * 1.2
trades.append({'time': t, 'who': 'Algo Sell to Human', 'price': sell_price})
time_steps.append(t)
bids.append(algo_bid)
asks.append(sell_price)

# Step 4: Algo resets back to wide non-liquid book
for _ in range(3):
    t += 1
    algo_bid = bid_start
    algo_ask = ask_reset
    time_steps.append(t)
    bids.append(algo_bid)
    asks.append(algo_ask)

# -------------------------
# Create DataFrame
# -------------------------
df = pd.DataFrame({
    'Time': time_steps,
    'Bid': bids,
    'Ask': asks
})
df['Mid'] = (df['Bid'] + df['Ask']) / 2

# -------------------------
# Plot Graph
# -------------------------
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(df['Time'], df['Bid'], label='Bid (Algo Buyer)', color='blue')
ax.plot(df['Time'], df['Ask'], label='Ask (Algo Seller)', color='red')
ax.plot(df['Time'], df['Mid'], label='Mid Price', color='gray', linestyle='--')

for tr in trades:
    if tr['who'] == 'Human Buy':
        ax.scatter(tr['time'], tr['price'], color='green', s=80, label='Human Buy')
        ax.text(tr['time']+0.2, tr['price']+1, f"{tr['who']} @ {tr['price']}", fontsize=9)
    else:
        ax.scatter(tr['time'], tr['price'], color='black', s=80, marker='x', label='Algo Sell')
        ax.text(tr['time']+0.2, tr['price']-3, f"{tr['who']} @ {tr['price']}", fontsize=9)

ax.axhline(fair_price, color='gray', linestyle=':', label='Fair Value ₹40')
ax.set_title("Algo Manipulation in Non-Liquid Option Market")
ax.set_xlabel("Time (steps)")
ax.set_ylabel("Price (₹)")
ax.legend(loc="upper left")
ax.grid(True)

st.pyplot(fig)

# -------------------------
# Human P&L
# -------------------------
human_entry = human_price
human_exit = df['Mid'].iloc[-1]  # after market reset
human_pnl = human_exit - sell_price

st.subheader("💰 Human Buyer P&L Summary")
st.write(f"**Bought at:** ₹{sell_price:.2f} (manipulated top)")
st.write(f"**Final market mid-price:** ₹{human_exit:.2f}")
st.write(f"**Unrealized P&L:** ₹{human_pnl:.2f} per option → **Loss** 😞")

# -------------------------
# Trade Summary Table
# -------------------------
summary = pd.DataFrame({
    'Event': ['Human Buy (start)', 'Algo Sell (at ₹48)', 'Market Resets'],
    'Price': [human_price, sell_price, human_exit],
    'Comment': [
        'Human initiates buy in illiquid market',
        'Algo sells near 20% above fair value',
        'Human position loses value when algo resets'
    ]
})
st.subheader("📄 Trade Summary")
st.dataframe(summary)
