import json
import time
from http import HTTPStatus
import allure
from requests import Session


class ApiClient:
    def __init__(self, session: Session, base_url: str = ""):
        self.session = session
        self.base_url = base_url.rstrip("/")

    def _build_url(self, endpoint: str) -> str:
        if self.base_url and not endpoint.startswith(("http://", "https://")):
            endpoint = endpoint.lstrip("/")
            return f"{self.base_url}/{endpoint}"
        return endpoint

    def _send(self, method: str, endpoint: str, **kwargs):
        full_url = self._build_url(endpoint)

        timestamp = time.time() + 5
        while time.time() < timestamp:
            response = self.session.request(method=method, url=full_url, **kwargs)

            if isinstance(response.request.body, bytes):
                body = response.request.body.decode(encoding="utf-8")
            else:
                body = response.request.body

            try:
                if body:
                    body = json.dumps(json.loads(body), indent=4, ensure_ascii=False)
            except:
                pass

            try:
                response_body = json.dumps(response.json(), indent=4, ensure_ascii=False)
            except:
                response_body = response.text

            allure.attach(
                body=f"=== REQUEST ===\n"
                     f"URL: {response.request.url}\n"
                     f"Method: {response.request.method}\n"
                     f"Headers: {json.dumps(dict(response.request.headers), indent=4, ensure_ascii=False)}\n"
                     f"Body: {body if body else 'No body'}\n\n"
                     f"=== RESPONSE ===\n"
                     f"Status Code: {response.status_code}\n"
                     f"Headers: {json.dumps(dict(response.headers), indent=4, ensure_ascii=False)}\n"
                     f"Body: {response_body}",
                name=f"{response.request.method} {response.request.url}",
                attachment_type=allure.attachment_type.TEXT,
            )

            try:
                response_data = response.json()
                if (response.status_code == HTTPStatus.BAD_REQUEST and
                        response_data.get("message") == "Лимит запросов превышен"):
                    time.sleep(1)
                else:
                    break
            except:
                break
        else:
            raise AssertionError("Не удалось прорваться через rate limiter")

        return response

    @allure.step("GET {endpoint}")
    def get(self, endpoint: str, **kwargs):
        return self._send("GET", endpoint, **kwargs)

    @allure.step("POST {endpoint}")
    def post(self, endpoint: str, **kwargs):
        return self._send("POST", endpoint, **kwargs)

    @allure.step("PATCH {endpoint}")
    def patch(self, endpoint: str, **kwargs):
        return self._send("PATCH", endpoint, **kwargs)

    @allure.step("PUT {endpoint}")
    def put(self, endpoint: str, **kwargs):
        return self._send("PUT", endpoint, **kwargs)