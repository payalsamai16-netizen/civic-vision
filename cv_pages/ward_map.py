"""Indore ward boundary map and zone analytics.

Ward boundaries are fetched from the OpenCity-derived bharatlas Indore 2024
ward layer. Zone membership is intentionally not fabricated: upload a verified
ward-to-zone CSV from IMC to enable zone-level aggregation.
"""
from io import StringIO
import re
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

from services.analytics import get_complaints
from config import WARD_NAMES

GEOJSON_URL = "https://pub-0429b8e3b5a946e69ea007df844a6f1c.r2.dev/admin/wards-indore/wards_indore.geojson"
GEOJSON_SOURCE = "Bharatlas / OpenCity, Indore Municipal Corporation ward boundaries (2024 delimitation; snapshot 2026-05-26), ODbL-1.0"
INDORE_CENTER = {"lat": 22.7196, "lon": 75.8577}


def ward_number(value):
    """Extract the ward number from app labels such as 'Ward 05 - Raj Nagar'."""
    match = re.search(r"ward\s*0*(\d{1,2})", str(value), flags=re.I)
    return int(match.group(1)) if match else None


def _feature_ward_number(properties):
    """Infer the numeric ward field from common GIS property naming styles."""
    if not isinstance(properties, dict):
        return None
    candidates = sorted(properties.items(), key=lambda item: (0 if any(k in item[0].lower() for k in ("ward", "number", "no")) else 1, item[0]))
    for key, value in candidates:
        key_l = key.lower()
        if not any(term in key_l for term in ("ward", "number", "no", "code", "id")):
            continue
        try:
            n = int(float(str(value).strip()))
            if 1 <= n <= 85:
                return n
        except (TypeError, ValueError):
            continue
    for _, value in candidates:
        try:
            n = int(float(str(value).strip()))
            if 1 <= n <= 85:
                return n
        except (TypeError, ValueError):
            continue
    return None


@st.cache_data(ttl=3600, show_spinner=False)
def load_ward_geojson():
    response = requests.get(GEOJSON_URL, timeout=12, headers={"User-Agent": "CivicVision-Indore/1.0"})
    response.raise_for_status()
    geojson = response.json()
    if geojson.get("type") != "FeatureCollection" or not geojson.get("features"):
        raise ValueError("Ward boundary source did not return a valid GeoJSON FeatureCollection.")
    features = []
    for feature in geojson["features"]:
        props = dict(feature.get("properties") or {})
        number = _feature_ward_number(props)
        if number is None:
            continue
        props["cv_ward_no"] = str(number)
        props["cv_ward_label"] = f"Ward {number:02d} — {WARD_NAMES[number - 1]}"
        feature = dict(feature)
        feature["properties"] = props
        features.append(feature)
    if len(features) < 70:
        raise ValueError(f"Only {len(features)} ward polygons could be identified; map is withheld rather than showing a potentially incorrect join.")
    return {"type": "FeatureCollection", "features": features}


def _complaint_ward_stats(df):
    if df.empty:
        return pd.DataFrame(columns=["ward_no", "ward_label", "complaints", "critical_high", "pending", "resolved", "resolution_rate"])
    data = df.copy()
    data["ward_no"] = data["ward"].map(ward_number)
    data = data[data["ward_no"].notna()].copy()
    data["ward_no"] = data["ward_no"].astype(int)
    grouped = data.groupby("ward_no").agg(
        complaints=("id", "count"),
        critical_high=("priority", lambda s: s.isin(["Critical", "High"]).sum()),
        pending=("status", lambda s: (s != "Resolved").sum()),
        resolved=("status", lambda s: (s == "Resolved").sum()),
    ).reset_index()
    grouped["resolution_rate"] = (grouped["resolved"] / grouped["complaints"] * 100).round(1)
    grouped["ward_label"] = grouped["ward_no"].map(lambda n: f"Ward {n:02d} — {WARD_NAMES[n - 1]}")
    return grouped


