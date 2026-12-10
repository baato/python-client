from typing import Any, Literal, TypeAlias

TravelMode: TypeAlias = Literal["car", "bike", "foot"]
Point: TypeAlias = str | tuple[float, float]
BaatoResponse: TypeAlias = dict[str, Any]
QueryParamValue: TypeAlias = str | int | float | bool | None
QueryParams: TypeAlias = list[tuple[str, QueryParamValue]]
