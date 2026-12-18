import json
import tempfile
import subprocess

from pathlib import Path
from app.services.change_detector import ChangeDetector
# Original application code
old_source = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()

def refund():
    return 50
"""

# Simulate a developer modifying payment()
new_source = old_source.replace("return 100", "return 200")

# Existing application tests
test_source = """
def test_payment():
    assert payment() == 100

def test_checkout():
    assert checkout() == 100

def test_place_order():
    assert place_order() == 100

def test_refund():
    assert refund() == 50
"""

def run_git(repo, args):

    # Execute Git commands inside the temporary repository
    subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True
    )

    # Create a temporary Git repository
with tempfile.TemporaryDirectory() as directory:

    repo = Path(directory)

    # Initialize Git
    run_git(repo, ["init"])

    # Configure local Git identity
    run_git(repo, ["config", "user.name", "CodeTrace"])
    run_git(repo, ["config", "user.email", "test@example.com"])

    # Create application file
    file = repo / "sample.py"

    # Write original source code
    file.write_text(old_source)

    # Create first commit
    run_git(repo, ["add", "sample.py"])
    run_git(repo, ["commit", "-m", "Initial code"])

        # Modify application source code
    file.write_text(new_source)

    # Create second commit
    run_git(repo, ["add", "sample.py"])
    run_git(repo, ["commit", "-m", "Modify payment"])

    # Initialize ChangeDetector
    engine = ChangeDetector(str(repo))

    # Generate complete integrated report
    result = engine.generate_intelligent_report(
        "sample.py",
        test_source,
        "HEAD~1",
        "HEAD"
    )

    # Display complete report
    print(json.dumps(result, indent=4))