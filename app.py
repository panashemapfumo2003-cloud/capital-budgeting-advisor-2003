import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from capital_budgeting_agent import CapitalBudgetingAgent, CapitalBudgetingResult
import pandas as pd

st.set_page_config(
    page_title="Capital Budgeting AI Advisor",
    page_icon="📊",
    layout="wide"
)

if 'agent' not in st.session_state:
    st.session_state.agent = CapitalBudgetingAgent()

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'current_result' not in st.session_state:
    st.session_state.current_result = None

if 'analysis_data' not in st.session_state:
    st.session_state.analysis_data = {
        'initial_investment': None,
        'cash_flows': None,
        'discount_rate': None
    }

DEFINITIONS = {
    "npv": {
        "name": "Net Present Value (NPV)",
        "definition": "The difference between the present value of cash inflows and the present value of cash outflows over a period of time.",
        "formula": "NPV = Σ(CFt / (1+r)^t) - Initial Investment",
        "interpretation": {
            "accept": "NPV > 0 means the project adds value and is financially acceptable.",
            "reject": "NPV < 0 means the project destroys value and should be rejected.",
            "neutral": "NPV = 0 means the project breaks even."
        },
        "strengths": "Considers time value of money, accounts for all cash flows, maximizes shareholder wealth.",
        "limitations": "Requires accurate discount rate estimation, doesn't account for project size differences."
    },
    "irr": {
        "name": "Internal Rate of Return (IRR)",
        "definition": "The discount rate that makes the NPV of all cash flows equal to zero.",
        "formula": "Solve for r where: Σ(CFt / (1+r)^t) = Initial Investment",
        "interpretation": {
            "accept": "IRR > required rate of return means the project is acceptable.",
            "reject": "IRR < required rate of return means the project should be rejected.",
            "neutral": "IRR = required rate means indifferent."
        },
        "strengths": "Easy to understand, doesn't require discount rate input, useful for comparing projects.",
        "limitations": "Can produce multiple results for non-conventional cash flows, assumes reinvestment at IRR."
    },
    "payback": {
        "name": "Payback Period",
        "definition": "The time required to recover the initial investment from the project's cash flows.",
        "formula": "Payback = Years before recovery + (Unrecovered amount / Cash flow in recovery year)",
        "interpretation": {
            "accept": "Shorter payback is preferred; payback within project life is generally acceptable.",
            "reject": "Longer payback than project life indicates risk.",
            "neutral": "Payback equal to project life is borderline."
        },
        "strengths": "Simple to calculate, easy to understand, measures liquidity and risk.",
        "limitations": "Ignores time value of money, ignores cash flows after payback, arbitrary cutoff."
    },
    "pi": {
        "name": "Profitability Index (PI)",
        "definition": "The ratio of the present value of future cash flows to the initial investment.",
        "formula": "PI = PV of Future Cash Flows / Initial Investment",
        "interpretation": {
            "accept": "PI > 1 means each dollar invested returns more than one dollar.",
            "reject": "PI < 1 means value is destroyed per dollar invested.",
            "neutral": "PI = 1 means break-even."
        },
        "strengths": "Accounts for time value of money, useful for ranking mutually exclusive projects.",
        "limitations": "Can give misleading results for mutually exclusive projects with different sizes."
    }
}


def get_definition_response(query: str) -> str:
    query_lower = query.lower()
    
    if any(word in query_lower for word in ["define", "definition", "what is", "explain"]):
        if "npv" in query_lower or "net present" in query_lower:
            info = DEFINITIONS["npv"]
            return format_definition(info, "NPV")
        elif "irr" in query_lower or "internal rate" in query_lower:
            info = DEFINITIONS["irr"]
            return format_definition(info, "IRR")
        elif "payback" in query_lower:
            info = DEFINITIONS["payback"]
            return format_definition(info, "Payback")
        elif "pi" in query_lower or "profitability index" in query_lower:
            info = DEFINITIONS["pi"]
            return format_definition(info, "PI")
    
    if "interpret" in query_lower or "how to" in query_lower or "what does" in query_lower:
        return get_interpretation_help(query_lower)
    
    if "all" in query_lower or "every" in query_lower or "summary" in query_lower:
        return get_all_definitions()
    
    if "help" in query_lower or "what can" in query_lower:
        return """
## 📚 Capital Budgeting AI Assistant - How I Can Help

I can help you with:

### 1. **Project Analysis**
Enter your project details and I'll analyze using NPV, IRR, Payback Period, and Profitability Index.

### 2. **Definitions**
Ask me things like:
- "What is NPV?"
- "Define IRR"
- "Explain Payback Period"
- "What is Profitability Index?"

### 3. **Interpretation**
Ask me things like:
- "How do I interpret NPV results?"
- "How to interpret IRR?"
- "What do the results mean?"

### 4. **Upload Data**
Upload a CSV file with project data for bulk analysis.

Just ask your question in the chat!
"""
    
    return "I can help you with definitions and interpretations of capital budgeting techniques. Try asking 'What is NPV?', 'Define IRR', 'How do I interpret results?', or type 'help' for more options."


