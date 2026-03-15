#!/usr/bin/env python3
import os
import json
from datetime import datetime
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

print("\n" + "="*80)
print("AUTONOMOUS CONTRACT MONITOR SYSTEM")
print("="*80)

def call_llm(prompt: str) -> str:
    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "HTTP-Referer": "https://contract-intelligence.local",
        },
        json={
            "model": "claude-3.5-sonnet",
            "messages": [{"role": "user", "content": prompt}],
        }
    )
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    return ""

def scan_contracts_folder(folder_path: str) -> list:
    folder = Path(folder_path)
    if not folder.exists():
        print(f"ERROR: Folder not found: {folder_path}")
        return []
    
    print(f"\n[SCANNING] {folder_path}")
    contracts = list(folder.glob("*.txt"))
    print(f"Found {len(contracts)} contracts")
    return contracts

def analyze_single_contract(filepath: str) -> dict:
    filename = Path(filepath).name
    print(f"\n[ANALYZING] {filename}")
    
    with open(filepath, 'r') as f:
        contract_text = f.read()
    
    print("  [Agent 1] Extracting key terms...")
    prompt1 = f"""Extract from this contract: supplier, customer, expiration_date, annual_cost, key_products, exclusivity, termination_for_convenience
    
Return ONLY JSON:
{{"supplier": "...", "customer": "...", "expiration_date": "...", "annual_cost": "...", "key_products": "...", "exclusivity": "...", "termination_for_convenience": "..."}}

Contract:
{contract_text[:2000]}"""
    
    metadata = call_llm(prompt1)
    try:
        metadata = json.loads(metadata)
    except:
        metadata = {"error": "parse failed"}
    
    print("  [Agent 2] Analyzing risks...")
    prompt2 = f"""Analyze for risks: {json.dumps(metadata)}
    
Return ONLY JSON:
{{"risk_level": "HIGH/MEDIUM/LOW", "top_risks": ["risk1", "risk2"], "expiration_urgency": "..."}}

Contract excerpt:
{contract_text[:1500]}"""
    
    risks = call_llm(prompt2)
    try:
        risks = json.loads(risks)
    except:
        risks = {"risk_level": "UNKNOWN"}
    
    print("  ✓ Analysis complete")
    
    return {
        "filename": filename,
        "metadata": metadata,
        "risks": risks,
    }

def main():
    contracts_folder = Path.cwd() / "contracts_demo"
    contract_files = scan_contracts_folder(str(contracts_folder))
    
    if not contract_files:
        print("No contracts found in contracts_demo folder")
        return
    
    all_results = []
    for contract_file in contract_files:
        result = analyze_single_contract(str(contract_file))
        all_results.append(result)
    
    print("\n" + "="*80)
    print("EXECUTIVE DASHBOARD")
    print("="*80)
    
    for result in all_results:
        print(f"\n### {result['metadata'].get('supplier', 'Unknown')}")
        print(f"Risk Level: {result['risks'].get('risk_level', 'UNKNOWN')}")
        if result['risks'].get('top_risks'):
            for risk in result['risks']['top_risks']:
                print(f"  - {risk}")
    
    output_file = f"contract_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n✓ Analysis saved to: {output_file}")
    print("="*80)

if __name__ == "__main__":
    main()
