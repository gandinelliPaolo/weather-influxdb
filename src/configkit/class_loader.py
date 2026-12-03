import importlib
from typing import Generic, TypeVar

T = TypeVar("T")


class ClassLoader(Generic[T]):
    """Finds the class named in a configuration file, checking its type.

    Configuration files name classes by their dotted path, such as
    ``"chartkit.BarChart"``; the loader imports the module and checks that the
    class is a subclass of the expected base, so a wrong name is reported
    when the configuration is read, not when the class is first used.

    Example:
        ```python
        loader = ClassLoader(Chart)
        chart_class = loader.load("chartkit.BarChart")
        chart = chart_class(x="city", y="average")
        ```

    Args:
        base: the class every loaded class must derive from.
    """

    def __init__(self, base: type[T]) -> None:
        self.base = base

    def load(self, dotted_name: str) -> type[T]:
        """The class called ``dotted_name`` (``"package.module.Class"``).

        Raises:
            ImportError: if the module or the class does not exist.
            TypeError: if the class does not derive from the base.
        """
        module_name, _, class_name = dotted_name.rpartition(".")
        if not module_name:
            raise ImportError(f"{dotted_name!r} is not a dotted name such as 'package.Class'")
        try:
            found = getattr(importlib.import_module(module_name), class_name)
        except AttributeError as exc:
            raise ImportError(f"{module_name} has no class {class_name}") from exc
        if not (isinstance(found, type) and issubclass(found, self.base)):
            raise TypeError(f"{dotted_name} is not a {self.base.__name__}")
        return found
