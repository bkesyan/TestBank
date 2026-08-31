from src.main.api.configs.config import Config
from src.main.api.foundation.http_requester import HttpRequester
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.models.base_model import BaseModel
from typing import Optional
import allure

class ValidateCrudRequester(HttpRequester):
    def __init__(self, request_spec,endpoint,response_spec):
        super().__init__(request_spec,endpoint,response_spec)
        self.crud_requester = CrudRequester(
            request_spec = request_spec,
            endpoint = endpoint,
            response_spec = response_spec
        )

    def post(self, model: Optional[BaseModel] = None):
        response = self.crud_requester.post(model)
        response_model = self.endpoint.value.response_model

        with allure.step(
                f"POST {Config.fetch('backendUrl').rstrip('/')}"
                f"{self.endpoint.value.url.lstrip('/')}"
                " and Validated Model"
        ):
            if response_model is not None:
                allure.attach(
                    f"Validated Model response: {response_model.__name__}"
                )
            else:
                allure.attach(
                    "Response model is not configured"
                )

        self.response_spec(response)

        if response_model is None:
            return response.json()

        if response.ok:
            return response_model.model_validate(response.json())

        return response.json()
    def delete(self, user_id: int):
        response = self.crud_requester.delete(user_id)
        self.response_spec(response)
        return self.endpoint.value.response_model.model_validate(response.json())
