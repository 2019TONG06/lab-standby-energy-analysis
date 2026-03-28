import re

with open('src/decision_engine.py', 'r', encoding='utf-8') as f:
    text = f.read()

replacement = """    res_df['governance_priority_score'] = res_df['governance_priority_score'].fillna(0)
    res_df['governance_priority_rank'] = res_df['governance_priority_score'].rank(ascending=False, method='min').fillna(1).astype(int)"""

import re
text = re.sub(r"    res_df\['governance_priority_rank'\].*?astype\(int\)", replacement, text)

with open('src/decision_engine.py', 'w', encoding='utf-8') as f:
    f.write(text)
