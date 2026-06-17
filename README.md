# 🍃 EcoMatch AI

EcoMatch AI is an intelligent "Waste-to-Market" symbiosis matchmaking platform designed to connect industrial waste producers with buyers who can utilize these waste materials as raw manufacturing inputs.

By solving information asymmetry in industrial waste management, EcoMatch AI facilitates **Industrial Symbiosis**, diverting materials from landfills, reducing scope-3 supply chain emissions, and circulating economic value within local ecosystems.

---

## ✨ Features

1. **At a Glance (Dashboard)**:
   * **Circular Analytics**: Metric cards displaying Total Waste Diverted (tons), Carbon Emissions Saved (kg CO2e), and Total Economic Value Exchanged ($).
   * **Plotly Charts**: HSL-themed horizontal bar charts illustrating carbon savings across different material streams.
   * **Live Symbiosis Activity**: A rolling chronological ledger of successful circular transactions processed by the matching engine.
2. **AI Matchmaking Engine**:
   * **Agent 1 (The Matchmaker)**: Leverages Google Gemini (`gemini-2.5-flash`) semantic reasoning to discover matching pathways between waste supplies and buyer demands (e.g. matching cotton textile scraps to cellulosic insulation fibers).
   * **Agent 2 (The Impact Calculator)**: Calculates LCA savings by comparing virgin manufacturing offsets and logistics emissions based on **Haversine distances** between cities.
   * **Fallback Engine**: A rule-based keyword/sector search engine that takes over if the Gemini API key is not configured.
   * **Interactivity**: Clean custom directory cards with progress bars and an "Initiate Symbiosis" workflow that logs contracts in the transaction registry.
3. **Marketplace Ledger**:
   * Interactive submission forms for **Waste Supply** (Producers) and **Material Demand** (Buyers).
   * Tabular registry databases to browse, search, and review all active listings in real-time.

---

## 🛠️ Technology Stack

* **Frontend & Backend**: Streamlit (Python)
* **LLM Reasoner**: Google Gemini API via `google-genai` SDK
* **Charts**: Plotly Express
* **DataFrames**: Pandas

---

## 📦 Installation & Local Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd ecomatch_ai
```

### 2. Set Up Virtual Environment & Dependencies
Ensure you have Python 3.10+ installed:
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Add Google Gemini API Key
You can configure your Gemini API Key in two ways:
* **Option A: Secrets (Recommended)**: Create a `.streamlit/secrets.toml` file:
  ```toml
  GEMINI_API_KEY = "your_google_gemini_api_key"
  ```
* **Option B: Sidebar Input**: Paste your key directly in the sidebar input box of the running app.

### 4. Run the Application
```bash
streamlit run app.py
```

---

## 📂 Project Structure

```text
ecomatch_ai/
├── .streamlit/
│   └── config.toml        # Forest green/sage custom theme parameters
├── app.py                 # Core Streamlit application & Multi-Agent routines
├── requirements.txt       # Dependencies list
└── README.md              # Project documentation
```

---

## ☁️ Deployment to Streamlit Community Cloud

1. Push this project to your GitHub repository.
2. Log in to [Streamlit Share](https://share.streamlit.io/).
3. Connect your repository and select `app.py` as the entrypoint.
4. Open **Settings > Secrets** in the Streamlit Dashboard and add:
   ```toml
   GEMINI_API_KEY = "your-google-gemini-api-key"
   ```
5. Click **Deploy**. Your app is live!
