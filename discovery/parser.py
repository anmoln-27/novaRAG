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
            "User-Agent": "Mozilla/5.0 (compatible; novaRAG/1.0)",
            "Accept": "application/json",
        })

    def discover_routes(self):

        url = f"{self.base_url}/openapi.json"

        for attempt in range(5):

            try:
                response = self.session.get(
                    url,
                    timeout=30
                )

                if response.status_code == 429:

                    retry_after = response.headers.get("Retry-After")

                    try:
                        wait_time = float(retry_after) if retry_after else 5
                    except ValueError:
                        wait_time = 5

                    # Cap the wait so the scan does not hang indefinitely.
                    wait_time = min(max(wait_time, 3), 30)

                    if attempt < 4:
                        print(
                            f"Target returned 429. "
                            f"Retrying in {wait_time} seconds..."
                        )
                        time.sleep(wait_time)
                        continue

                    raise RuntimeError(
                        "Target API returned HTTP 429 after multiple retries."
                    )

                response.raise_for_status()

                spec = response.json()
                break

            except requests.RequestException as e:

                if attempt == 4:
                    raise RuntimeError(
                        f"Unable to retrieve target OpenAPI specification: {e}"
                    ) from e

                wait_time = min(3 * (attempt + 1), 15)

                print(
                    f"Discovery request failed: {e}. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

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