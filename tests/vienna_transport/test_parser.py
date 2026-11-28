import copy
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest

from custom_components.vienna_transport.exceptions import ParserError
from custom_components.vienna_transport.model import Departure, TransportData, Vehicle
from custom_components.vienna_transport.parser import ViennaTransportParser

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_fixture(filename: str) -> dict[str, Any]:
    result: dict[str, Any] = json.loads((FIXTURES_DIR / filename).read_text())
    return result


@pytest.fixture
def parser() -> ViennaTransportParser:
    return ViennaTransportParser()


def test_parse_returns_transport_data(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    result = parser.parse([raw])
    assert isinstance(result, TransportData)


def test_parse_produces_one_stop(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    result = parser.parse([raw])
    assert len(result.stops) == 1


def test_parse_stop_properties(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    stop = parser.parse([raw]).stops[2683]

    assert stop.props.id == 2683
    assert stop.props.name == "Volkertplatz"


def test_parse_stop_has_one_line(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    stop = parser.parse([raw]).stops[2683]
    assert len(stop.lines) == 1


def test_parse_line_name(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    line = parser.parse([raw]).stops[2683].lines[0]
    assert line.name == "5B"


def test_parse_line_has_three_departures(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    line = parser.parse([raw]).stops[2683].lines[0]
    assert len(line.departures) == 3


def test_parse_departure_times(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    departure = parser.parse([raw]).stops[2683].lines[0].departures[0]

    tz = timezone(timedelta(hours=2))
    expected_planned = datetime(2026, 6, 3, 12, 4, 30, tzinfo=tz)
    expected_real = datetime(2026, 6, 3, 12, 5, 30, tzinfo=tz)

    assert departure.time_planned == expected_planned
    assert departure.time_real == expected_real


def test_parse_departure_falls_back_to_time_planned_when_time_real_missing(
    parser: ViennaTransportParser,
) -> None:
    raw = load_fixture("single_stop.json")
    departure = parser.parse([raw]).stops[2683].lines[0].departures[1]

    assert departure.time_real == departure.time_planned


def test_parse_departure_falls_back_to_time_real_when_time_planned_missing(
    parser: ViennaTransportParser,
) -> None:
    raw = load_fixture("single_stop.json")
    departure = parser.parse([raw]).stops[2683].lines[0].departures[2]

    assert departure.time_planned == departure.time_real


def test_parse_departure_raises_on_both_times_missing(
    parser: ViennaTransportParser,
) -> None:
    with pytest.raises(ParserError):
        parser._parse_departure(
            {"departureTime": {}, "vehicle": {}},
            Vehicle(
                name="5B", type="ptBusCity", towards="Heiligenstadt", cooling=False
            ),
        )


def test_parse_departure_times_are_timezone_aware(
    parser: ViennaTransportParser,
) -> None:
    raw = load_fixture("single_stop.json")
    departure: Departure = parser.parse([raw]).stops[2683].lines[0].departures[0]

    assert departure.time_planned.tzinfo is not None
    assert departure.time_real.tzinfo is not None


def test_parse_cooled_vehicle(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    vehicle: Vehicle = parser.parse([raw]).stops[2683].lines[0].departures[0].vehicle

    assert vehicle.name == "5B"
    assert vehicle.type == "ptBusCity"
    assert vehicle.towards == "Bhf. Heiligenstadt S U"
    assert vehicle.cooling is True


def test_parse_non_cooled_vehicle(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    vehicle: Vehicle = parser.parse([raw]).stops[2683].lines[0].departures[1].vehicle

    assert vehicle.name == "5B"
    assert vehicle.type == "ptBusCity"
    assert vehicle.towards == "Bhf. Heiligenstadt S U"
    assert vehicle.cooling is False


def test_parse_vehicle_falls_back_to_line_when_missing(
    parser: ViennaTransportParser,
) -> None:
    raw = load_fixture("single_stop.json")
    line = raw["data"]["monitors"][0]["lines"][0]
    line["towards"] = "Line Destination"
    del line["departures"]["departure"][0]["vehicle"]
    vehicle: Vehicle = parser.parse([raw]).stops[2683].lines[0].departures[0].vehicle

    assert vehicle.name == "5B"
    assert vehicle.type == "ptBusCity"
    assert vehicle.towards == "Line Destination"
    assert vehicle.cooling is False


def test_parse_vehicle_overrides_line_when_present(
    parser: ViennaTransportParser,
) -> None:
    raw = load_fixture("single_stop.json")
    raw["data"]["monitors"][0]["lines"][0]["towards"] = "Line Destination"
    vehicle: Vehicle = parser.parse([raw]).stops[2683].lines[0].departures[0].vehicle

    assert vehicle.towards == "Bhf. Heiligenstadt S U"


def test_parse_unknown_code_includes_api_description(
    parser: ViennaTransportParser,
) -> None:
    raw = {"message": {"messageCode": 999, "value": "Some unknown code"}}
    with pytest.raises(
        ParserError, match="^Unexpected message code 999: Some unknown code$"
    ):
        parser.parse([raw])


def test_parse_unknown_code_without_description(
    parser: ViennaTransportParser,
) -> None:
    raw = {"message": {"messageCode": 999}}
    with pytest.raises(ParserError, match="^Unexpected message code 999$"):
        parser.parse([raw])


def test_parse_known_code_omits_api_description(
    parser: ViennaTransportParser,
) -> None:
    raw = {"message": {"messageCode": 312, "value": "Haltepunkt existiert nicht"}}
    with pytest.raises(ParserError, match=r"^Stop not found \(message code 312\)$"):
        parser.parse([raw])


def test_parse_db_unavailable(parser: ViennaTransportParser) -> None:
    raw = {"message": {"messageCode": 311, "value": "DB nicht verfügbar"}}
    with pytest.raises(ParserError, match="API unavailable"):
        parser.parse([raw])


def test_parse_stop_not_found(parser: ViennaTransportParser) -> None:
    raw = {"message": {"messageCode": 312, "value": "Haltepunkt existiert nicht"}}
    with pytest.raises(ParserError, match="Stop not found"):
        parser.parse([raw])


def test_parse_invalid_param(parser: ViennaTransportParser) -> None:
    raw = {"message": {"messageCode": 320, "value": "GET Abfrage Parameter invalid"}}
    with pytest.raises(ParserError, match="Invalid query parameter"):
        parser.parse([raw])


def test_parse_missing_param(parser: ViennaTransportParser) -> None:
    raw = {"message": {"messageCode": 321, "value": "GET Abfrage Parameter fehlt"}}
    with pytest.raises(ParserError, match="Missing query parameter"):
        parser.parse([raw])


def test_parse_no_data(parser: ViennaTransportParser) -> None:
    raw = {"message": {"messageCode": 322, "value": "keine Daten in der DB vorhanden"}}
    with pytest.raises(ParserError, match="No data in API"):
        parser.parse([raw])


def test_parse_malformed_data(parser: ViennaTransportParser) -> None:
    raw = {
        "message": {"messageCode": 1, "value": "OK"},
        "data": {
            "monitors": [
                {"locationStop": {}}  # missing data
            ]
        },
    }
    with pytest.raises(ParserError, match="unexpected API response"):
        parser.parse([raw])


def _second_stop_raw() -> dict[str, Any]:
    second = copy.deepcopy(load_fixture("single_stop.json"))
    props = second["data"]["monitors"][0]["locationStop"]["properties"]
    props["attributes"]["rbl"] = 1337
    props["title"] = "Schottentor"
    return second


def test_parse_merges_stops_across_batches(parser: ViennaTransportParser) -> None:
    result = parser.parse([load_fixture("single_stop.json"), _second_stop_raw()])
    assert set(result.stops) == {2683, 1337}


def test_parse_raises_on_non_ok_batch(parser: ViennaTransportParser) -> None:
    rate_limited: dict[str, Any] = {
        "message": {"messageCode": 316, "value": "Rate limit exceeded"},
    }
    ok = load_fixture("single_stop.json")
    with pytest.raises(ParserError, match="rate limit"):
        parser.parse([ok, rate_limited])


def test_parse_raises_on_empty_list(parser: ViennaTransportParser) -> None:
    with pytest.raises(ParserError, match="No API responses"):
        parser.parse([])


def test_parse_raises_on_malformed_message(parser: ViennaTransportParser) -> None:
    malformed: dict[str, Any] = {"message": "oops"}
    ok = load_fixture("single_stop.json")
    with pytest.raises(ParserError, match="unexpected API response"):
        parser.parse([ok, malformed])


def test_parse_raises_on_non_dict_batch(parser: ViennaTransportParser) -> None:
    not_a_dict: Any = ["not", "a", "dict"]
    ok = load_fixture("single_stop.json")
    with pytest.raises(ParserError, match="unexpected API response"):
        parser.parse([ok, not_a_dict])


def test_parse_raises_on_none_data(parser: ViennaTransportParser) -> None:
    raw: dict[str, Any] = {
        "message": {"messageCode": 1, "value": "OK"},
        "data": None,
    }
    with pytest.raises(ParserError, match="unexpected API response"):
        parser.parse([raw])


def test_parse_raises_on_none_departures(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    raw["data"]["monitors"][0]["lines"][0]["departures"] = None
    with pytest.raises(ParserError, match="unexpected API response"):
        parser.parse([raw])


def test_parse_raises_on_none_departure_time(parser: ViennaTransportParser) -> None:
    raw = load_fixture("single_stop.json")
    raw["data"]["monitors"][0]["lines"][0]["departures"]["departure"][0][
        "departureTime"
    ] = None
    with pytest.raises(ParserError, match="unexpected API response"):
        parser.parse([raw])


def _traffic_raw(
    related: list[str] | None = None, reason: str | None = None
) -> dict[str, Any]:
    raw = copy.deepcopy(load_fixture("single_stop.json"))
    raw["data"]["monitors"][0]["refTrafficInfoNames"] = ["ftazS_566"]
    info: dict[str, Any] = {
        "name": "ftazS_566",
        "description": "Elevator out of service",
        "refTrafficInfoCategoryId": 1,
    }
    if related is not None:
        info["relatedLines"] = related
    if reason is not None:
        info["attributes"] = {"reason": reason}
    raw["data"]["trafficInfos"] = [info]
    raw["data"]["trafficInfoCategories"] = [{"id": 1, "name": "aufzugsinfo"}]
    return raw


def test_parse_line_traffic_info_when_related_line_matches(
    parser: ViennaTransportParser,
) -> None:
    stop = parser.parse([_traffic_raw(["5B"])]).stops[2683]
    assert stop.traffic_infos == []
    assert len(stop.lines[0].traffic_infos) == 1
    assert stop.lines[0].traffic_infos[0].description == "Elevator out of service"
    assert stop.lines[0].traffic_infos[0].category.value == "elevator"


def test_parse_stop_traffic_info_when_related_lines_missing(
    parser: ViennaTransportParser,
) -> None:
    stop = parser.parse([_traffic_raw()]).stops[2683]
    assert len(stop.traffic_infos) == 1
    assert stop.traffic_infos[0].description == "Elevator out of service"
    assert stop.lines[0].traffic_infos == []


def test_parse_stop_traffic_info_when_related_lines_do_not_match(
    parser: ViennaTransportParser,
) -> None:
    stop = parser.parse([_traffic_raw(["U4"])]).stops[2683]
    assert len(stop.traffic_infos) == 1
    assert stop.traffic_infos[0].description == "Elevator out of service"
    assert stop.lines[0].traffic_infos == []


def test_parse_empty_traffic_infos_when_no_refs(
    parser: ViennaTransportParser,
) -> None:
    stop = parser.parse([load_fixture("single_stop.json")]).stops[2683]
    assert stop.traffic_infos == []


def test_parse_traffic_info_appends_reason_to_description(
    parser: ViennaTransportParser,
) -> None:
    stop = parser.parse([_traffic_raw(reason="Out of order until 2030")]).stops[2683]
    assert stop.traffic_infos[0].description == (
        "Elevator out of service - Out of order until 2030"
    )
