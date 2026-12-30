import inspect

from redawnance.api.frontend_api import FrontendApi
from redawnance.api.frontend_call import LOGGED_ARGUMENTS, UNLOGGED_ARGUMENTS


def test_every_argument_of_the_api_is_either_logged_or_deliberately_not() -> None:
    calls = [
        member
        for _name, member in inspect.getmembers(FrontendApi, inspect.isfunction)
        if hasattr(member, "__wrapped__")
    ]
    arguments = {name for call in calls for name in list(inspect.signature(call).parameters)[1:]}
    assert calls
    assert arguments - LOGGED_ARGUMENTS - UNLOGGED_ARGUMENTS == set()
    assert LOGGED_ARGUMENTS.isdisjoint(UNLOGGED_ARGUMENTS)
