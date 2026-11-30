class SchemaDetector:

    def __init__(self, expected_fields: set[str]):
        self.expected_fields = set(expected_fields)

    def detect(self, record: dict) -> dict:

        actual_fields = set(record.keys())

        missing_fields = (
            self.expected_fields - actual_fields
        )

        unexpected_fields = (
            actual_fields - self.expected_fields
        )

        return {
            "has_drift": bool(
                missing_fields or unexpected_fields
            ),
            "missing_fields": sorted(missing_fields),
            "unexpected_fields": sorted(unexpected_fields)
        }
