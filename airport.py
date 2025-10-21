# filename: batch_postal_to_airport_auto.py

import streamlit as st
import pandas as pd
import re

# Canada postal code mapping
canada_postal_map = {
    'A': 'NL', 'B': 'NS', 'C': 'PE', 'E': 'NB', 'G': 'QC', 'H': 'QC', 'J': 'QC',
    'K': 'ON', 'L': 'ON', 'M': 'ON', 'N': 'ON', 'P': 'ON', 'R': 'MB', 'S': 'SK',
    'T': 'AB', 'V': 'BC', 'Y': 'YT', 'X': 'NT/NU'
}

canada_airports = {
    'BC': 'YVR','AB': 'YYC','SK': 'YXE','MB': 'YWG','ON': 'YYZ','QC': 'YUL',
    'NB': 'YFC','NS': 'YHZ','PE': 'YYG','NL': 'YYT','NT/NU': 'YZF','YT': 'YXY'
}

# US state airport codes
usa_airports = {
    'AL':'BHM','AK':'ANC','AZ':'PHX','AR':'LIT','CA':'LAX','CO':'DEN','CT':'BDL',
    'DE':'ILG','FL':'MIA','GA':'ATL','HI':'HNL','ID':'BOI','IL':'ORD','IN':'IND',
    'IA':'DSM','KS':'ICT','KY':'SDF','LA':'MSY','ME':'PWM','MD':'BWI','MA':'BOS',
    'MI':'DTW','MN':'MSP','MS':'JAN','MO':'STL','MT':'BIL','NE':'OMA','NV':'LAS',
    'NH':'MHT','NJ':'EWR','NM':'ABQ','NY':'JFK','NC':'CLT','ND':'FAR','OH':'CLE',
    'OK':'OKC','OR':'PDX','PA':'PHL','RI':'PVD','SC':'CHS','SD':'FSD','TN':'BNA',
    'TX':'DFW','UT':'SLC','VT':'BTV','VA':'IAD','WA':'SEA','WV':'CRW','WI':'MKE',
    'WY':'JAC'
}

# USA ZIP code ranges per state
usa_zip_ranges = {
    'AL': [(35000, 36999)], 'AK': [(99500, 99999)], 'AZ': [(85000, 86599)],
    'AR': [(71600, 72999)], 'CA': [(90000, 96199)], 'CO': [(80000, 81699)],
    'CT': [(06000, 06999)], 'DE': [(19700, 19999)], 'FL': [(32000, 34999)],
    'GA': [(30000, 31999), (39800, 39999)], 'HI': [(96700, 96899)], 'ID': [(83200, 83899)],
    'IL': [(60000, 62999)], 'IN': [(46000, 47999)], 'IA': [(50000, 52899)],
    'KS': [(66000, 67999)], 'KY': [(40000, 42799)], 'LA': [(70000, 71499)],
    'ME': [(03900, 04999)], 'MD': [(20600, 21999)], 'MA': [(01000, 02799), (05500, 05599)],
    'MI': [(48000, 49999)], 'MN': [(55000, 56799)], 'MS': [(38600, 39799)],
    'MO': [(63000, 65999)], 'MT': [(59000, 59999)], 'NE': [(68000, 69399)],
    'NV': [(88900, 89899)], 'NH': [(03000, 03899)], 'NJ': [(07000, 08999)],
    'NM': [(87000, 88499)], 'NY': [(10000, 14999)], 'NC': [(27000, 28999)],
    'ND': [(58000, 58899)], 'OH': [(43000, 45999)], 'OK': [(73000, 74999)],
    'OR': [(97000, 97999)], 'PA': [(15000, 19699)], 'RI': [(02800, 02999)],
    'SC': [(29000, 29999)], 'SD': [(57000, 57799)], 'TN': [(37000, 38599)],
    'TX': [(75000, 79999), (88500, 88599)], 'UT': [(84000, 84799)], 'VT': [(05000, 05999)],
    'VA': [(20100, 24699)], 'WA': [(98000, 99499)], 'WV': [(24700, 26899)],
    'WI': [(53000, 54999)], 'WY': [(82000, 83199)]
}

st.title("Batch Postal/ZIP Code to State and Airport Code (Auto-detect)")

st.write("Paste a list of Canadian postal codes or US ZIP codes (one per line or separated by commas).")

postal_input = st.text_area("Enter codes:")

def detect_country_and_state(code):
    text = code.strip().upper()
    text = re.sub(r'[^A-Z0-9]', '', text)

    # Canadian postal code
    if re.match(r'^[A-Z]\d', text):
        first_letter = text[0]
        state = canada_postal_map.get(first_letter, "Unknown")
        airport = canada_airports.get(state, "Unknown")
        return "Canada", state, airport

    # US ZIP code (first 5 digits)
    elif re.match(r'^\d{5}', text):
        zip5 = int(text[:5])
        state_found = "Unknown"
        for state, ranges in usa_zip_ranges.items():
            for r in ranges:
                if r[0] <= zip5 <= r[1]:
                    state_found = state
                    break
            if state_found != "Unknown":
                break
        airport = usa_airports.get(state_found, "Unknown")
        return "USA", state_found, airport

    else:
        return "Invalid", "Invalid", "Invalid"

if postal_input:
    codes = re.split(r'[,\n]+', postal_input)
    codes = [code.strip() for code in codes if code.strip()]

    results = []
    for code in codes:
        country, state, airport = detect_country_and_state(code)
        results.append({'Input': code, 'Country': country, 'State/Province': state, 'Airport Code': airport})

    df = pd.DataFrame(results)
    st.write("### Results Table")
    st.dataframe(df)

    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name='postal_airport_mapping.csv',
        mime='text/csv',
    )
