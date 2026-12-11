import json
from app.services.git_diff import GitDiffAnalyzer

# Initialize the Git diff engine
engine = GitDiffAnalyzer("..")

# Extract all changed files
files = engine.get_changed_files()

print("Total changed files:", len(files))

# Display changes for each file
for file in files:

    # Extract added and deleted line numbers
    result = engine.get_changed_lines(file)

    print("\nFile:", file)
    print("Added lines:", len(result["added_lines"]))
    print("Deleted lines:", len(result["deleted_lines"]))

# Display detailed changes for main.py
print("\nDetailed analysis:")

result = engine.get_changed_lines("backend/app/main.py")

print(json.dumps(result, indent=4))