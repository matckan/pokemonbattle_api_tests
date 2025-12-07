import json
import time
from http import HTTPStatus
import allure
from requests import Session


class ApiClient:
    def __init__(self, session: Session):
        self.session = session

    def _send(self, method: str, url: str, **kwargs):
        timestamp = time.time() + 5

        while time.time() < timestamp:
            response = self.session.request(method=method, url=url, **kwargs)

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

    @allure.step("GET {url}")
    def get(self, url: str, **kwargs):
        return self._send("GET", url, **kwargs)

    @allure.step("POST {url}")
    def post(self, url: str, **kwargs):
        return self._send("POST", url, **kwargs)

    @allure.step("PATCH {url}")
    def patch(self, url: str, **kwargs):
        return self._send("PATCH", url, **kwargs)

    @allure.step("PUT {url}")
    def put(self, url: str, **kwargs):
        return self._send("PUT", url, **kwargs)