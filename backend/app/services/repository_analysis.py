from app.services.github_repository import run_git
from app.services.function_collector import FunctionCollector
from app.services.javascript_collector import JavaScriptFunctionCollector


class RepositoryAnalyzer:

    JAVASCRIPT_EXTENSIONS = (
        ".js", ".jsx", ".mjs", ".cjs",
        ".ts", ".tsx", ".mts", ".cts"
    )

    def __init__(self, repo_path, base_commit, target_commit):

        self.repo_path = repo_path
        self.base_commit = base_commit
        self.target_commit = target_commit

    # Retrieve changed files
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

    # Retrieve changed JavaScript and TypeScript files
    def get_changed_javascript_files(self):

        return [
            file
            for file in self.get_changed_files()
            if file["file_path"].endswith(
                self.JAVASCRIPT_EXTENSIONS
            )
        ]

    # Discover source files for selected extensions
    def get_source_files(self, revision, extensions):

        output = run_git(
            self.repo_path,
            ["ls-tree", "-r", "-z", revision]
        )

        source_files = []

        for entry in output.split("\0"):

            if not entry:
                continue

            metadata, file_path = entry.split("\t", 1)

            mode, object_type, object_id = metadata.split()

            if (
                object_type == "blob"
                and mode in ("100644", "100755")
                and file_path.endswith(extensions)
            ):

                source_files.append({
                    "file_path": file_path,
                    "object_id": object_id
                })

        return source_files

    # Discover Python files
    def get_python_files(self, revision):

        return self.get_source_files(
            revision,
            (".py",)
        )

    # Discover JavaScript and TypeScript files
    def get_javascript_files(self, revision):

        return self.get_source_files(
            revision,
            self.JAVASCRIPT_EXTENSIONS
        )

    # Read source directly from Git
    def read_source_blob(self, object_id):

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

        return run_git(
            self.repo_path,
            ["cat-file", "blob", object_id],
            raw=True
        )

    # Extract Python functions
    def extract_functions(self, object_id):

        if object_id is None:
            return {}

        source_code = self.read_source_blob(object_id)

        collector = FunctionCollector()

        return collector.collect(source_code)

    # Extract JavaScript and TypeScript functions
    def extract_javascript_functions(
        self,
        object_id,
        file_path
    ):

        if object_id is None:
            return {}

        source_code = self.read_source_blob(object_id)

        collector = JavaScriptFunctionCollector()

        return collector.collect(
            source_code,
            file_path
        )

    # Shared function comparison engine
    def compare_functions(
        self,
        old_files,
        new_files,
        changed_files,
        extractor,
        fingerprint_key
    ):

        added = []
        modified = []
        deleted = []
        skipped = []

        for file in changed_files:

            file_path = file["file_path"]

            try:

                old_functions = extractor(
                    old_files.get(file_path),
                    file_path
                )

                new_functions = extractor(
                    new_files.get(file_path),
                    file_path
                )

            except (SyntaxError, ValueError) as error:

                skipped.append({
                    "file_path": file_path,
                    "reason": str(error)
                })

                continue

            old_names = set(old_functions)
            new_names = set(new_functions)

            for name in sorted(new_names - old_names):

                added.append(f"{file_path}::{name}")

            for name in sorted(old_names - new_names):

                deleted.append(f"{file_path}::{name}")

            for name in sorted(old_names & new_names):

                if (
                    old_functions[name][fingerprint_key]
                    != new_functions[name][fingerprint_key]
                ):

                    modified.append(f"{file_path}::{name}")

        return {
            "added": added,
            "modified": modified,
            "deleted": deleted,
            "skipped": skipped
        }

    # Existing Python change detection
    def get_function_changes(self):

        old_files = {
            file["file_path"]: file["object_id"]
            for file in self.get_python_files(
                self.base_commit
            )
        }

        new_files = {
            file["file_path"]: file["object_id"]
            for file in self.get_python_files(
                self.target_commit
            )
        }

        return self.compare_functions(
            old_files,
            new_files,
            self.get_changed_python_files(),
            lambda object_id, path:
                self.extract_functions(object_id),
            "signature"
        )

    # JavaScript and TypeScript change detection
    def get_javascript_function_changes(self):

        old_files = {
            file["file_path"]: file["object_id"]
            for file in self.get_javascript_files(
                self.base_commit
            )
        }

        new_files = {
            file["file_path"]: file["object_id"]
            for file in self.get_javascript_files(
                self.target_commit
            )
        }

        return self.compare_functions(
            old_files,
            new_files,
            self.get_changed_javascript_files(),
            self.extract_javascript_functions,
            "fingerprint"
        )