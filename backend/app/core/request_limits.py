import asyncio

from fastapi.responses import JSONResponse


class BodyLimitError(Exception):

    def __init__(self, status_code, message):

        self.status_code = status_code
        self.message = message


class RequestBodyLimitMiddleware:

    def __init__(
        self,
        app,
        enabled=True,
        max_size=1024 * 1024,
        read_timeout=10
    ):

        self.app = app
        self.enabled = enabled
        self.max_size = max_size
        self.read_timeout = read_timeout

    async def __call__(self, scope, receive, send):

        if (
            not self.enabled
            or scope["type"] != "http"
            or scope["method"] not in ("POST", "PUT", "PATCH")
        ):

            await self.app(scope, receive, send)
            return

        async def reject(status_code, message):

            response = JSONResponse(
                status_code=status_code,
                content={"detail": message}
            )

            await response(scope, receive, send)

        lengths = [
            value
            for key, value in scope.get("headers", [])
            if key.lower() == b"content-length"
        ]

        if not lengths:

            await reject(411, "Content-Length required.")
            return

        if (
            len(lengths) != 1
            or not lengths[0].isdigit()
            or len(lengths[0]) > 20
        ):

            await reject(400, "Invalid Content-Length.")
            return

        declared_size = int(lengths[0])

        if declared_size > self.max_size:

            await reject(413, "Request body too large.")
            return

        buffer = bytearray()

        try:

            async with asyncio.timeout(self.read_timeout):

                while True:

                    message = await receive()

                    if message["type"] == "http.disconnect":
                        return

                    if message["type"] != "http.request":

                        raise BodyLimitError(
                            400,
                            "Invalid request body."
                        )

                    chunk = message.get("body", b"")

                    new_size = len(buffer) + len(chunk)

                    if new_size > self.max_size:

                        raise BodyLimitError(
                            413,
                            "Request body too large."
                        )

                    if new_size > declared_size:

                        raise BodyLimitError(
                            400,
                            "Content-Length mismatch."
                        )

                    buffer.extend(chunk)

                    if not message.get("more_body", False):
                        break

        except TimeoutError:

            await reject(408, "Request body timed out.")
            return

        except BodyLimitError as error:

            await reject(
                error.status_code,
                error.message
            )

            return

        if len(buffer) != declared_size:

            await reject(400, "Content-Length mismatch.")
            return

        body = bytes(buffer)
        del buffer

        delivered = False

        async def replay_body():

            nonlocal delivered

            if not delivered:

                delivered = True

                return {
                    "type": "http.request",
                    "body": body,
                    "more_body": False
                }

            return await receive()

        await self.app(scope, replay_body, send)