def format_definition(info: dict, short_name: str) -> str:
    return f"""
## {info['name']}

**Definition:** {info['definition']}

**Formula:** `{info['formula']}`

### How to Interpret:

| Result | Interpretation |
|--------|----------------|
| **Positive** | {info['interpretation']['accept']} |
| **Negative** | {info['interpretation']['reject']} |
| **Zero** | {info['interpretation']['neutral']} |

### Strengths:
{info['strengths']}

### Limitations:
{info['limitations']}
"""


def get_interpretation_help(query: str) -> str:
    if "npv" in query or "all" in query:
        npv_info = DEFINITIONS["npv"]
    if "irr" in query:
        irr_info = DEFINITIONS["irr"]
    if "payback" in query:
        payback_info = DEFINITIONS["payback"]
    if "pi" in query or "profitability" in query:
        pi_info = DEFINITIONS["pi"]
    
    return """
## 📊 How to Interpret Capital Budgeting Results

### NPV (Net Present Value)
- **Positive NPV (>0):** Project adds value → **ACCEPT**
- **Negative NPV (<0):** Project destroys value → **REJECT**
- **Zero NPV:** Break-even → **REVIEW**

### IRR (Internal Rate of Return)
- **IRR > Discount Rate:** Returns exceed required rate → **ACCEPT**
- **IRR < Discount Rate:** Returns below required rate → **REJECT**
- **IRR = Discount Rate:** Break-even → **REVIEW**

### Payback Period
- **Within project life:** Recovers investment → **ACCEPT** (shorter is better)
- **Exceeds project life:** Never recovers → **REJECT**

### Profitability Index (PI)
- **PI > 1:** Every $1 invested returns >$1 → **ACCEPT**
- **PI < 1:** Every $1 invested returns <$1 → **REJECT**
- **PI = 1:** Break-even → **REVIEW**

### Overall Decision Rule:
| # of Positive Metrics | Recommendation |
|----------------------|----------------|
| 4 out of 4 | **ACCEPT** |
| 3 out of 4 | **ACCEPT** (strong) |
| 2 out of 4 | **REVIEW** (marginal) |
| 1 out of 4 | **REJECT** (weak) |
| 0 out of 4 | **REJECT** |
"""


def get_all_definitions() -> str:
    result = "# 📚 Complete Guide to Capital Budgeting Techniques\n\n"
    
    for key, info in DEFINITIONS.items():
        result += f"## {info['name']}\n"
        result += f"**Definition:** {info['definition']}\n\n"
        result += f"**Formula:** `{info['formula']}`\n\n"
        result += f"**Accept if:** {info['interpretation']['accept']}\n\n"
        result += f"**Reject if:** {info['interpretation']['reject']}\n\n"
        result += "---\n\n"
    
    result += """
## 🎯 Quick Decision Guide

| Metric | Accept | Reject |
|--------|--------|--------|
| NPV | > 0 | < 0 |
| IRR | > Discount Rate | < Discount Rate |
| Payback | < Project Life | > Project Life |
| PI | > 1 | < 1 |
"""
    return result


def add_to_chat(role: str, content: str):
    st.session_state.chat_history.append({
        'role': role,
        'content': content,
        'timestamp': datetime.now()
    })


def create_cash_flow_chart(result: CapitalBudgetingResult):
    years = list(range(len(result.cash_flows) + 1))
    values = [-result.initial_investment] + result.cash_flows
    
    cumulative = []
    cum_sum = 0
    for v in values:
        cum_sum += v
        cumulative.append(cum_sum)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=[f'Year {y}' for y in years],
        y=values,
        name='Cash Flows',
        marker_color=['#e74c3c' if v < 0 else '#27ae60' for v in values]
    ))
    
    fig.update_layout(
        title='Cash Flow Analysis',
        xaxis_title='Period',
        yaxis_title='Cash Flow ($)',
        template='plotly_white',
        height=400
    )
    
    return fig


