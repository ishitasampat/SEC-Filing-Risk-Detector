from difflib import SequenceMatcher
from google import genai
from google.genai import types
import os
import json
from pydantic import BaseModel, Field
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()

# Initialize the Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Define Structured Pydantic Schema for the response
class RiskShiftItem(BaseModel):
    category: str = Field(description="Broad category of risk (e.g. Cybersecurity, Geopolitical, AI & Technology, Regulatory, Macroeconomic, Operational)")
    risk_name: str = Field(description="A brief descriptive title for the risk")
    shift_type: str = Field(description="The nature of the shift: 'New Risk', 'Escalated Risk', 'De-escalated Risk', or 'Wording Shift'")
    severity: str = Field(description="The severity level of this risk: 'Low', 'Medium', 'High', or 'Critical'")
    prev_snippet: str = Field(default="", description="Snippet of the wording in the prior year's filing (leave empty if brand new)")
    curr_snippet: str = Field(default="", description="Snippet of the wording in the current year's filing")
    shift_explanation: str = Field(description="Detailed explanation of what changed in the wording and what management is signaling")
    investor_implication: str = Field(description="The critical takeaway and financial implication for shareholders/investors")

class ExecutiveAuditSummary(BaseModel):
    key_findings: List[str] = Field(description="Top 3-4 bullet points summarizing the most critical risk adjustments made by management")
    overall_risk_trend: str = Field(description="Short paragraph describing whether management is becoming more defensive, expanding into new risk areas (like AI), or downplaying past issues")
    risk_shifts: List[RiskShiftItem] = Field(description="The individual list of analyzed risk shift items")

def diff_paragraphs(prev_text, curr_text):
    """
    Compares two lists of paragraphs and identifies Added, Deleted, or Modified paragraphs.
    Uses SequenceMatcher to detect when a paragraph was modified rather than completely replaced.
    """
    prev_paras = [p.strip() for p in prev_text.splitlines() if p.strip()]
    curr_paras = [p.strip() for p in curr_text.splitlines() if p.strip()]
    
    changes = []
    matched_curr = set()
    
    for prev_idx, prev_p in enumerate(prev_paras):
        best_match_idx = -1
        best_ratio = 0.0
        
        # Look in a local window of 15 paragraphs to keep it fast
        start_search = max(0, prev_idx - 15)
        end_search = min(len(curr_paras), prev_idx + 15)
        
        for curr_idx in range(start_search, end_search):
            if curr_idx in matched_curr:
                continue
            curr_p = curr_paras[curr_idx]
            ratio = SequenceMatcher(None, prev_p, curr_p).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_match_idx = curr_idx
                
        if best_ratio >= 0.96:
            # Paragraph is virtually identical
            matched_curr.add(best_match_idx)
        elif 0.45 <= best_ratio < 0.96:
            # Paragraph is modified
            changes.append({
                "type": "Modified",
                "prev": prev_p,
                "curr": curr_paras[best_match_idx],
                "ratio": best_ratio
            })
            matched_curr.add(best_match_idx)
        else:
            # Paragraph deleted
            changes.append({
                "type": "Deleted",
                "prev": prev_p,
                "curr": ""
            })
            
    # Any unmatched current paragraphs are additions
    for curr_idx, curr_p in enumerate(curr_paras):
        if curr_idx not in matched_curr:
            # Only count as additions if they are long enough to be descriptive text (avoid TOC headers/page junk)
            if len(curr_p) > 80:
                changes.append({
                    "type": "Added",
                    "prev": "",
                    "curr": curr_p
                })
                
    return changes

def run_risk_analysis(prev_risk_text, curr_risk_text, ticker, model_name="gemini-2.5-flash"):
    """
    Compares historical and current Risk Factors, isolates significant changes,
    and runs them through Gemini to generate a structured audit report.
    """
    # Step 1: Run paragraph diffing
    all_changes = diff_paragraphs(prev_risk_text, curr_risk_text)
    
    # Step 2: Filter for significant differences (long additions or notable modifications)
    significant_changes = []
    for c in all_changes:
        if c['type'] == 'Added' and len(c['curr']) > 150:
            significant_changes.append(c)
        elif c['type'] == 'Modified' and c['ratio'] < 0.92:
            significant_changes.append(c)
        elif c['type'] == 'Deleted' and len(c['prev']) > 150:
            # Track deleted risks as well
            significant_changes.append(c)
            
    # Sort changes: Modified first, then Added, then Deleted
    significant_changes.sort(key=lambda x: x['type'])
    
    if not significant_changes:
        return {
            "key_findings": ["No significant changes in risk factor wording detected between filings."],
            "overall_risk_trend": "The company's disclosure team maintained the exact same risk factor documentation as the prior year, indicating no shift in corporate threat posture.",
            "risk_shifts": []
        }
        
    # Format changes to payload (limit to top 25 to protect context limit)
    diff_payload_parts = []
    for idx, c in enumerate(significant_changes[:25]):
        if c['type'] == 'Added':
            diff_payload_parts.append(f"Change #{idx+1} [NEW RISK ADDED]:\n{c['curr']}\n")
        elif c['type'] == 'Modified':
            diff_prompt = f"Change #{idx+1} [RISK REWORDED]:\n"
            diff_prompt += f"  PRIOR YEAR: {c['prev'][:400]}...\n"
            diff_prompt += f"  CURRENT YEAR: {c['curr'][:400]}...\n"
            diff_payload_parts.append(diff_prompt)
        elif c['type'] == 'Deleted':
            diff_payload_parts.append(f"Change #{idx+1} [OLD RISK DELETED/REMOVED]:\n{c['prev']}\n")
            
    diff_payload = "\n".join(diff_payload_parts)
    
    # Step 3: Construct prompt
    prompt = f"""
You are a senior forensic accountant and financial risk auditor specializing in public equity research.
We have extracted the changes in the 'Item 1A. Risk Factors' section of {ticker}'s current and prior year 10-K filings.

Your job is to audit these changes and find the critical shifts in management's risk outlook.
Look for:
- Escalated language: shifting from theoretical concerns ('may experience') to active concerns ('we are experiencing' or 'we suffered').
- Core changes: new regulatory actions, new geopolitical conflicts, or shifts in technology adoption (e.g. AI competition).
- Deceptions or omissions: risks that were quietly deleted.

For each risk shift, summarize:
1. Category & Risk Name
2. Shift Type (New Risk, Escalated Risk, De-escalated Risk, Wording Shift)
3. Severity (Low, Medium, High, Critical)
4. Prior year snippet vs. current year snippet (summarize to key phrases that changed)
5. Explanation of the shift and what management is signaling.
6. Financial/investment implication for shareholders.

Then, compile a high-level executive summary summarizing top findings and overall trends.

Here are the parsed text changes:
{diff_payload}
"""

    # Call Gemini with structured output validation
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ExecutiveAuditSummary,
                temperature=0.2 # Lower temperature for analytical precision
            )
        )
        # Parse the JSON response
        return json.loads(response.text)
    except Exception as e:
        # Fallback in case of model error
        print(f"Gemini API Exception: {e}")
        return {
            "key_findings": ["Failed to parse AI risk audit. Check console logs."],
            "overall_risk_trend": f"Error running analysis: {str(e)}",
            "risk_shifts": []
        }
