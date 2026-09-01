
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.repay_request import RepayRequest
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.specs.requests_specs import RequestsSpecs, AuthenticationError
from src.main.api.foundation.endpoint import Endpoint

class UserSteps(BaseSteps):
    def create_account(self, create_user_request: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestsSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_created()
        ).post()
        return response

    def deposit_account(self, login_user_request: LoginUserRequest, deposit_request: DepositRequest, response_specs=ResponseSpecs.request_ok()):
        response = ValidateCrudRequester(
            RequestsSpecs.auth_headers(username=login_user_request.username, password=login_user_request.password),
            Endpoint.DEPOSIT_ACCOUNT,
            response_specs
        ).post(deposit_request)
        return response

    def deposit_account_with_invalid_credentials(
            self,
            login_user_request: LoginUserRequest,
            deposit_request: DepositRequest
    ) -> str | None:
        try:
            self.deposit_account(
                login_user_request,
                deposit_request
            )
        except Exception as error:
            return str(error)

        return None

    def transfer_account(self, login_user_request: LoginUserRequest, transfer_request: TransferRequest, response_specs=ResponseSpecs.request_ok()):
        response = ValidateCrudRequester(
            RequestsSpecs.auth_headers(username=login_user_request.username, password=login_user_request.password),
            Endpoint.TRANSFER_ACCOUNT,
            response_specs
        ).post(transfer_request)
        return response

    def request_credit(self, login_user_request: LoginUserRequest, credit_request: CreditRequest,
                       response_specs=ResponseSpecs.request_created()):
        response = ValidateCrudRequester(
            RequestsSpecs.auth_headers(username=login_user_request.username, password=login_user_request.password),
            Endpoint.REQUEST_CREDIT,
            response_specs
        ).post(credit_request)
        return response

    def repay_credit(self, login_user_request: LoginUserRequest, repay_request: RepayRequest,
                     response_specs=ResponseSpecs.request_ok()):
        try:
            response = ValidateCrudRequester(
                RequestsSpecs.auth_headers(
                    username=login_user_request.username,
                    password=login_user_request.password
                ),
                Endpoint.REPAY_CREDIT,
                response_specs
            ).post(repay_request)
            return response

        except AuthenticationError as error:
            return {
                "error": str(error)
            }

