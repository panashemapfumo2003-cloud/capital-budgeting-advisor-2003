import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Optional
import re


@dataclass
class CapitalBudgetingResult:
    initial_investment: float
    cash_flows: List[float]
    discount_rate: float
    payback_period: Optional[float]
    npv: float
    irr: Optional[float]
    profitability_index: float
    recommendation: str
    explanation: str
    
    def format_result(self) -> str:
        irr_display = f"{self.irr*100:.2f}%" if self.irr is not None else "Not calculable"
        pp_display = f"{self.payback_period:.2f} years" if self.payback_period is not None else "Exceeds project life"
        
        return f"""
## Capital Budgeting Analysis Results

### Key Metrics

| Metric | Value | Decision |
|--------|-------|----------|
| **Initial Investment** | ${self.initial_investment:,.2f} | - |
| **Discount Rate** | {self.discount_rate*100:.1f}% | - |
| **Payback Period** | {pp_display} | {'✓' if self.payback_period and self.payback_period <= len(self.cash_flows) else '✗'} |
| **NPV** | ${self.npv:,.2f} | {'✓' if self.npv > 0 else '✗'} |
| **IRR** | {irr_display} | {'✓' if self.irr and self.irr > self.discount_rate else '✗'} |
| **Profitability Index** | {self.profitability_index:.4f} | {'✓' if self.profitability_index >= 1 else '✗'} |

### Recommendation: **{self.recommendation}**

{self.explanation}
"""


class CapitalBudgetingAgent:
    
    def __init__(self):
        self.name = "Capital Budgeting Advisor"
        self.version = "1.0"
    
    def calculate_payback_period(self, initial_investment: float, cash_flows: List[float]) -> Optional[float]:
        cumulative = 0
        for i, cf in enumerate(cash_flows):
            cumulative += cf
            if cumulative >= initial_investment:
                partial = (initial_investment - (cumulative - cf)) / cf
                return i + partial
        return None
    
    def calculate_npv(self, initial_investment: float, cash_flows: List[float], discount_rate: float) -> float:
        npv = -initial_investment
        for i, cf in enumerate(cash_flows):
            npv += cf / ((1 + discount_rate) ** (i + 1))
        return npv
    
    def calculate_irr(self, initial_investment: float, cash_flows: List[float], max_iterations: int = 1000, tol: float = 1e-6) -> Optional[float]:
        cash_flows_with_initial = [-initial_investment] + cash_flows
        n = len(cash_flows_with_initial)
        
        def npv_func(rate):
            return sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cash_flows_with_initial))
        
        low, high = -0.99, 10.0
        for _ in range(max_iterations):
            mid = (low + high) / 2
            npv_mid = npv_func(mid)
            if abs(npv_mid) < tol:
                return mid
            elif npv_func(low) * npv_mid < 0:
                high = mid
            else:
                low = mid
        return None
    
    def calculate_profitability_index(self, initial_investment: float, cash_flows: List[float], discount_rate: float) -> float:
        pv_of_cash_flows = sum(cf / ((1 + discount_rate) ** (i + 1)) for i, cf in enumerate(cash_flows))
        return pv_of_cash_flows / initial_investment if initial_investment > 0 else 0
    
    def generate_recommendation(self, result: CapitalBudgetingResult) -> tuple:
        scores = 0
        reasons = []
        
        if result.npv > 0:
            scores += 1
            reasons.append(f"NPV is positive (${result.npv:,.2f}), indicating value creation")
        else:
            scores -= 1
            reasons.append(f"NPV is negative (${result.npv:,.2f}), indicating value destruction")
        
        if result.irr is not None and result.irr > result.discount_rate:
            scores += 1
            reasons.append(f"IRR ({result.irr*100:.2f}%) exceeds discount rate ({result.discount_rate*100:.1f}%)")
        else:
            scores -= 1
            irr_str = f"{result.irr*100:.2f}%" if result.irr is not None else "N/A"
            reasons.append(f"IRR ({irr_str}) does not exceed discount rate")
        
        if result.payback_period is not None:
            if result.payback_period <= len(result.cash_flows):
                scores += 1
                reasons.append(f"Payback period ({result.payback_period:.2f} years) is within project life")
            else:
                scores -= 1
                reasons.append(f"Payback period ({result.payback_period:.2f} years) exceeds project life")
        
        if result.profitability_index >= 1:
            scores += 1
            reasons.append(f"PI ({result.profitability_index:.2f}) >= 1, every dollar invested returns ${result.profitability_index:.2f}")
        else:
            scores -= 1
            reasons.append(f"PI ({result.profitability_index:.2f}) < 1, value destroyed per dollar invested")
        
        if scores >= 2:
            recommendation = "ACCEPT"
            final_recommendation = "Based on the analysis, I recommend ACCEPTING this project."
        elif scores <= -2:
            recommendation = "REJECT"
            final_recommendation = "Based on the analysis, I recommend REJECTING this project."
        else:
            recommendation = "REVIEW"
            final_recommendation = "Based on the analysis, this project requires further REVIEW before decision."
        
        explanation = "\n".join([f"- {r}" for r in reasons])
        full_explanation = f"{final_recommendation}\n\nDetailed Analysis:\n{explanation}"
        
        return recommendation, full_explanation
    
    def analyze(
        self,
        initial_investment: float,
        cash_flows: List[float],
        discount_rate: float
    ) -> CapitalBudgetingResult:
        
        payback = self.calculate_payback_period(initial_investment, cash_flows)
        npv = self.calculate_npv(initial_investment, cash_flows, discount_rate)
        irr = self.calculate_irr(initial_investment, cash_flows)
        pi = self.calculate_profitability_index(initial_investment, cash_flows, discount_rate)
        recommendation, explanation = self.generate_recommendation(
            CapitalBudgetingResult(
                initial_investment=initial_investment,
                cash_flows=cash_flows,
                discount_rate=discount_rate,
                payback_period=payback,
                npv=npv,
                irr=irr,
                profitability_index=pi,
                recommendation="",
                explanation=""
            )
        )
        
        return CapitalBudgetingResult(
            initial_investment=initial_investment,
            cash_flows=cash_flows,
            discount_rate=discount_rate,
            payback_period=payback,
            npv=npv,
            irr=irr,
            profitability_index=pi,
            recommendation=recommendation,
            explanation=explanation
        )
    
    def parse_input(self, user_input: str) -> Optional[Dict]:
        patterns = {
            'initial': r'(?:initial|investment|cost)\s*(?:of|:)?\s*\$?([\d,]+(?:\.\d{2})?)',
            'rate': r'(?:rate|discount|interest)\s*(?:of|:)?\s*(\d+(?:\.\d+)?)\s*%?',
            'cash_flows': r'(?:cash\s*flows?|cf|cash)\s*(?:of|:)?\s*(.+)',
            'years': r'(\d+)\s*(?:years?|yrs?)',
        }
        
        result = {}
        
        initial_match = re.search(patterns['initial'], user_input.lower())
        if initial_match:
            result['initial_investment'] = float(initial_match.group(1).replace(',', ''))
        
        rate_match = re.search(patterns['rate'], user_input.lower())
        if rate_match:
            rate = float(rate_match.group(1))
            result['discount_rate'] = rate / 100 if rate <= 1 else rate / 100
        
        cf_match = re.search(patterns['cash_flows'], user_input.lower())
        if cf_match:
            cf_text = cf_match.group(1)
            numbers = re.findall(r'[\d,]+(?:\.\d+)?', cf_text)
            if numbers:
                result['cash_flows'] = [float(n.replace(',', '')) for n in numbers]
        
        return result if result else None
