from abc import ABC, abstractmethod


class BaseTool(ABC):
    """
    Base class for every tool.
    """

    name: str = ""
    description: str = ""

    # JSON schema describing tool arguments
    parameters: dict = {}

    @abstractmethod
    def execute(self, **kwargs):
        """
        Execute the tool.
        """
        pass