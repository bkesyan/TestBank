from src.main.api.configs.config import Config
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.models.base_model import BaseModel
from typing import Optional
from requests import Response
import requests
import allure




class CrudRequester(HttpRequester):
    def post(self, model: Optional[BaseModel]) -> Response:
        body = model.model_dump() if model is not None else ""

        with allure.step(f"POST {Config.fetch("backendUrl").rstrip("/")}{self.endpoint.value.url.lstrip("/")}"):
            allure.attach(str(body), "Request body", allure.attachment_type.JSON)
        response = requests.post(
            url=f"{Config.fetch('backendUrl').rstrip('/')}/{self.endpoint.value.url.lstrip('/')}",
            headers = self.request_spec,
            json = body
        )

        allure.attach(
            response.text,
            "Response body",
            allure.attachment_type.JSON
        )
        self.response_spec(response)
        return response

    def delete(self, user_id: int) -> Response:
        response = requests.delete(
            url=f"{Config.fetch('backendUrl').rstrip('/')}/{self.endpoint.value.url.lstrip('/')}/{user_id}",
            headers=self.request_spec
        )
        self.response_spec(response)
        return response
