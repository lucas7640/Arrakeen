from pathlib import Path
P=Path(__file__).parent
for part in ['tides.py','crowd.py']:exec((P/part).read_text(encoding='utf-8-sig'))
