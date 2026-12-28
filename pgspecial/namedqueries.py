from typing import Any, ClassVar


class NamedQueries:
    section_name: ClassVar[str] = "named queries"

    usage: ClassVar[str] = """Named Queries are a way to save frequently used queries
with a short name. Think of them as favorites.
Examples:

    # Save a new named query.
    > \\ns simple select * from abc where a is not Null;

    # List all named queries.
    > \\n
    +--------+----------------------------------------+
    | Name   | Query                                  |
    |--------+----------------------------------------|
    | simple | SELECT * FROM xyzb where a is not null |
    +--------+----------------------------------------+

    # Run a named query.
    > \\n simple
    +-----+
    |   a |
    |-----|
    |  50 |
    +-----+

    # Delete a named query.
    > \\nd simple
    simple: Deleted
"""

    # Class-level variable, for convenience to use as a singleton.
    instance: ClassVar["NamedQueries | None"] = None

    def __init__(self, config: Any) -> None:
        self.config = config

    @classmethod
    def from_config(cls, config: Any) -> "NamedQueries":
        return NamedQueries(config)

    def list(self) -> Any:
        return self.config.get(self.section_name, [])

    def get(self, name: str) -> Any:
        return self.config.get(self.section_name, {}).get(name, None)

    def save(self, name: str, query: str) -> None:
        if self.section_name not in self.config:
            self.config[self.section_name] = {}
        self.config[self.section_name][name] = query
        self.config.write()

    def delete(self, name: str) -> str:
        try:
            del self.config[self.section_name][name]
        except KeyError:
            return f"{name}: Not Found."
        self.config.write()
        return f"{name}: Deleted"
