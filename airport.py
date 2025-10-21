import streamlit as st
import pandas as pd
import re

# -----------------------
# Canada Mappings
# -----------------------
canada_postal_map = {
    'A': 'NL', 'B': 'NS', 'C': 'PE', 'E': 'NB', 'G': 'QC', 'H': 'QC', 'J': 'QC',
    'K': 'ON', 'L': 'ON', 'M': 'ON', 'N': 'ON', 'P': 'ON', 'R': 'MB', 'S': 'SK',
    'T': 'AB', 'V': 'BC', 'Y': 'YT', 'X': 'NT/NU'
}

canada_airports = {
    'BC': 'YVR', 'AB': 'YYC', 'SK': 'YXE', 'MB': 'YWG', 'ON': 'YYZ', 'QC': 'YUL',
    'NB': 'YFC', 'NS': 'YHZ', 'PE': 'YYG', 'NL': 'YYT', 'NT/NU': 'YZF', 'YT': 'YXY'
}

# -----------------------
# USA Mappings
# -----------------------
usa_airports = {
    'AL': 'BHM', 'AK': 'ANC', 'AZ': 'PHX', 'AR': 'LIT', 'CA': 'LAX', 'CO': 'DEN',
    'CT': 'BDL', 'DE': 'ILG', 'FL': 'MIA', 'GA': 'ATL', 'HI': 'HNL', 'ID': 'BOI',
    'IL': 'ORD', 'IN': 'IND', 'IA': 'DSM', 'KS': 'ICT', 'KY': 'SDF', 'LA': 'MSY',
    'ME': 'PWM', 'MD': 'BWI', 'MA': 'BOS', 'MI': 'DTW', 'MN': 'MSP', 'MS': 'JAN',
    'MO': 'STL', 'MT': 'BIL', 'NE': 'OMA', 'NV': 'LAS', 'NH': 'MHT', 'NJ': 'EWR',
    'NM': 'ABQ', 'NY': 'JFK', 'NC': 'CLT', 'ND': 'FAR', 'OH': 'CLE', 'OK': 'OKC',
    'OR': 'PDX', 'PA': 'PHL', 'RI': 'PVD', 'SC': 'CHS', 'SD': 'FSD', 'TN': 'BNA',
    'TX': 'DFW', 'UT': 'SLC', 'VT': 'BTV', 'VA': 'IAD', 'WA': 'SEA', 'WV': 'CRW',
    'WI': 'MKE', 'WY': 'JAC'
}

usa_zip_ranges = {
    'AL': [(35000, 36999)], 'AK': [(99500, 99999)], 'AZ': [(85000, 86599)],
    'AR': [(71600, 72999)], 'CA': [(90000, 96199)], 'CO': [(80000, 81699)],
    'CT': [(6000, 6999)], 'DE': [(19700, 19999)], 'FL': [(32000, 34999)],
    'GA': [(30000, 31999), (39800, 39999)], 'HI': [(96700, 96899)], 'ID': [(83200, 83899)],
    'IL': [(60000, 62999)], 'IN': [(46000, 47999)], 'IA': [(50000, 52899)],
    'KS': [(66000, 67999)], 'KY': [(40000, 42799)], 'LA': [(70000, 71499)],
    'ME': [(3900, 4999)], 'MD': [(20600, 21999)], 'MA': [(1000, 2799), (5500, 5599)],
    'MI': [(48000, 49999)], 'MN': [(55000, 56799)], 'MS': [(38600, 39799)],
    'MO': [(63000, 65999)], 'MT': [(59000, 59999)], 'NE': [(68000, 69399)],
    'NV': [(88900, 89899)], 'NH': [(3000, 3899)], 'NJ': [(7000, 8999)],
    'NM': [(87000, 88499)], 'NY': [(10000, 14999)], 'NC': [(27000, 28999)],
    'ND': [(58000, 58899)], 'OH': [(43000, 45999)], 'OK': [(73000, 74999)],
    'OR': [(97000, 97999)], 'PA': [(15000, 19699)], 'RI': [(2800, 2999)],
    'SC': [(29000, 29999)], 'SD': [(57000, 57799)], 'TN': [(37000, 38599)],
    'TX': [(75000, 79999), (88500, 88599)], 'UT': [(84000, 84799)], 'VT': [(5000, 5999)],
    'VA': [(20100, 24699)], 'WA': [(98000, 99499)], 'WV': [(24700, 26899)],
    'WI': [(53000, 54999)], 'WY': [(82000, 83199)]
}

# -----------------------
# Streamlit App
# -----------------------

st.title("🛩️ Warehouse Tools")

st.header("1️⃣ Postal/ZIP Code → State & Airport Code")
st.write("Paste Canadian postal codes or U.S. ZIP codes (one per line or separated by commas).")

postal_input = st.text_area("Enter postal/ZIP codes:")

def detect_country_and_state(code):
    text = re.sub(r'[^A-Z0-9]', '', code.strip().upper())

    if re.match(r'^[A-Z]\d', text):  # Canada
        province = canada_postal_map.get(text[0], "Unknown")
        airport = canada_airports.get(province, "Unknown")
        return "Canada", province, airport

    elif re.match(r'^\d{5}', text):  # USA
        zip_code = int(text[:5])
        state = "Unknown"
        for s, ranges in usa_zip_ranges.items():
            if any(low <= zip_code <= high for low, high in ranges):
                state = s
                break
        airport = usa_airports.get(state, "Unknown")
        return "USA", state, airport

    return "Invalid", "Invalid", "Invalid"

if postal_input:
    codes = [c.strip() for c in re.split(r'[,\n]+', postal_input) if c.strip()]
    results = [
        {"Input": code, "Country": c, "State/Province": s, "Airport Code": a}
        for code in codes
        for c, s, a in [detect_country_and_state(code)]
    ]

    df = pd.DataFrame(results)
    st.dataframe(df, use_container_width=True)

    csv_data = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download Postal Results (CSV)", csv_data, "postal_airport_mapping.csv", "text/csv")

# -----------------------
# 2️⃣ Dimension Extractor
# -----------------------
st.header("2️⃣ Dimension Extractor (Length × Width × Height)")
st.write("Enter box dimensions like `12x13x14`, `15\" x 11\" x 10\"`, etc. One per line or separated by commas.")

dim_input = st.text_area("Enter dimensions:")

def parse_dimensions(text):
    text = text.lower().replace('"', '').replace('in', '')
    nums = re.findall(r'\d+', text)
    if len(nums) == 3:
        return nums[0], nums[1], nums[2]
    return None, None, None

if dim_input:
    dims = [d.strip() for d in re.split(r'[,\n]+', dim_input) if d.strip()]
    parsed = []
    for d in dims:
        l, w, h = parse_dimensions(d)
        parsed.append({"Input": d, "Length": l, "Width": w, "Height": h})

    df2 = pd.DataFrame(parsed)
    st.dataframe(df2, use_container_width=True)

    csv2 = df2.to_csv(index=False).encode('utf-8')
    st.download_button("Download Dimensions (CSV)", csv2, "dimensions.csv", "text/csv")