def _read_zone_mapping(upload):
    """Validate uploaded CSV; expected columns: ward_number, zone_number, zone_name."""
    if upload is None:
        return None, "Upload a verified IMC ward-to-zone CSV to enable zone analytics."
    try:
        mapping = pd.read_csv(upload)
        mapping.columns = [str(c).strip().lower() for c in mapping.columns]
        required = {"ward_number", "zone_number", "zone_name"}
        missing = required - set(mapping.columns)
        if missing:
            return None, "Missing required columns: " + ", ".join(sorted(missing))
        mapping = mapping[["ward_number", "zone_number", "zone_name"]].copy()
        mapping["ward_number"] = pd.to_numeric(mapping["ward_number"], errors="coerce")
        mapping["zone_number"] = pd.to_numeric(mapping["zone_number"], errors="coerce")
        mapping["zone_name"] = mapping["zone_name"].astype(str).str.strip()
        mapping = mapping.dropna(subset=["ward_number", "zone_number"])
        mapping["ward_number"] = mapping["ward_number"].astype(int)
        mapping["zone_number"] = mapping["zone_number"].astype(int)
        mapping = mapping[(mapping["ward_number"].between(1, 85)) & (mapping["zone_number"].between(1, 22)) & (mapping["zone_name"] != "")]
        if mapping["ward_number"].duplicated().any():
            return None, "Each ward number must appear only once in the mapping."
        if mapping.empty:
            return None, "No valid ward-to-zone rows were found."
        return mapping, f"Loaded {len(mapping)} verified ward assignment(s). Check the source and effective date before relying on the results."
    except Exception as exc:
        return None, f"Could not read the mapping CSV: {exc}"


