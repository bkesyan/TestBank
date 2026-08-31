from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.models.credit_table import Credit
from src.main.api.models.credit_request import CreditRequest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.models.login_user_request import LoginUserRequest

class TestCreditRequest:
    def test_credit_request(self,db_session: Session,credit_user_request,api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        credit_request = CreditRequest(accountId=account_response.id,amount=5000,termMonths=12)

        credit_response = api_manager.user_steps.request_credit(login_user_request, credit_request)


        account_from_db = Account.get_account_by_id(db_session, account_response.id)
        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)

        assert account_from_db.balance == (
                account_response.balance + credit_request.amount
        )
        assert credit_from_db.balance == -credit_request.amount
        assert credit_from_db.amount == credit_request.amount
        assert credit_from_db.term_months == credit_request.termMonths

    def test_second_credit_blocked_while_first_active(self, db_session: Session, credit_user_request,
                                                      api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=credit_user_request.username,
            password=credit_user_request.password
        )
        account_response = api_manager.user_steps.create_account(credit_user_request)
        first_credit = CreditRequest(accountId=account_response.id, amount=5000, termMonths=12)
        api_manager.user_steps.request_credit(login_user_request, first_credit)

        second_account = api_manager.user_steps.create_account(credit_user_request)
        second_credit = CreditRequest(accountId=second_account.id, amount=5000, termMonths=12)

        error_response = api_manager.user_steps.request_credit(
            login_user_request, second_credit, response_specs=ResponseSpecs.request_not_found()
        )
        assert "Only one active credit allowed per user" in error_response["error"]

