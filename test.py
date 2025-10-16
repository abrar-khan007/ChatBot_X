import pandas as pd

def process_data(file_path):
    # Read the CSV file into a DataFrame
    df = pd.read_csv(file_path)

    if df.empty:
        return None, None

    # Extract the first row
    first_row = df.iloc[0].to_dict()

    # Process the last row
    last_row = df.iloc[-1].to_dict()
    for key in last_row:
        if isinstance(last_row[key], str) and len(last_row[key]) > 39:
            last_row[key] = last_row[key][:22] + last_row[key][39:]

    return first_row, last_row

# Example usage
file_path = 'data.csv'  # Replace with your CSV file path
first_row, last_row = process_data(file_path)
print("First row:", first_row)
print("Processed last row:", last_row)