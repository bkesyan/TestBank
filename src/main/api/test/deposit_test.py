from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.specs.response_specs import ResponseSpecs
from sqlalchemy.orm import Session
import pytest
class TestDepositAccount:
    def test_deposit_account(self, db_session: Session, create_user_request: CreateUserRequest,
                             api_manager: ApiManager):
        account_response = api_manager.user_steps.create_account(create_user_request)
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )

        deposit_request = DepositRequest(accountId=account_response.id, amount=5000)


        deposit_response = api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        assert account_from_db.balance == deposit_response.balance
        assert account_from_db.balance == account_response.balance + deposit_request.amount

    @pytest.mark.parametrize("amount", [999, 9001])
    def test_deposit_failed(self, db_session, create_user_request, api_manager, amount):
        account_response = api_manager.user_steps.create_account(create_user_request)
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )
        deposit_request = DepositRequest(accountId=account_response.id, amount=amount)
        error_response = api_manager.user_steps.deposit_account(
            login_user_request, deposit_request, response_specs=ResponseSpecs.request_bad()
        )
        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        assert error_response["error"] == "Amount must be between 1000 and 9000"
        assert account_from_db.balance == account_response.balance

    @pytest.mark.parametrize("amount", [1000, 9000])
    def test_deposit_boundaries(self, db_session: Session, create_user_request: CreateUserRequest,
                                api_manager: ApiManager, amount):
        account_response = api_manager.user_steps.create_account(create_user_request)
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )
        deposit_request = DepositRequest(accountId=account_response.id, amount=amount)
        deposit_response = api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        assert account_from_db.balance == deposit_response.balance
        assert account_from_db.balance == account_response.balance + deposit_request.amount


    def test_deposit_wrong_password(self, db_session:Session, create_user_request: CreateUserRequest, api_manager: ApiManager):
        account_response = api_manager.user_steps.create_account(create_user_request)
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password="wrong_password_123"
        )

        deposit_request = DepositRequest(accountId=account_response.id, amount=5000)
        with pytest.raises(Exception, match="Failed to Login"):
            api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        account_from_db = Account.get_account_by_id(db_session, account_response.id)

        assert account_from_db.balance == account_response.balance

    def test_deposit_integer_overflow(self, create_user_request: CreateUserRequest, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )
        deposit_request = DepositRequest(accountId=9999999999, amount=5000)

        error_response = api_manager.user_steps.deposit_account(
            login_user_request, deposit_request, response_specs=ResponseSpecs.request_internal_error()
        )

        assert error_response["error"] == "Internal server error"

    def test_deposit_nonexistent_account(self,create_user_request: CreateUserRequest, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )

        deposit_request = DepositRequest(accountId=999999999, amount=5000)

        error_response = api_manager.user_steps.deposit_account(
            login_user_request,
            deposit_request,
            response_specs=ResponseSpecs.request_not_found()
        )

        assert "Account 999999999 not found" in error_response["error"]