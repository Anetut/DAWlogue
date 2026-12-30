import inspect

from redawnance.texts import texts
from redawnance.texts.catalog import Texts


def test_every_text_area_is_in_the_catalog() -> None:
    catalog = texts()
    assert isinstance(catalog, Texts)
    for area_name in Texts.__dataclass_fields__:
        assert getattr(catalog, area_name) is not None


def test_every_text_is_a_string_or_builds_one() -> None:
    """A wording change can't break a caller by turning a text into something else."""
    catalog = texts()
    for area_name in Texts.__dataclass_fields__:
        area = getattr(catalog, area_name)
        for name, value in inspect.getmembers(area):
            if name.startswith("_"):
                continue
            if callable(value):
                arguments = [object()] * (len(inspect.signature(value).parameters))
                assert isinstance(value(*arguments), str), f"{area_name}.{name}"
            else:
                assert isinstance(value, str), f"{area_name}.{name}"
                assert value, f"{area_name}.{name} is empty"
