# utils/data_loader.py
import pandas as pd
from sklearn.model_selection import train_test_split

def load_dataset(filepath='data/news.csv'):
    """Load fake news dataset from common formats.
    Supports:
      - columns: ['content', 'label']
      - columns: ['text', 'label']
      - columns: ['title', 'text', 'label']
    Returns dataframe with ['content','label'] where label is numeric 0/1.
    """
    print(f"\n📂 Loading dataset from {filepath}...")
    df = pd.read_csv(filepath)
    print(f"✓ Original shape: {df.shape}")
    print(f"✓ Columns: {df.columns.tolist()}")

    # If 'content' column already exists, use it directly
    if 'content' in df.columns and 'label' in df.columns:
        df = df.dropna(subset=['content', 'label'])
        df['content'] = df['content'].astype(str)

    # Else if classic pair 'text' + 'label'
    elif 'text' in df.columns and 'label' in df.columns:
        df = df.dropna(subset=['text', 'label'])
        df['content'] = df['text'].astype(str)

    # Else try 'title' + 'text' + 'label'
    elif 'title' in df.columns and 'text' in df.columns and 'label' in df.columns:
        df = df.dropna(subset=['title', 'text', 'label'])
        df['content'] = df['title'].fillna('') + ' ' + df['text'].fillna('')

    else:
        raise ValueError("Dataset must contain 'label' and either 'content' or 'text' or ('title' and 'text') columns")

    # Normalize labels: accept strings like 'FAKE'/'REAL' or numeric
    if df['label'].dtype == object:
        unique = df['label'].unique()
        # If labels look like 'fake'/'real', map accordingly
        if set(map(lambda x: str(x).lower(), unique)) <= set(['fake', 'real']):
            df['label'] = df['label'].apply(lambda x: 1 if str(x).lower().startswith('f') else 0)
        else:
            # Attempt numeric conversion, invalid -> NaN
            df['label'] = pd.to_numeric(df['label'], errors='coerce')

    # Keep only the two columns we need
    df = df[['content', 'label']].dropna().copy()
    print(f"\n✓ Total articles: {len(df)}")
    print(f"  - Real news (0): {int((df['label'] == 0).sum())}")
    print(f"  - Fake news (1): {int((df['label'] == 1).sum())}")
    return df

def split_data(df, test_size=0.2):
    """Split into train and test sets"""
    X = df['content']
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )
    print(f"\n✓ Train set: {len(X_train)} | Test set: {len(X_test)}")
    return X_train, X_test, y_train, y_test
