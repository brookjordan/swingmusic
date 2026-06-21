"""
Base class and result types for playlist importers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import IO, ClassVar


@dataclass
class PlaylistPaths:
    name: str
    paths: list[str]


@dataclass
class ImportResult:
    playlists: list[PlaylistPaths] = field(default_factory=list)


class BaseImporter(ABC):
    name: ClassVar[str]

    @abstractmethod
    def parse(
        self,
        file: IO[bytes],
        prefix_map: tuple[str, str] | None = None,
    ) -> ImportResult: ...
