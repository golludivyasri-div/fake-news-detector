# merge_isot_data.py
import pandas as pd
import os

print("="*70)
print("MERGING DATASET FILES")
print("="*70)

# Check if files exist
if not os.path.exists('data/True.csv'):
    print("❌ Error: data/True.csv not found!")
    exit()

if not os.path.exists('data/Fake.csv'):
    print("❌ Error: data/Fake.csv not found!")
    exit()

print("\n✓ Found both files!")
print("Loading datasets...")

# Load the datasets
real_df = pd.read_csv('data/True.csv')
fake_df = pd.read_csv('data/Fake.csv')

print(f"  ✓ Loaded {len(real_df):,} real news articles")
print(f"  ✓ Loaded {len(fake_df):,} fake news articles")

print("\nProcessing...")

# Add label column
real_df['label'] = 0  # Real news = 0
fake_df['label'] = 1  # Fake news = 1

# Combine title and text into content column
real_df['content'] = real_df['title'].fillna('') + ' ' + real_df['text'].fillna('')
fake_df['content'] = fake_df['title'].fillna('') + ' ' + fake_df['text'].fillna('')

# Keep only needed columns
real_df = real_df[['content', 'label']].copy()
fake_df = fake_df[['content', 'label']].copy()

# Remove empty content
real_df = real_df[real_df['content'].str.strip() != '']
fake_df = fake_df[fake_df['content'].str.strip() != '']

# Merge both datasets
df = pd.concat([real_df, fake_df], ignore_index=True)

# Shuffle the dataset
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
df.to_csv('data/news.csv', index=False)

print("\n" + "="*70)
print("✓ SUCCESS! Dataset merged and ready!")
print("="*70)
print(f"  Total articles: {len(df):,}")
print(f"  Real news (0): {sum(df['label'] == 0):,}")
print(f"  Fake news (1): {sum(df['label'] == 1):,}")
print(f"  Saved to: data/news.csv")

