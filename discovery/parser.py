import os
import time
import requests


class DiscoveryEngine:

    def __init__(self):
        self.base_url = os.getenv(
            "TARGET_URL",
            "http://127.0.0.1:8080"
        ).rstrip("/")

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "novaRAG/1.0",
            "Accept": "application/json",
        })

    def discover_routes(self):

        url = f"{self.base_url}/openapi.json"

        last_response = None

        for attempt in range(3):

            try:
                response = self.session.get(
                    url,
                    timeout=15
                )

                last_response = response

                if response.status_code == 429:

                    retry_after = response.headers.get("Retry-After")

                    if retry_after:
                        try:
                            wait_time = min(float(retry_after), 10)
                        except ValueError:
                            wait_time = 2 ** attempt
                    else:
                        wait_time = 2 ** attempt

                    if attempt < 2:
                        time.sleep(wait_time)
                        continue

                response.raise_for_status()

                spec = response.json()

                break

            except requests.RequestException:

                if attempt == 2:
                    raise

                time.sleep(2 ** attempt)

        else:
            if last_response is not None:
                last_response.raise_for_status()

            raise RuntimeError(
                "Unable to retrieve target OpenAPI specification."
            )

        paths = spec.get("paths", {})
        schemas = spec.get("components", {}).get("schemas", {})

        endpoints = []

        for path, methods in paths.items():

            if (
                path.startswith("/docs")
                or path.startswith("/redoc")
                or path.startswith("/openapi")
            ):
                continue

            for method, details in methods.items():

                # OpenAPI can contain non-HTTP keys.
                if method.lower() not in {
                    "get",
                    "post",
                    "put",
                    "patch",
                    "delete",
                    "options",
                    "head"
                }:
                    continue

                endpoint = {
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "fields": {}
                }

                request_body = details.get("requestBody")

                if request_body:

                    content = request_body.get("content", {})

                    json_schema = content.get(
                        "application/json",
                        {}
                    )

                    schema = json_schema.get(
                        "schema",
                        {}
                    )

                    ref = schema.get("$ref")

                    if ref:

                        schema_name = ref.split("/")[-1]

                        schema_obj = schemas.get(
                            schema_name,
                            {}
                        )

                        props = schema_obj.get(
                            "properties",
                            {}
                        )

                        for name, value in props.items():

                            endpoint["fields"][name] = value.get(
                                "type",
                                "unknown"
                            )

                endpoints.append(endpoint)

        return endpoints