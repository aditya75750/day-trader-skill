# NSE/BSE dashboard setup

Install in Windows PowerShell from the repository root:
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    py -3.11 -m pip install --upgrade pip
    py -3.11 -m pip install -r requirements-dashboard.txt

Set token locally only:
    $env:UPSTOX_ACCESS_TOKEN = "PASTE_TOKEN_LOCALLY"
Never paste the token into ChatGPT, source files, screenshots, commits or GitHub. Use a valid exchange-specific instrument key from the Upstox instrument master.

Verify:
    py -3.11 scripts\verify_upstox.py --instrument-key "NSE_EQ|INE848E01016"

Launch:
    py -3.11 -m streamlit run dashboard.py

Offline tests:
    py -3.11 -m unittest discover -s tests -v

Adapter tests mock HTTP. Live verification is not claimed until the verify command succeeds with your own access token. This is private read-only research software; no order, funds or portfolio endpoints exist. Check current provider entitlements and usage policy.