def create_npv_sensitivity_chart(result: CapitalBudgetingResult):
    rates = [i * 0.01 for i in range(0, 26)]
    npvs = []
    for rate in rates:
        npv = result.initial_investment
        for i, cf in enumerate(result.cash_flows):
            npv -= cf / ((1 + rate) ** (i + 1))
        npvs.append(-npv)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[r * 100 for r in rates],
        y=npvs,
        mode='lines+markers',
        name='NPV',
        line=dict(color='#3498db', width=2)
    ))
    
    fig.add_hline(
        y=0, 
        line_dash="dash", 
        line_color="red",
        annotation_text="Break-even NPV"
    )
    
    if result.discount_rate:
        fig.add_vline(
            x=result.discount_rate * 100,
            line_dash="dot",
            line_color="green",
            annotation_text=f"Current Rate ({result.discount_rate*100}%)"
        )
    
    fig.update_layout(
        title='NPV Sensitivity to Discount Rate',
        xaxis_title='Discount Rate (%)',
        yaxis_title='NPV ($)',
        template='plotly_white',
        height=400
    )
    
    return fig


def format_currency(value):
    return f"${value:,.2f}" if value else "N/A"


def handle_csv_upload(uploaded_file):
    try:
        df = pd.read_csv(uploaded_file)
        
        required_cols = ['initial_investment', 'discount_rate']
        optional_cols = ['cash_flows', 'year1', 'year2', 'year3', 'year4', 'year5']
        
        if 'initial_investment' not in df.columns or 'discount_rate' not in df.columns:
            st.error("CSV must have 'initial_investment' and 'discount_rate' columns.")
            return None
        
        results = []
        for idx, row in df.iterrows():
            initial = float(row['initial_investment'])
            rate = float(row['discount_rate']) / 100 if float(row['discount_rate']) > 1 else float(row['discount_rate'])
            
            cash_flows = []
            if 'cash_flows' in df.columns:
                try:
                    cf_list = eval(row['cash_flows']) if isinstance(row['cash_flows'], str) else list(row['cash_flows'])
                    cash_flows = [float(x) for x in cf_list]
                except:
                    pass
            
            for col in optional_cols[1:]:
                if col in df.columns and pd.notna(row[col]):
                    cash_flows.append(float(row[col]))
            
            if cash_flows:
                result = st.session_state.agent.analyze(initial, cash_flows, rate)
                results.append({
                    'project': row.get('project_name', row.get('name', f'Project {idx+1}')),
                    'result': result
                })
        
        return results
    except Exception as e:
        st.error(f"Error reading CSV: {str(e)}")
        return None


