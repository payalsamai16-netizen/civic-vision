import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import SAMPLE_CSV
from services.synthetic_data import generate_dataset
SAMPLE_CSV.parent.mkdir(parents=True,exist_ok=True)
df=generate_dataset(600,17)
df.to_csv(SAMPLE_CSV,index=False)
print(f'Wrote {len(df)} synthetic complaints to {SAMPLE_CSV}')
