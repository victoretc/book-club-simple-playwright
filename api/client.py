import json
import uuid
from json.decoder import JSONDecodeError
from typing import Any

import httpx
import structlog
from curlify2 import Curlify

from api.configuration import Configuration


class Logging:
    def __init__(self, configuration: Configuration) -> None:
        self.configuration = configuration
        self.log = structlog.get_logger(__name__).bind(service="api")

    def log_request(self, method: str, url: str, **kwargs: Any) -> None:
        log = self.log.bind(event_id=str(uuid.uuid4()))
        json_data = kwargs.get("json")
        content = kwargs.get("content")
        try:
            if content:
                json_data = json.loads(content)
        except JSONDecodeError:
            ...

        msg = dict(
            event="Request",
            method=method,
            path=url,
            host=self.configuration.base_url,
            params=kwargs.get("params"),
            headers=kwargs.get("headers"),
            data=kwargs.get("data"),
        )

        if isinstance(json_data, dict):
            msg["json"] = json_data

        log.msg(**msg)

    def log_response(self, response: httpx.Response) -> None:
        log = self.log.bind(event_id=str(uuid.uuid4()))
        curl = Curlify(response.request).to_curl()
        print(curl)
        log.msg(
            event="Response",
            status_code=response.status_code,
            headers=dict(response.headers),
            content=self._get_json(response),
        )

    @staticmethod
    def _get_json(response: httpx.Response) -> dict[str, Any] | bytes:
        try:
            return response.json()
        except JSONDecodeError:
            return response.content


class Client(httpx.Client):
    def __init__(self, configuration: Configuration) -> None:
        self.configuration = configuration
        super().__init__(
            base_url=self.configuration.base_url, **self.configuration.kwargs
        )
        self._logger = Logging(self.configuration)

    def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:  # type: ignore
        raise_for_status = kwargs.pop("raise_for_status", True)
        if not self.configuration.disable_log:
            self._logger.log_request(method, url, **kwargs)

        response = super().request(method, url, **kwargs)

        if not self.configuration.disable_log:
            self._logger.log_response(response)

        if raise_for_status:
            response.raise_for_status()
        return response

    def get(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("GET", url, **kwargs)

    def post(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("POST", url, **kwargs)

    def put(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("PUT", url, **kwargs)

    def patch(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("PATCH", url, **kwargs)

    def delete(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("DELETE", url, **kwargs)

    def head(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("HEAD", url, **kwargs)

    def options(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return self.request("OPTIONS", url, **kwargs)


class AsyncClient(httpx.AsyncClient):
    def __init__(self, configuration: Configuration) -> None:
        self.configuration = configuration
        super().__init__(
            base_url=self.configuration.base_url, **self.configuration.kwargs
        )
        self._logger = Logging(configuration)

    async def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:  # type: ignore
        raise_for_status = kwargs.pop("raise_for_status", True)
        if not self.configuration.disable_log:
            self._logger.log_request(method, url, **kwargs)

        response = await super().request(method, url, **kwargs)

        if not self.configuration.disable_log:
            self._logger.log_response(response)

        if raise_for_status:
            response.raise_for_status()
        return response

    async def get(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("GET", url, **kwargs)

    async def post(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("POST", url, **kwargs)

    async def put(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("PUT", url, **kwargs)

    async def patch(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("PATCH", url, **kwargs)

    async def delete(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("DELETE", url, **kwargs)

    async def head(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("HEAD", url, **kwargs)

    async def options(self, url, **kwargs: Any) -> httpx.Response:  # type: ignore[override]
        return await self.request("OPTIONS", url, **kwargs)
