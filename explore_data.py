import pandas as pd

def explore_excel(file_path):
    print(f"--- Exploring {file_path} ---")
    try:
        # Find where headers are
        df = pd.read_excel(file_path, nrows=30)
        print("First 30 rows:")
        print(df.to_string())
    except Exception as e:
        print(f"Error reading {file_path}: {e}")

if __name__ == "__main__":
    explore_excel('data/Anexo2.CodigosDeMuerte_CE_15-03-23.xlsx')
