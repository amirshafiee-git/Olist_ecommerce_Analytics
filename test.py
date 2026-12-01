import pandas as pd
from ETL.Extract import extract_all

data = extract_all()

# mqls = data["marketing_leads"]
# deals = data["closed_deals"]

geo = data['geolocation']
geo = pd.DataFrame(geo)

s = geo.groupby(by= ['geolocation_zip_code_prefix' ,'geolocation_city' ,  'geolocation_state']).size()
print(s)

