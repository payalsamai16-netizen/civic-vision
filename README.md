# CIVIC VISION — Indore
### An AI-Powered Framework for Civic Complaint Prioritization and Emerging Issue Detection

A Python/Streamlit academic prototype tailored to Indore, Madhya Pradesh. The app uses Indore Municipal Corporation (IMC)-style ward labels, local area/landmark examples, and department mappings to demonstrate civic complaint analytics. IMC publicly describes its municipal area as 85 wards and 22 zones; this prototype focuses on ward-level labels. See the [official IMC overview](https://imcindore.mp.gov.in/about).

> **Important data notice:** the 600 included records are synthetic demonstration data, not actual complaints from Indore residents or IMC. Local area names and deliberately created spikes are used for a demo. Do not interpret alerts as verified incidents or official ward statistics. Verify current ward boundaries and department routing with IMC before any operational use.

## Features
- Indore-themed dashboard and complaint registration with ward names for all 85 listed wards.
- Local landmark examples (e.g. Rajwada, Sarafa Bazaar, Vijay Nagar, Palasia, Bhawarkua, AB Road, Annapurna, Sudama Nagar, Sukhliya, Nipania).
- SQLite persistence, unique complaint IDs, optional image upload, complaint status history.
- TF-IDF + Logistic Regression category prediction and held-out evaluation with precision/recall/F1 and confusion matrix.
- Explainable 0–100 priority score using severity, safety risk, similar complaint count, age, and infrastructure impact.
- Emerging-issue detection comparing the latest 14 days with the preceding 28 days, normalized to 14 days.
- Dashboard metrics, category/ward charts, ward-category heatmap, filters, and alert explanations.
- Admin status updates, department assignment, reviewed category, notes, user management, history, CSV exports, and tests.
- Passwords hashed using PBKDF2-HMAC-SHA256 with random salts.

## Run on Windows PowerShell
From the project root (the folder containing `app.py` and `requirements.txt`):
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python scripts/generate_data.py
streamlit run app.py
```
If PowerShell blocks activation, you can temporarily allow scripts in this terminal only with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, or use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe -m streamlit run app.py`.

Python 3.10+ recommended. On macOS/Linux use `python3 -m venv .venv` and `source .venv/bin/activate`.

On first launch, the app creates `data/civic_vision.db` and seeds 600 synthetic complaints. Demo admin credentials are `admin` / `Admin@123`. Change/remove these before deployment. This is a university demo starter, not production-ready authentication: password reset, rate limiting, email verification, stronger session management, and managed persistent storage are not included.

## Tests
```bash
pytest -q
```

## Priority score
- Severity (1–5) × 9
- Safety risk (1–5) × 7
- Similar complaints: up to 10 × 2
- Age: up to 30 days × 0.5
- +10 infrastructure impact for roads, drainage, water supply, and public infrastructure
- Critical ≥78; High ≥60; Medium ≥40; otherwise Low, with a Critical override for severity ≥4 and safety risk ≥5.

This is a transparent configurable heuristic, not an ML risk prediction.

## GitHub
Create a repository called `civic-vision-indore`, extract the ZIP, and upload the contents to the repository root. Or run:
```bash
git init
git add .
git commit -m "Customize Civic Vision for Indore"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/civic-vision-indore.git
git push -u origin main
```
Do not commit the local database, uploaded files, credentials, or secrets; `.gitignore` excludes the database and uploads.

## Streamlit Community Cloud deployment
1. Push the repository to GitHub.
2. Create an app in Streamlit Community Cloud and choose repository, branch `main`, and main file `app.py`.
3. Deploy; dependencies are installed from `requirements.txt`.
4. Local SQLite storage may reset after a rebuild/restart on hosted platforms. Use managed persistent storage for real deployment.
5. Never expose the demo admin password publicly.

## Limitations
- Synthetic records and model scores do not demonstrate real-world performance.
- Ward labels are provided for local context; no invented coordinates or live map are included.
- The app is not connected to IMC systems or a live complaint API.
- Images are stored locally and are not classified or virus-scanned.
- Before real deployment, add stronger account security, persistent managed storage, verified department routing, privacy controls, and validation with IMC.

## Indore ward map and zone analytics

The **Indore Ward Map & Zones** navigation page uses the published Indore 2024 ward-boundary GeoJSON layer from bharatlas / OpenCity. The app fetches and caches the GeoJSON at runtime; internet access is required to draw the geographic boundaries. If the layer is unavailable, the page explicitly falls back to a non-geographic ward chart rather than inventing boundaries.

- Boundary viewer and source metadata: https://bharatlas.com/view/wards_indore
- Government of Madhya Pradesh / District Indore GIS portal: https://indore.nic.in/en/indore-gis/
- IMC governance overview (22 zones, 85 wards): https://imcindore.mp.gov.in/about
- The ward-boundary dataset is listed under the Open Data Commons Open Database License (ODbL-1.0). Preserve attribution and comply with the license if redistributing derived data.

**Zone mapping limitation:** the ward polygon layer does not itself establish current ward-to-zone assignments. The app therefore does not fabricate them. To enable zone charts, obtain a current official mapping from IMC and upload a CSV with columns `ward_number`, `zone_number`, and `zone_name` (ward numbers 1–85, zone numbers 1–22). A blank template is available in `data/indore_ward_zone_mapping_template.csv` and from the page. Never treat synthetic complaint records as real IMC data.
