# test_data.py
from utils.data_loader import load_dataset

df = load_dataset('data/news.csv')
print("\n✓ Data loading successful!")
print(f"Sample article:\n{df['content'].iloc[0][:200]}...")
