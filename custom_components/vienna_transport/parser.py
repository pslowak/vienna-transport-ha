"""Parser for Wiener Linien API responses."""

import logging
from datetime import datetime

from custom_components.vienna_transport import schema
from custom_components.vienna_transport.exceptions import ParserError
from custom_components.vienna_transport.model import (
    Departure,
    Line,
    Stop,
    StopProperties,
    TrafficInfo,
    TrafficInfoCategory,
    TransportData,
    Vehicle,
)
from custom_components.vienna_transport.schema import MessageCode

_LOGGER = logging.getLogger(__name__)

_ERRORS: dict[int, str] = {
    MessageCode.DB_UNAVAILABLE: "API unavailable",
    MessageCode.STOP_NOT_FOUND: "Stop not found",
    MessageCode.RATE_LIMIT: "API rate limit reached",
    MessageCode.INVALID_PARAM: "Invalid query parameter",
    MessageCode.MISSING_PARAM: "Missing query parameter",
    MessageCode.NO_DATA: "No data in API",
}


class ViennaTransportParser:
    """Parser for transforming validated API responses into transport models."""

    def parse(self, responses: list[schema.Response]) -> TransportData:
        """Parse validated API responses into transport data.

        Args:
            responses: Validated responses from the Wiener Linien monitor API,
                one per batch.

        Returns:
            Merged transport data across all batches.

        Raises:
            ParserError: If responses is empty or any response reports an error.

        """
        if not responses:
            raise ParserError("No API responses to parse")

        _LOGGER.debug("Parsing %d batch(es)", len(responses))
        stops: dict[int, Stop] = {}
        for index, response in enumerate(responses, start=1):
            _LOGGER.debug("Parsing batch %d/%d", index, len(responses))
            stops.update(self._parse_one(response))

        _LOGGER.debug("Parsed %d stop(s) from %d batch(es)", len(stops), len(responses))
        return TransportData(stops=stops)

    @staticmethod
    def _parse_one(response: schema.Response) -> dict[int, Stop]:
        if not isinstance(response, schema.OkResponse):
            code = response.message.message_code
            reason = _ERRORS.get(code)
            value = response.message.value
            detail = f": {value}" if value else ""
            error = (
                f"{reason} (message code {code})"
                if reason
                else f"Unexpected message code {code}{detail}"
            )
            _LOGGER.warning("%s", error)
            raise ParserError(error)

        data = response.data
        info_by_name = {info.name: info for info in data.traffic_infos or []}
        stops = {}
        for monitor in data.monitors:
            stop = ViennaTransportParser._parse_stop(monitor)
            refs = monitor.ref_traffic_info_names or []
            ViennaTransportParser._attach_traffic_infos(stop, refs, info_by_name)
            stops[stop.props.id] = stop
        return stops

    @staticmethod
    def _parse_stop(monitor: schema.Monitor) -> Stop:
        props = monitor.location_stop.properties
        return Stop(
            props=StopProperties(id=props.attributes.rbl, name=props.title),
            lines=[ViennaTransportParser._parse_line(line) for line in monitor.lines],
            traffic_infos=[],
        )

    @staticmethod
    def _attach_traffic_infos(
        stop: Stop, refs: list[str], info_by_name: dict[str, schema.TrafficInfo]
    ) -> None:
        referenced = [
            info_by_name[ref] for ref in dict.fromkeys(refs) if ref in info_by_name
        ]
        for raw_info in referenced:
            info = ViennaTransportParser._parse_traffic_info(raw_info)
            target_lines = [
                line for line in stop.lines if line.name in raw_info.related_lines
            ]
            if not target_lines:
                stop.traffic_infos.append(info)
            for line in target_lines:
                line.traffic_infos.append(info)

    @staticmethod
    def _parse_traffic_info(info: schema.TrafficInfo) -> TrafficInfo:
        reason = info.attributes.reason if info.attributes else None
        description = f"{info.description} - {reason}" if reason else info.description
        return TrafficInfo(
            description=description, category=TrafficInfoCategory.ELEVATOR
        )

    @staticmethod
    def _parse_line(line: schema.Line) -> Line:
        line_vehicle = Vehicle(
            name=line.name, type=line.type, towards=line.towards, cooling=False
        )
        departures = [
            ViennaTransportParser._parse_departure(departure, line_vehicle)
            for departure in line.departures.departure
        ]
        return Line(name=line.name, departures=departures, traffic_infos=[])

    @staticmethod
    def _parse_departure(
        departure: schema.Departure, line_vehicle: Vehicle
    ) -> Departure:
        if departure.vehicle is None:
            _LOGGER.debug(
                "No vehicle info provided for line %s, falling back to line properties",
                line_vehicle.name,
            )
            vehicle = line_vehicle
        else:
            vehicle = ViennaTransportParser._parse_vehicle(departure.vehicle)
        times = departure.departure_time
        return Departure(
            time_planned=ViennaTransportParser._either(
                times.time_planned, times.time_real
            ),
            time_real=ViennaTransportParser._either(
                times.time_real, times.time_planned
            ),
            vehicle=vehicle,
        )

    @staticmethod
    def _either(first: datetime | None, second: datetime | None) -> datetime:
        time = first if first is not None else second
        if time is None:
            raise ParserError("Both timePlanned and timeReal are missing")
        return time

    @staticmethod
    def _parse_vehicle(vehicle: schema.Vehicle) -> Vehicle:
        return Vehicle(
            name=vehicle.name,
            type=vehicle.type,
            towards=vehicle.towards,
            cooling=vehicle.cooling,
        )
