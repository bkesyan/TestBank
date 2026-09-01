from sqlalchemy.orm import Session
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.models.credit_table import Credit
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.utils.balance_utils import BalanceUtils

class TestCreditRequest:
    def test_credit_request(
            self,
            db_session: Session,credit_login_user_request,credit_account,credit_request,api_manager: ApiManager):

        credit_response = api_manager.user_steps.request_credit(credit_login_user_request, credit_request)
        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)

        expected_account_balance = BalanceUtils.get_balance_after_credit(
            credit_account.balance,
            credit_request.amount
        )

        expected_credit_balance = BalanceUtils.get_credit_balance_after_request(
            credit_request.amount
        )

        assert account_from_db.balance == expected_account_balance, (
            f"Ожидался баланс счёта {expected_account_balance} после выдачи кредита, "
            f"но в БД получен {account_from_db.balance}"
        )

        assert credit_from_db.balance == expected_credit_balance, (
            f"Ожидался баланс кредита { expected_credit_balance}, "
            f"но в БД получен {credit_from_db.balance}")

        assert credit_from_db.amount == credit_request.amount, (
            f"Ожидалась сумма кредита {credit_request.amount}, "
            f"но в БД получен {credit_from_db.amount}")

        assert credit_from_db.term_months == credit_request.termMonths, (
            f"Ожидался срок кредита {credit_request.termMonths} месяцев, "
            f"но в БД получен {credit_from_db.term_months} месяцев")

    def test_second_credit_blocked_while_first_active(self,active_credit,credit_login_user_request, second_credit_request,
                                                      api_manager: ApiManager):

        error_response = api_manager.user_steps.request_credit(
            credit_login_user_request, second_credit_request, response_specs=ResponseSpecs.request_not_found()
        )
        assert "Only one active credit allowed per user" in error_response["error"], (
            "Ожидалась ошибка о запрете второго активного кредита для пользователя"
        )

