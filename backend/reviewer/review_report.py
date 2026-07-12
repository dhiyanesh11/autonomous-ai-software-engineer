class ReviewReport:

    @staticmethod
    def generate(files_reviewed_count: int, issues: list) -> str:
        """
        Generates a human-readable summary of the review process.
        """
        fixed_count = sum(1 for issue in issues if issue.get("automatically_fixed"))
        remaining_count = len(issues) - fixed_count

        report = []
        report.append("=== CODE REVIEW REPORT ===")
        report.append(f"Files Reviewed: {files_reviewed_count}")
        report.append(f"Issues Found: {len(issues)}")
        report.append(f"Automatically Fixed: {fixed_count}")
        report.append(f"Suggestions Remaining: {remaining_count}")
        report.append("")

        if fixed_count > 0:
            report.append("--- Automatically Applied Fixes ---")
            for issue in issues:
                if issue.get("automatically_fixed"):
                    report.append(f"[{issue['severity'].upper()}] {issue['file']}: {issue['description']}")
            report.append("")

        if remaining_count > 0:
            report.append("--- Suggestions Remaining (Manual Action Recommended) ---")
            for issue in issues:
                if not issue.get("automatically_fixed"):
                    report.append(f"[{issue['severity'].upper()}] {issue['file']}: {issue['description']}")
                    report.append(f"  Suggestion: {issue['suggestion']}")
            report.append("")

        report.append("==========================")
        return "\n".join(report)
