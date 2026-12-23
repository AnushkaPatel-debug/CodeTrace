from app.services.github_repository import run_git
from app.services.function_collector import FunctionCollector


class RepositoryAnalyzer:

    def __init__(self, repo_path, base_commit, target_commit):

        self.repo_path = repo_path
        self.base_commit = base_commit
        self.target_commit = target_commit

    # Retrieve files changed between commits
    def get_changed_files(self):

        output = run_git(
            self.repo_path,
            [
                "diff",
                "--no-renames",
                "--no-ext-diff",
                "--no-textconv",
                "--name-status",
                "-z",
                self.base_commit,
                self.target_commit,
                "--"
            ]
        )

        entries = output.split("\0")

        changed_files = []

        for index in range(0, len(entries) - 1, 2):

            status = entries[index]
            file_path = entries[index + 1]

            changed_files.append({
                "file_path": file_path,
                "status": {
                    "A": "added",
                    "M": "modified",
                    "D": "deleted",
                    "T": "type_changed"
                }.get(status, "other")
            })

        return changed_files

    # Retrieve changed Python files
    def get_changed_python_files(self):

        return [
            file
            for file in self.get_changed_files()
            if file["file_path"].endswith(".py")
        ]

    # Discover Python source files in a revision
    def get_python_files(self, revision):

        output = run_git(
            self.repo_path,
            ["ls-tree", "-r", "-z", revision]
        )

        python_files = []

        for entry in output.split("\0"):

            if not entry:
                continue

            metadata, file_path = entry.split("\t", 1)

            mode, object_type, object_id = metadata.split()

            if (
                object_type == "blob"
                and mode in ("100644", "100755")
                and file_path.endswith(".py")
            ):

                python_files.append({
                    "file_path": file_path,
                    "object_id": object_id
                })

        return python_files

    # Extract functions directly from a Git blob
    def extract_functions(self, object_id):

        if object_id is None:
            return {}

        size = int(
            run_git(
                self.repo_path,
                ["cat-file", "-s", object_id]
            )
        )

        if size > 512 * 1024:
            raise ValueError(
                "Source file exceeds analysis limit."
            )

        source_code = run_git(
            self.repo_path,
            ["cat-file", "blob", object_id],
            raw=True
        )

        collector = FunctionCollector()

        return collector.collect(source_code)

    # Detect added, modified and deleted functions
    def get_function_changes(self):

        old_files = {
            file["file_path"]: file["object_id"]
            for file in self.get_python_files(self.base_commit)
        }

        new_files = {
            file["file_path"]: file["object_id"]
            for file in self.get_python_files(self.target_commit)
        }

        added = []
        modified = []
        deleted = []
        skipped = []

        for file in self.get_changed_python_files():

            file_path = file["file_path"]

            try:

                old_functions = self.extract_functions(
                    old_files.get(file_path)
                )

                new_functions = self.extract_functions(
                    new_files.get(file_path)
                )

            except (SyntaxError, ValueError) as error:

                skipped.append({
                    "file_path": file_path,
                    "reason": str(error)
                })

                continue

            old_names = set(old_functions)
            new_names = set(new_functions)

            # Newly created functions
            for name in sorted(new_names - old_names):

                added.append(f"{file_path}::{name}")

            # Removed functions
            for name in sorted(old_names - new_names):

                deleted.append(f"{file_path}::{name}")

            # Modified existing functions
            for name in sorted(old_names & new_names):

                if (
                    old_functions[name]["signature"]
                    != new_functions[name]["signature"]
                ):

                    modified.append(f"{file_path}::{name}")

        return {
            "added": added,
            "modified": modified,
            "deleted": deleted,
            "skipped": skipped
        }