def main():
    st.title("📊 Capital Budgeting AI Advisor")
    st.markdown("*Powered by intelligent analysis - NPV, IRR, Payback Period & Profitability Index*")
    
    with st.sidebar:
        st.header("📂 Data Upload")
        
        uploaded_file = st.file_uploader(
            "Upload CSV with project data",
            type=['csv'],
            help="CSV should have columns: initial_investment, discount_rate, and cash flows (year1, year2, etc.)"
        )
        
        if uploaded_file:
            with st.expander("📋 CSV Format Guide", expanded=False):
                st.markdown("""
                **Expected CSV Format:**
                ```csv
                project_name,initial_investment,discount_rate,year1,year2,year3,year4,year5
                Project A,100000,10,25000,30000,35000,40000,45000
                Project B,50000,12,15000,18000,20000,22000,25000
                ```
                
                **Or use a single cash_flows column:**
                ```csv
                project_name,initial_investment,discount_rate,cash_flows
                Project A,100000,10,"[25000,30000,35000,40000,45000]"
                ```
                """)
            
            if st.button("📊 Analyze CSV Data", type="primary"):
                results = handle_csv_upload(uploaded_file)
                if results:
                    st.session_state.csv_results = results
                    st.success(f"Analyzed {len(results)} projects!")
                    add_to_chat('user', f"Uploaded and analyzed CSV with {len(results)} projects")
                    add_to_chat('assistant', f"I've analyzed {len(results)} projects from your CSV file. Check the main dashboard for results!")
                    st.rerun()
        
        st.divider()
        st.header("💡 Manual Input")
        
        initial_inv = st.number_input(
            "Initial Investment ($)",
            min_value=0.0,
            value=100000.0,
            step=1000.0,
            help="Enter the initial capital outlay"
        )
        
        num_years = st.number_input(
            "Number of Years",
            min_value=1,
            max_value=30,
            value=5,
            help="Enter the project duration"
        )
        
        cash_flows = []
        for i in range(int(num_years)):
            cf = st.number_input(
                f"Cash Flow Year {i+1} ($)",
                value=25000.0,
                step=1000.0,
                key=f"cf_{i}"
            )
            cash_flows.append(cf)
        
        discount_rate = st.slider(
            "Discount Rate (%)",
            min_value=0.0,
            max_value=30.0,
            value=10.0,
            step=0.5
        ) / 100
        
        if st.button("🔍 Analyze Project", type="primary", use_container_width=True):
            result = st.session_state.agent.analyze(initial_inv, cash_flows, discount_rate)
            st.session_state.current_result = result
            st.session_state.analysis_data = {
                'initial_investment': initial_inv,
                'cash_flows': cash_flows,
                'discount_rate': discount_rate
            }
            
            user_msg = f"Please analyze an investment with initial cost ${initial_inv:,.2f}, annual cash flows of {cash_flows}, and discount rate of {discount_rate*100:.1f}%."
            add_to_chat('user', user_msg)
            add_to_chat('assistant', result.format_result())
            st.rerun()
    
    tab1, tab2, tab3 = st.tabs(["💬 Chat Assistant", "📊 Analysis Dashboard", "📚 Learn"])
    
    with tab1:
        st.subheader("💬 Chat with AI Advisor")
        
        quick_actions = st.container()
        with quick_actions:
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                if st.button("What is NPV?"):
                    add_to_chat('user', "What is NPV?")
                    add_to_chat('assistant', get_definition_response("define npv"))
                    st.rerun()
            with c2:
                if st.button("What is IRR?"):
                    add_to_chat('user', "What is IRR?")
                    add_to_chat('assistant', get_definition_response("define irr"))
                    st.rerun()
            with c3:
                if st.button("What is Payback?"):
                    add_to_chat('user', "What is Payback Period?")
                    add_to_chat('assistant', get_definition_response("define payback"))
                    st.rerun()
            with c4:
                if st.button("What is PI?"):
                    add_to_chat('user', "What is Profitability Index?")
                    add_to_chat('assistant', get_definition_response("define pi"))
                    st.rerun()
        
        st.divider()
        
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.chat_history:
                avatar = "👤" if msg['role'] == 'user' else "🤖"
                with st.chat_message(msg['role'], avatar=avatar):
                    st.markdown(msg['content'])
        
        if prompt := st.chat_input("Ask about capital budgeting analysis, definitions, or interpretations..."):
            add_to_chat('user', prompt)
            
            prompt_lower = prompt.lower()
            
            if any(word in prompt_lower for word in ["define", "definition", "what is", "explain"]):
                response = get_definition_response(prompt)
                add_to_chat('assistant', response)
            elif any(word in prompt_lower for word in ["interpret", "how to", "what do", "meaning"]):
                response = get_definition_response(prompt)
                add_to_chat('assistant', response)
            elif prompt_lower == "help":
                add_to_chat('assistant', get_definition_response("help"))
            elif "all" in prompt_lower or "summary" in prompt_lower:
                add_to_chat('assistant', get_all_definitions())
            else:
                parsed = st.session_state.agent.parse_input(prompt)
                if parsed:
                    required = st.session_state.analysis_data
                    initial = parsed.get('initial_investment', required.get('initial_investment'))
                    cash_flows = parsed.get('cash_flows', required.get('cash_flows'))
                    rate = parsed.get('discount_rate', required.get('discount_rate'))
                    
                    if initial and cash_flows and rate is not None:
                        result = st.session_state.agent.analyze(initial, cash_flows, rate)
                        st.session_state.current_result = result
                        st.session_state.analysis_data = {
                            'initial_investment': initial,
                            'cash_flows': cash_flows,
                            'discount_rate': rate
                        }
                        add_to_chat('assistant', result.format_result())
                    else:
                        missing = []
                        if not initial: missing.append("initial investment")
                        if not cash_flows: missing.append("cash flows")
                        if rate is None: missing.append("discount rate")
                        add_to_chat('assistant', f"I need more information to analyze. Please provide: {', '.join(missing)}. You can use the sidebar to input the data or describe it in natural language (e.g., 'initial investment of $100000, cash flows of 25000, 30000, 35000 for 3 years, discount rate 10%').")
                else:
                    add_to_chat('assistant', get_definition_response("help"))
            
            st.rerun()
    
    with tab2:
        if hasattr(st.session_state, 'csv_results') and st.session_state.csv_results:
            st.subheader("📊 CSV Analysis Results")
            
            for item in st.session_state.csv_results:
                result = item['result']
                st.markdown(f"### {item['project']}")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("NPV", format_currency(result.npv))
                with col2:
                    st.metric("IRR", f"{result.irr*100:.2f}%" if result.irr is not None else "N/A")
                with col3:
                    st.metric("Payback", f"{result.payback_period:.2f} yrs" if result.payback_period else "N/A")
                with col4:
                    rec_color = '#27ae60' if result.recommendation == 'ACCEPT' else '#e74c3c' if result.recommendation == 'REJECT' else '#f39c12'
                    st.markdown(f":{rec_color}[**{result.recommendation}**]")
                
                st.divider()
        
        if st.session_state.current_result:
            result = st.session_state.current_result
            
            rec_color = {
                'ACCEPT': '#27ae60',
                'REJECT': '#e74c3c',
                'REVIEW': '#f39c12'
            }.get(result.recommendation, '#95a5a6')
            
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {rec_color}22, {rec_color}44); 
                        padding: 20px; border-radius: 10px; border-left: 5px solid {rec_color}; 
                        margin-bottom: 20px;">
                <h2 style="color: {rec_color}; margin: 0;">Recommendation: {result.recommendation}</h2>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("NPV", format_currency(result.npv), 
                         delta="Positive" if result.npv > 0 else "Negative")
            with col2:
                st.metric("IRR", f"{result.irr*100:.2f}%" if result.irr is not None else "N/A",
                         delta="Above hurdle" if result.irr and result.irr > result.discount_rate else "Below hurdle")
            with col3:
                st.metric("Payback", f"{result.payback_period:.2f} yrs" if result.payback_period else "N/A")
            with col4:
                st.metric("Profitability Index", f"{result.profitability_index:.4f}",
                         delta="Profitable" if result.profitability_index >= 1 else "Unprofitable")
            
            df_cf = pd.DataFrame({
                'Year': [f'Year {i}' for i in range(len(result.cash_flows) + 1)],
                'Cash Flow': [-result.initial_investment] + result.cash_flows,
                'Cumulative': [-result.initial_investment] + [sum([-result.initial_investment] + result.cash_flows[:i+1]) for i in range(len(result.cash_flows))]
            })
            
            st.divider()
            st.subheader("Cash Flow Table")
            st.dataframe(df_cf, use_container_width=True, hide_index=True)
            
            st.divider()
            st.subheader("📉 Visual Analysis")
            
            chart1, chart2 = st.columns(2)
            with chart1:
                st.plotly_chart(create_cash_flow_chart(result), use_container_width=True)
            with chart2:
                st.plotly_chart(create_npv_sensitivity_chart(result), use_container_width=True)
            
            st.divider()
            st.markdown("### 📝 Analysis Explanation")
            st.markdown(result.explanation)
        else:
            st.info("👈 Use the sidebar to input project data, upload a CSV file, or ask the AI assistant for help!")
    
    with tab3:
        st.header("📚 Capital Budgeting Guide")
        
        for key, info in DEFINITIONS.items():
            with st.expander(f"**{info['name']}**", expanded=False):
                st.markdown(f"""
                **Definition:** {info['definition']}
                
                **Formula:** `{info['formula']}`
                
                **Interpretation:**
                - **Accept:** {info['interpretation']['accept']}
                - **Reject:** {info['interpretation']['reject']}
                
                **Strengths:** {info['strengths']}
                
                **Limitations:** {info['limitations']}
                """)
        
        st.divider()
        st.subheader("🎯 Decision Matrix")
        
        decision_df = pd.DataFrame({
            'Metric': ['NPV', 'IRR', 'Payback Period', 'Profitability Index'],
            'Accept If': ['NPV > 0', 'IRR > Discount Rate', 'Within Project Life', 'PI > 1'],
            'Reject If': ['NPV < 0', 'IRR < Discount Rate', 'Exceeds Project Life', 'PI < 1']
        })
        
        st.table(decision_df)


if __name__ == "__main__":
    main()