def render_ward_map(user):
    st.markdown('<div class="cv-header"><h1>Indore Ward Map & Zone Analytics</h1><p>Geographic ward boundaries with complaint metrics and a verification-first zone workflow.</p></div>', unsafe_allow_html=True)
    df = get_complaints()
    stats = _complaint_ward_stats(df)
    if df.empty:
        st.info("No complaint records are available yet.")

    st.subheader("Ward boundary map")
    st.caption(f"Boundary source: {GEOJSON_SOURCE}. Complaint counts are from the app database; starter records are synthetic and are not live IMC reports.")
    with st.spinner("Loading published Indore ward boundaries..."):
        try:
            geojson = load_ward_geojson()
            map_df = pd.DataFrame({"ward_no": range(1, 86)})
            map_df["ward_no"] = map_df["ward_no"].astype(int)
            map_df = map_df.merge(stats, on="ward_no", how="left")
            map_df["complaints"] = map_df["complaints"].fillna(0).astype(int)
            map_df["critical_high"] = map_df["critical_high"].fillna(0).astype(int)
            map_df["pending"] = map_df["pending"].fillna(0).astype(int)
            map_df["ward_label"] = map_df["ward_label"].fillna(map_df["ward_no"].map(lambda n: f"Ward {n:02d} — {WARD_NAMES[n-1]}"))
            metric = st.selectbox("Color wards by", ["Total complaints", "Critical / High complaints", "Pending complaints", "Resolution rate (%)"])
            value_col = {"Total complaints": "complaints", "Critical / High complaints": "critical_high", "Pending complaints": "pending", "Resolution rate (%)": "resolution_rate"}[metric]
            if value_col not in map_df:
                map_df[value_col] = 0
            map_df[value_col] = pd.to_numeric(map_df[value_col], errors="coerce").fillna(0)
            fig = px.choropleth_mapbox(
                map_df, geojson=geojson, locations=map_df["ward_no"].astype(str), featureidkey="properties.cv_ward_no",
                color=value_col, hover_name="ward_label",
                hover_data={"complaints": True, "critical_high": True, "pending": True, "resolution_rate": True, "ward_no": False},
                center=INDORE_CENTER, zoom=10.2, mapbox_style="open-street-map",
                color_continuous_scale="Blues", opacity=0.68,
                labels={"complaints": "Complaints", "critical_high": "Critical / High", "pending": "Pending", "resolution_rate": "Resolution rate (%)", value_col: metric},
            )
            fig.update_layout(margin={"r": 0, "t": 5, "l": 0, "b": 0}, height=620)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Boundary layer: Indore 2024 delimitation. Ward names in the application are display labels; verify current official naming/numbering with IMC before operational use.")
        except Exception as exc:
            st.warning("The published ward boundary layer could not be loaded in this session. No guessed polygons are shown.")
            st.caption(f"Technical detail: {exc}")
            if not stats.empty:
                fallback = stats.sort_values("complaints", ascending=False)
                st.plotly_chart(px.bar(fallback, x="ward_label", y="complaints", title="Ward complaint distribution (non-geographic fallback)", labels={"ward_label": "Ward", "complaints": "Complaints"}), use_container_width=True)
            st.markdown(f"Official district GIS portal: https://indoregis.mp.gov.in/ · Published ward layer: https://bharatlas.com/view/wards_indore")

    st.divider()
    st.subheader("Zone-wise analytics")
    st.info("IMC reports 22 municipal zones and 85 wards. The published ward boundary layer does not itself establish the current ward-to-zone assignments, so this page does not guess zone membership. Upload a verified mapping from an IMC source to activate zone-level statistics.")
    template = pd.DataFrame(columns=["ward_number", "zone_number", "zone_name"])
    st.download_button("Download ward-to-zone CSV template", template.to_csv(index=False).encode("utf-8"), "indore_ward_zone_mapping_template.csv", "text/csv")
    upload = st.file_uploader("Upload verified IMC ward-to-zone mapping CSV", type=["csv"], help="Required columns: ward_number (1–85), zone_number (1–22), zone_name. Do not upload an estimated or guessed mapping.")
    mapping, message = _read_zone_mapping(upload)
    if mapping is None:
        st.caption(message)
        st.metric("Official IMC zones", "22")
        st.metric("Wards in published boundary layer", "85")
        st.caption("Zone charts remain disabled until a verified mapping is supplied.")
    else:
        st.success(message)
        if not stats.empty:
            zone_df = stats.merge(mapping, left_on="ward_no", right_on="ward_number", how="inner")
            if zone_df.empty:
                st.warning("The mapping did not match any complaint ward numbers.")
            else:
                zone_summary = zone_df.groupby(["zone_number", "zone_name"], as_index=False).agg(
                    wards_mapped=("ward_no", "nunique"), complaints=("complaints", "sum"),
                    critical_high=("critical_high", "sum"), pending=("pending", "sum"), resolved=("resolved", "sum"),
                )
                zone_summary["resolution_rate"] = (zone_summary["resolved"] / zone_summary["complaints"].replace(0, pd.NA) * 100).fillna(0).round(1)
                a, b = st.columns(2)
                a.plotly_chart(px.bar(zone_summary.sort_values("complaints", ascending=False), x="zone_name", y="complaints", title="Complaints by municipal zone", labels={"zone_name": "Zone", "complaints": "Complaints"}), use_container_width=True)
                b.plotly_chart(px.bar(zone_summary.sort_values("critical_high", ascending=False), x="zone_name", y="critical_high", title="Critical / high complaints by zone", labels={"zone_name": "Zone", "critical_high": "Critical / High"}), use_container_width=True)
                st.dataframe(zone_summary.sort_values("complaints", ascending=False), use_container_width=True, hide_index=True)
                st.download_button("Export zone analytics CSV", zone_summary.to_csv(index=False).encode("utf-8"), "indore_zone_analytics.csv", "text/csv")
        st.caption("Zone figures reflect the uploaded mapping and current complaint database. Synthetic demo records remain synthetic.")

    if not stats.empty:
        st.subheader("Ward performance table")
        st.dataframe(stats.sort_values("complaints", ascending=False), use_container_width=True, hide_index=True)
