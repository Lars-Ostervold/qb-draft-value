import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

def scrape_draft_year(year):
    print(f"Scraping draft year {year}...")
    url = f"https://www.pro-football-reference.com/years/{year}/draft.htm"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 429:
            print("Rate limit reached. Sleeping for 60 seconds...")
            time.sleep(60)
            response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            print(f"Failed to fetch {url}: {response.status_code}")
            return None
        
        soup = BeautifulSoup(response.content, 'html.parser')
        table = soup.find('table', {'id': 'drafts'})
        
        if not table:
            print(f"No draft table found for {year}")
            return None
        
        from io import StringIO
        df = pd.read_html(StringIO(str(table)))[0]
        
        # Flatten multi-index columns if they exist
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(-1)
        
        # Filter for QBs and historical equivalents
        # PFR used different labels in the early days
        qb_labels = ['QB']
        if year < 1950:
            # Include 'B' or 'TB' only if we want to be exhaustive, 
            # but let's stick to QB where it exists. 
            # In 1936 precisely, we might want to manually include top passers.
            # For simplicity and accuracy, we'll keep it to 'QB'.
            pass

        if 'Pos' in df.columns:
            df_qbs = df[df['Pos'].isin(qb_labels)].copy()
        else:
            # Fallback check
            print(f"Columns found: {list(df.columns)}")
            return None
            
        # Add year column
        df_qbs['Draft_Year'] = year
        
        # Keep only relevant columns
        cols_to_keep = ['Pick', 'Player', 'Pos', 'Age', 'wAV', 'Draft_Year']
        # Check which of these exist
        cols_to_keep = [c for c in cols_to_keep if c in df_qbs.columns]
        
        return df_qbs[cols_to_keep]

    except Exception as e:
        print(f"Error scraping {year}: {e}")
        return None

def main():
    all_qbs = []
    # Scraping from the very beginning of the draft (1936)
    for year in range(1936, 2026):
        df_year = scrape_draft_year(year)
        if df_year is not None:
            all_qbs.append(df_year)
        time.sleep(4) # Be extra nice to PFR for this long run
        
    if all_qbs:
        final_df = pd.concat(all_qbs, ignore_index=True)
        # Convert Pick and wAV to numeric
        final_df['Pick'] = pd.to_numeric(final_df['Pick'], errors='coerce')
        final_df['wAV'] = pd.to_numeric(final_df['wAV'], errors='coerce')
        
        # Clean player names
        final_df['Player'] = final_df['Player'].str.replace('*', '', regex=False).str.replace('+', '', regex=False)
        
        final_df.to_csv('qb_draft_data.csv', index=False)
        print("Successfully saved expanded data to qb_draft_data.csv")
    else:
        print("No data collected.")

if __name__ == "__main__":
    main()
