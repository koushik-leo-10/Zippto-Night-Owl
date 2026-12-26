"""Zippto Night Owl dashboard. Run with streamlit run app.py."""
from dataclasses import replace
import os
from urllib.parse import urlparse
import pandas as pd
import streamlit as st
from data_access import DATA, LAUNCH, Filters, load_bundle, apply_filters
import views

st.set_page_config(page_title="Zippto Night Owl",page_icon="🌙",layout="wide")

def _get_powerbi_url():
    """Return a validated HTTPS Power BI report URL from env or Streamlit secrets."""
    raw = os.getenv("POWER_BI_REPORT_URL", "").strip()
    if not raw:
        try:
            raw = str(st.secrets.get("POWER_BI_REPORT_URL", "")).strip()
        except Exception:
            raw = ""
    if not raw:
        return ""
    parsed = urlparse(raw)
    if parsed.scheme == "https" and parsed.netloc:
        return raw
    return ""

@st.cache_data(show_spinner="Loading validated data…")
def bundle():
    return load_bundle()

@st.cache_data
def validated_results():
    return pd.read_csv(DATA/"experiment_results.csv")

orders, users, overhead, meta = bundle()
cities = sorted(users.city.unique().tolist())
weeks = sorted(orders.week.unique().tolist())
bands = [f"{h:02d}-{h+3:02d}" for h in range(0,24,4)]
groups = ["control","free_delivery"]
periods = ["Day","Night"]

st.title("🌙 Zippto Night Owl")
st.caption("Business intelligence · IST · INR")
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Page",["Executive Overview","Order and Revenue Analysis","Profitability Analysis",
        "Customer Behaviour","Delivery Operations","Experiment Analysis"])
    st.divider()
    st.header("Filters")
    if st.button("Reset filters",width="stretch"):
        for key in ["cities","weeks","dates","bands","periods","groups","profit_city","profit_band"]:
            st.session_state.pop(key,None)
        st.rerun()
    selected_cities = st.multiselect("City",cities,default=cities,key="cities")
    selected_weeks = st.multiselect("Week",weeks,default=weeks,key="weeks",
        help="Dataset weeks run from 3 August 2026. Week 9 begins at launch.")
    dates = st.date_input("Date range (IST)",value=(LAUNCH.date(),pd.Timestamp(meta["date_max"]).date()),
        min_value=pd.Timestamp(meta["date_min"]).date(),max_value=pd.Timestamp(meta["date_max"]).date(),key="dates")
    selected_bands = st.multiselect("Hour band (IST)",bands,default=bands,key="bands")
    selected_periods = st.multiselect("Night versus day",periods,default=periods,key="periods")
    selected_groups = st.multiselect("Experiment group",groups,default=groups,key="groups",
        format_func=lambda x:"Free delivery" if x=="free_delivery" else "Control")
    pbi_url = _get_powerbi_url()
    if pbi_url:
        st.divider()
        st.link_button("Open Power BI Report", pbi_url, width="stretch")

if not isinstance(dates,(tuple,list)) or len(dates)!=2:
    st.info("Select a start and end date to continue.")
    st.stop()
if not all([selected_cities,selected_weeks,selected_bands,selected_periods,selected_groups]):
    st.info("Select at least one value in each filter.")
    st.stop()

filters = Filters(tuple(selected_cities),tuple(selected_weeks),pd.Timestamp(dates[0]),pd.Timestamp(dates[1]),
                  tuple(selected_bands),tuple(selected_periods),tuple(selected_groups))
f = apply_filters(orders,filters)
h = apply_filters(overhead,filters)
st.caption(f"Showing {len(f):,} delivered orders · {filters.start.date()} to {filters.end.date()}")
if filters.start<LAUNCH:
    st.info("Before launch, experiment labels are retrospective and the cost-sheet rates are applied as a historical comparison.")
if f.empty and h.empty and page!="Experiment Analysis":
    st.info("No orders or allocated store costs match these filters.")
    st.stop()

routes = {"Executive Overview":views.executive,"Order and Revenue Analysis":views.revenue,
          "Profitability Analysis":views.profitability,"Customer Behaviour":views.customers,
          "Delivery Operations":views.operations}
if page in routes:
    routes[page](f,h)
else:
    # Keep both arms when calculating the common fixed-cost allocation.
    if filters.end < LAUNCH:
        st.info("Experiment analysis begins on 28 September 2026. Select a date range containing the launch period.")
        st.stop()
    post_filters = replace(filters,start=max(filters.start,LAUNCH))
    ef = apply_filters(orders,post_filters,include_groups=False)
    eh = apply_filters(overhead,post_filters,include_groups=False)
    eligible = users.loc[users.city.isin(selected_cities)]
    full_scope = (set(selected_cities)==set(cities) and set(selected_groups)==set(groups)
        and set(selected_periods)==set(periods) and set(selected_bands)==set(bands)
        and filters.start<=LAUNCH and filters.end>=pd.Timestamp(meta["date_max"])
        and set(selected_weeks)==set(weeks))
    views.experiment(ef,eh,eligible,selected_groups,validated_results() if full_scope else None,full_scope)

st.divider()
st.caption("Night 00:00–03:59 IST · Week 9 starts 28 September 2026 · "
           "Overview costs follow store-night order allocation. Experiment comparisons use equal cost per assigned user.")
