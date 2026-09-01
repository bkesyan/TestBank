from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.generators.operation_data_generator import OperationDataGenerator
from src.main.api.utils.balance_utils import BalanceUtils
from sqlalchemy.orm import Session
import pytest
class TestDepositAccount:
    def test_deposit_account(self,db_session: Session,sender_account,login_user_request: LoginUserRequest,deposit_request: DepositRequest, api_manager: ApiManager):
        deposit_response = api_manager.user_steps.deposit_account(
            login_user_request,
            deposit_request
        )

        account_from_db = Account.get_account_by_id(
            db_session,
            sender_account.id
        )

        expected_balance = BalanceUtils.get_balance_after_deposit(
            sender_account.balance,
            deposit_request.amount
        )

        assert account_from_db.balance == deposit_response.balance, (
            "Ожидалось, что баланс счёта в БД будет совпадать"
            "с балансом из ответа API после успешного deposit"
        )

        assert account_from_db.balance == expected_balance, (
            f"Ожидался баланс {expected_balance} после deposit,"
            f"но в БД получен баланс {account_from_db.balance}"
        )

    @pytest.mark.parametrize(
        "deposit_request_with_amount",
        OperationDataGenerator.get_invalid_deposit_amounts(),
        indirect=True
    )
    def test_deposit_failed(
            self,
            db_session: Session,
            sender_account,
            login_user_request: LoginUserRequest,
            deposit_request_with_amount: DepositRequest,
            api_manager: ApiManager
    ):
        error_response = api_manager.user_steps.deposit_account(
            login_user_request,
            deposit_request_with_amount,
            response_specs=ResponseSpecs.request_bad()
        )

        account_from_db = Account.get_account_by_id(
            db_session,
            sender_account.id
        )

        assert error_response["error"] == "Amount must be between 1000 and 9000", (
            "Ожидалась ошибка валидации для суммы deposit вне допустимого диапазона"
        )

        assert account_from_db.balance == sender_account.balance, (
            "Баланс счёта не должен изменяться, "
            "если deposit завершился ошибкой валидации"
        )

    @pytest.mark.parametrize(
        "deposit_request_with_amount",
        OperationDataGenerator.get_deposit_boundary_amounts(),
        indirect=True
    )
    def test_deposit_boundaries(
            self,
            db_session: Session,
            sender_account,
            login_user_request: LoginUserRequest,
            deposit_request_with_amount: DepositRequest,
            api_manager: ApiManager
    ):
        deposit_response = api_manager.user_steps.deposit_account(
            login_user_request,
            deposit_request_with_amount
        )

        account_from_db = Account.get_account_by_id(
            db_session,
            sender_account.id
        )

        expected_balance = BalanceUtils.get_balance_after_deposit(
            sender_account.balance,
            deposit_request_with_amount.amount
        )

        assert account_from_db.balance == deposit_response.balance, (
            "Ожидалось совпадение баланса в БД "
            "с балансом из API-ответа на граничном значении deposit"
        )

        assert account_from_db.balance == expected_balance, (
            f"Ожидался баланс {expected_balance} после deposit на граничную сумму, "
            f"но в БД получен баланс {account_from_db.balance}"
        )

    def test_deposit_wrong_password(
            self,
            db_session: Session, sender_account, wrong_password_login_user_request: LoginUserRequest, deposit_request: DepositRequest,
            api_manager: ApiManager
    ):
        error_message = api_manager.user_steps.deposit_account_with_invalid_credentials(
            wrong_password_login_user_request,
            deposit_request
        )

        account_from_db = Account.get_account_by_id(
            db_session,
            sender_account.id
        )

        assert error_message == "Failed to Login", (
            "Ожидалась ошибка авторизации при попытке выполнить deposit "
            "с неверным паролем"
        )

        assert account_from_db.balance == sender_account.balance, (
            "Баланс счёта не должен изменяться, "
            "если пользователь не прошёл авторизацию"
        )

    def test_deposit_integer_overflow(
            self,
            login_user_request: LoginUserRequest,overflow_deposit_request: DepositRequest,api_manager: ApiManager
    ):
        error_response = api_manager.user_steps.deposit_account(
            login_user_request,
            overflow_deposit_request,
            response_specs=ResponseSpecs.request_internal_error()
        )

        assert error_response["error"] == "Internal server error", (
            "Ожидалась внутренняя ошибка сервера "
            "при попытке выполнить deposit с overflow accountId"
        )

    def test_deposit_nonexistent_account(
            self,
            login_user_request: LoginUserRequest,nonexistent_account_deposit_request: DepositRequest, api_manager: ApiManager
    ):
        error_response = api_manager.user_steps.deposit_account(
            login_user_request,
            nonexistent_account_deposit_request,
            response_specs=ResponseSpecs.request_not_found()
        )

        expected_error = (
            f"Account {nonexistent_account_deposit_request.accountId} not found"
        )

        assert expected_error in error_response["error"], (
            "Ожидалась ошибка о том, что банковский счёт для deposit не найден"
        )