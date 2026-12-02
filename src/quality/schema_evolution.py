class SchemaEvolutionHandler:

    def __init__(self, aliases: dict[str, list[str]]):

        self.aliases = aliases

    def adapt(self, record: dict) -> dict:

        adapted_record = record.copy()

        for expected_field, alternative_fields in self.aliases.items():

            if expected_field in adapted_record:
                continue

            matching_fields = [
                field
                for field in alternative_fields
                if field in adapted_record
            ]

            if len(matching_fields) == 1:

                alternative = matching_fields[0]

                adapted_record[expected_field] = (
                    adapted_record.pop(alternative)
                )

        return adapted_record
