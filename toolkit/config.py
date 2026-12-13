"""Geography and source settings for Lincoln County, Maine."""
STATE_FIPS = "23"
COUNTY_FIPS = "015"
COUNTY_AREA = "23015"   # QCEW area code
STATE_AREA = "23000"
COUNTY_NAME = "Lincoln County, Maine"

# The 19 towns and plantations, keyed by Census county-subdivision code (state+county+cousub).
TOWNS = {
    "2301501010": "Alna", "2301506050": "Boothbay", "2301506120": "Boothbay Harbor",
    "2301506855": "Bremen", "2301507485": "Bristol", "2301516235": "Damariscotta",
    "2301518475": "Dresden", "2301522675": "Edgecomb", "2301535695": "Jefferson",
    "2301546335": "Monhegan Plantation", "2301548645": "Newcastle", "2301549660": "Nobleboro",
    "2301569645": "Somerville", "2301570240": "South Bristol", "2301571955": "Southport",
    "2301579550": "Waldoboro", "2301584140": "Westport Island", "2301585010": "Whitefield",
    "2301587075": "Wiscasset",
}

# LEHD LODES NAICS sector columns (CNS01-CNS20)
LODES_SECTORS = {
    "CNS01": "Agriculture, forestry, fishing", "CNS02": "Mining", "CNS03": "Utilities",
    "CNS04": "Construction", "CNS05": "Manufacturing", "CNS06": "Wholesale trade",
    "CNS07": "Retail trade", "CNS08": "Transportation & warehousing", "CNS09": "Information",
    "CNS10": "Finance & insurance", "CNS11": "Real estate", "CNS12": "Professional & technical services",
    "CNS13": "Management of companies", "CNS14": "Administrative & support", "CNS15": "Educational services",
    "CNS16": "Health care & social assistance", "CNS17": "Arts, entertainment & recreation",
    "CNS18": "Accommodation & food services", "CNS19": "Other services", "CNS20": "Public administration",
}

YEARS = {"qcew": [2019, 2024, 2025], "pep_vintage": 2025, "lodes": 2024, "acs5": 2024, "laus": [2015, 2019, 2024, 2025]}

SOURCES = {
    "pep_county": "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/co-est2025-alldata.csv",
    "pep_towns": "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/cities/totals/sub-est2025_23.csv",
    "pep_age": "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/asrh/cc-est2025-agesex-23.csv",
    "qcew": "https://data.bls.gov/cew/data/api/{year}/a/area/{area}.csv",
    "lodes": "https://lehd.ces.census.gov/data/lodes/LODES8/me/{path}",
    "acs": "https://api.census.gov/data/{year}/acs/acs5",
    "laus_api": "https://api.bls.gov/publicAPI/v1/timeseries/data/",
}
