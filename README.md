

---

# 🔮 Natural Gas Price Forecasting & Storage Contract Pricing

This project combines **time series forecasting** and **storage contract pricing models** to evaluate and predict natural gas market behavior. It aims to assist traders, analysts, and energy market professionals in optimizing decisions based on future gas price trends and contract profitability.

---

## 📈 Project Overview

* **Part 1: Price Forecasting**
  Utilizes time series modeling techniques (including ARIMA, SARIMA, and LSTM) to predict future natural gas prices based on historical data trends.

* **Part 2: Contract Pricing Model**
  Simulates the financial performance of gas storage contracts by evaluating injection/withdrawal strategies, seasonal price fluctuations, and associated costs.

---

## 🗂️ Repository Structure

```
📁 data/                    # (Optional) Folder to place historical pricing CSV
📄 Net_gas_pred.ipynb       # Time series forecasting analysis
📄 pricing_model.py         # Gas storage pricing model with simulations
📄 README.md                # Project documentation
```

---

## ⚙️ Key Features

### ✅ 1. Time Series Forecasting

* Forecasts monthly natural gas prices.
* Implements models like:

  * ARIMA / SARIMA
  * LSTM (if applicable)
* Visualizes:

  * Historical price trends
  * Seasonality and residuals
  * Forecasts vs. actuals

### ✅ 2. Gas Storage Pricing Model

Implemented in `pricing_model.py`, this contract pricer:

* Accepts:

  * Injection and withdrawal dates/volumes
  * Market prices
  * Storage cost parameters
* Calculates:

  * Net contract value
  * Profit per MMBtu
  * Cost breakdown (storage, injection, transport)

Supports **scenario-based testing** with different market and contract assumptions.



## 🛠️ How to Use

1. **Run Forecasting**

   * Open `Net_gas_pred.ipynb`
   * Load your time series data
   * Run the notebook to view forecast plots and error metrics

2. **Simulate Pricing**

   * Use `pricing_model.py`
   * Run scenarios directly from script or call `price_contract()` in your own script

---

## 📦 Dependencies

* Python 3.7+
* Pandas
* NumPy
* Matplotlib / Seaborn
* Statsmodels (for ARIMA)
* Scikit-learn
* TensorFlow / Keras (for LSTM, if used)


---

## 📈 Outputs

* Forecast plots and accuracy metrics (MAPE, RMSE)
* Scenario-based contract simulations
* CLI-based or notebook-based interaction for pricing gas storage deals

---

## 📌 Use Cases

* Trading strategy design based on predicted price spreads
* Profitability estimation for seasonal storage arbitrage
* Risk assessment and optimization of injection/withdrawal schedules

---

## 👨‍💻 Author

**Deevi Hari Kaustubh**
*Data Science & Analytics Enthusiast*

---


