import pandas as pd
import os

def export_data(data, filename='../processed/cpcb_aqi_full.csv', merge_from_line=None):
    # Convert list of dicts to DataFrame if needed
    if isinstance(data, list):
        if len(data) == 0:
            print('No data to save.')
            return
        data = pd.DataFrame(data)
    if isinstance(data, pd.DataFrame):
        # Only create directory if filename contains a path
        dirname = os.path.dirname(filename)
        if dirname:
            os.makedirs(dirname, exist_ok=True)
        # Merge with existing data if file exists
        if os.path.exists(filename):
            try:
                existing = pd.read_csv(filename)
                if merge_from_line is not None and merge_from_line < len(existing):
                    # Keep data up to and including the specified line, then add new data
                    before_merge = existing.iloc[:merge_from_line+1]
                    combined = pd.concat([before_merge, data], ignore_index=True)
                    print(f'Merged data from line {merge_from_line}: kept {len(before_merge)} existing rows, added {len(data)} new rows')
                else:
                    # Normal merge behavior
                    combined = pd.concat([existing, data], ignore_index=True)
                    print(f'Normal merge: combined {len(existing)} existing rows with {len(data)} new rows')
                combined = combined.drop_duplicates()
            except Exception as e:
                print(f'Error reading existing file, saving only new data: {e}')
                combined = data
        else:
            combined = data
        print(f'Saving {len(combined)} rows to {filename}')
        combined.to_csv(filename, index=False)
        print(f'Data saved to {filename}')
        print('First few rows:')
        print(combined.head())
    else:
        print('Data is not in a savable format.')

def reorder_bihar_after_sivasagar(filename='../processed/cpcb_aqi_full.csv'):
    if not os.path.exists(filename):
        print(f'File {filename} does not exist.')
        return
    df = pd.read_csv(filename)
    # Find all Assam Sivasagar (Girls College, Sivasagar - PCBA) rows
    sivasagar_mask = (
        (df['state'] == 'Assam') &
        (df['city'] == 'Sivasagar') &
        (df['station'] == 'Girls College, Sivasagar - PCBA')
    )
    bihar_mask = (df['state'] == 'Bihar')
    # Get the last index of Assam Sivasagar
    if sivasagar_mask.any():
        last_sivasagar_idx = df[sivasagar_mask].index.max()
        before = df.iloc[:last_sivasagar_idx+1]
        bihar = df[bihar_mask]
        after = df.iloc[last_sivasagar_idx+1:][~bihar_mask]
        new_df = pd.concat([before, bihar, after], ignore_index=True)
        new_df.to_csv(filename, index=False)
        print(f'Reordered Bihar rows after Assam Sivasagar in {filename}')
    else:
        print('No Assam Sivasagar (Girls College, Sivasagar - PCBA) rows found. No reordering done.')

def export_andhra_pradesh_only(source_file='../processed/cpcb_aqi_full.csv', target_file='../processed/andhra_pradesh_only.csv'):
    df = pd.read_csv(source_file)
    ap_df = df[df['state'] == 'Andhra Pradesh']
    ap_df.to_csv(target_file, index=False)
    print(f'Exported Andhra Pradesh data to {target_file} ({len(ap_df)} rows)')

def export_each_state_separately(source_file='../processed/cpcb_aqi_full.csv', target_dir='../processed/'):
    import os
    import pandas as pd
    df = pd.read_csv(source_file)
    states = df['state'].unique()
    for state in states:
        state_df = df[df['state'] == state]
        # Replace spaces with underscores for filename
        state_filename = os.path.join(target_dir, f"{state.replace(' ', '_')}_only.csv")
        state_df.to_csv(state_filename, index=False)
        print(f"Exported {state} data to {state_filename} ({len(state_df)} rows)") 