from sqlalchemy.orm import Session
import pytest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.models.credit_table import Credit
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.repay_request import RepayRequest
from src.main.api.specs.response_specs import ResponseSpecs

class TestRepayRequest:
    def test_repay_request(self,db_session: Session,credit_user_request,api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        credit_request = CreditRequest(accountId=account_response.id, amount=5000, termMonths=12)
        credit_response = api_manager.user_steps.request_credit(login_user_request,credit_request)
        deposit_request = DepositRequest(accountId=account_response.id, amount=5000)
        api_manager.user_steps.deposit_account(login_user_request,deposit_request)
        repay_request = RepayRequest(creditId=credit_response.creditId,accountId=account_response.id,amount=5000)

        repay_response = api_manager.user_steps.repay_credit(
            login_user_request,
            repay_request
        )

        assert repay_response.creditId == credit_response.creditId
        assert repay_response.amountDeposited == repay_request.amount

        account_from_db = Account.get_account_by_id(
            db_session,
            account_response.id
        )
        expected_balance = credit_request.amount + deposit_request.amount - repay_request.amount
        assert account_from_db.balance == expected_balance
        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)
        assert credit_from_db.balance == 0

    def test_repay_amount_exceeds_debt(self, db_session: Session, credit_user_request, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        credit_request = CreditRequest(accountId=account_response.id, amount=5000, termMonths=12)
        credit_response = api_manager.user_steps.request_credit(login_user_request, credit_request)

        deposit_request = DepositRequest(accountId=account_response.id, amount=9000)
        api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        repay_request = RepayRequest(creditId=credit_response.creditId, accountId=account_response.id, amount=10000)
        error_response = api_manager.user_steps.repay_credit(
            login_user_request, repay_request, response_specs=ResponseSpecs.request_unprocessable()
        )

        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)

        assert "error" in error_response
        assert account_from_db.balance == credit_request.amount + deposit_request.amount
        assert credit_from_db.balance == -credit_request.amount

    def test_repay_nonexistent_credit(self, db_session: Session, credit_user_request, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        deposit_request = DepositRequest(accountId=account_response.id, amount=5000)
        api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        repay_request = RepayRequest(creditId=999999999, accountId=account_response.id, amount=1000)
        error_response = api_manager.user_steps.repay_credit(
            login_user_request, repay_request, response_specs=ResponseSpecs.request_not_found()
        )

        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        assert "not found" in error_response["error"].lower()
        assert account_from_db.balance == deposit_request.amount

    def test_repay_wrong_password(self, db_session: Session, credit_user_request, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        credit_request = CreditRequest(accountId=account_response.id, amount=5000, termMonths=12)
        credit_response = api_manager.user_steps.request_credit(login_user_request, credit_request)

        wrong_login = LoginUserRequest(username=credit_user_request.username, password="wrong_password_123")
        repay_request = RepayRequest(creditId=credit_response.creditId, accountId=account_response.id, amount=1000)

        with pytest.raises(Exception, match="Failed to Login"):
            api_manager.user_steps.repay_credit(wrong_login, repay_request)

        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        assert account_from_db.balance == credit_request.amount

    def test_repay_insufficient_funds(self, db_session: Session, credit_user_request, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        credit_request = CreditRequest(accountId=account_response.id, amount=5000, termMonths=12)
        credit_response = api_manager.user_steps.request_credit(login_user_request, credit_request)

        repay_request = RepayRequest(creditId=credit_response.creditId, accountId=account_response.id, amount=999999)
        error_response = api_manager.user_steps.repay_credit(
            login_user_request, repay_request, response_specs=ResponseSpecs.request_unprocessable()
        )

        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        assert "Insufficient funds" in error_response["error"]
        assert account_from_db.balance == credit_request.amount

    def test_repay_amount_less_than_debt(self, db_session: Session, credit_user_request, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        credit_request = CreditRequest(accountId=account_response.id, amount=5000, termMonths=12)
        credit_response = api_manager.user_steps.request_credit(login_user_request, credit_request)

        deposit_request = DepositRequest(accountId=account_response.id, amount=9000)
        api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        repay_request = RepayRequest(creditId=credit_response.creditId, accountId=account_response.id, amount=2000)
        error_response = api_manager.user_steps.repay_credit(
            login_user_request, repay_request, response_specs=ResponseSpecs.request_unprocessable()
        )

        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)
        assert "error" in error_response
        assert credit_from_db.balance == -credit_request.amount