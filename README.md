# Capital Budgeting AI Advisor

An intelligent AI-powered capital budgeting advisor that analyzes investment projects using NPV, IRR, Payback Period, and Profitability Index to provide accept/reject recommendations.

## Features

- **AI Chatbot Interface**: Natural language input for project analysis
- **NPV (Net Present Value)**: Calculates the value added by the project
- **IRR (Internal Rate of Return)**: Determines the project's yield
- **Payback Period**: Measures time to recover investment
- **Profitability Index**: Evaluates return per dollar invested
- **Interactive Charts**: Visual analysis of cash flows and sensitivity
- **Smart Recommendations**: AI-generated accept/reject decisions

## Quick Start

### Local Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd capital-budgeting-advisor

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

### Deploy to Streamlit Cloud

1. Push this code to a GitHub repository
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Connect your GitHub repository
4. Deploy with `app.py` as the main file

## Usage

### Method 1: Sidebar Input
Use the sidebar to input:
- Initial investment amount
- Number of years
- Annual cash flows
- Discount rate

### Method 2: Chat Interface
Type naturally like:
> "Analyze a project with initial investment of $100,000, cash flows of 25000, 30000, 35000, 40000 for 4 years, discount rate 10%"

### Method 3: Mixed
Use sidebar for quick input, then ask follow-up questions in chat.

## Project Structure

```
├── app.py                      # Main Streamlit application
├── capital_budgeting_agent.py  # Core analysis engine
├── requirements.txt            # Python dependencies
├── .github/workflows/deploy.yml # GitHub Actions deployment
└── README.md                   # This file
```

## Deployment Options

### Streamlit Cloud (Recommended)
1. Fork/clone to GitHub
2. Connect repo to Streamlit Cloud
3. Deploy - free hosting included

### Render.com
1. Create `render.yaml`:
```yaml
services:
  - type: web
    name: capital-budgeting-advisor
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: streamlit run app.py --server.port $PORT
```

### Railway
1. Create new Railway project
2. Connect GitHub repo
3. Set start command: `streamlit run app.py --server.port $PORT`

## Metrics Explained

| Metric | Formula | Accept If |
|--------|---------|-----------|
| NPV | PV(Cash Flows) - Initial Investment | NPV > 0 |
| IRR | Rate where NPV = 0 | IRR > Discount Rate |
| Payback | Years to recover investment | < Project Life |
| PI | PV(Cash Flows) / Initial Investment | PI > 1 |

## License

MIT License
