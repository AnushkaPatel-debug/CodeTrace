import json
from app.services.change_detector import ChangeDetector

# Initialize our change detection engine
engine = ChangeDetector("..")

# Automatically analyze historical Git changes
result = engine.generate_impact_report(
    "backend/app/services/git_diff.py",
    "HEAD~1",
    "HEAD"
)

# Display the complete impact report
print(json.dumps(result, indent=4))