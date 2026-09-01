from sqlalchemy.orm import Session
from src.main.api.utils.balance_utils import BalanceUtils
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.models.credit_table import Credit
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.fixtures.user_fixture import credit_login_user_request
from src.main.api.specs.response_specs import ResponseSpecs

class TestRepayRequest:
    def test_repay_request(self,db_session: Session,credit_account_with_repay_deposit,credit_request,credit_login_user_request,repay_deposit_request,
                           full_repay_request,
                           api_manager: ApiManager):

        repay_response = api_manager.user_steps.repay_credit(
            credit_login_user_request,
            full_repay_request
        )

        assert repay_response.creditId == full_repay_request.creditId,(
            f"В response вернулся другой ID кредита"
        )
        assert repay_response.amountDeposited == full_repay_request.amount,(
            f"В response указана неправильная сумма погашения"
        )

        account_from_db = Account.get_account_by_id(
            db_session,
            credit_account_with_repay_deposit.id
        )
        expected_balance = BalanceUtils.get_balance_after_credit_deposit_and_repay(
            credit_account_with_repay_deposit.balance,
            credit_request.amount,
            repay_deposit_request.amount,
            full_repay_request.amount
)
        assert account_from_db.balance == expected_balance,(
            f"Баланс счёта после полного погашения не соответствует expected value"
        )
        credit_from_db = Credit.get_credit_by_id(db_session, full_repay_request.creditId)
        assert credit_from_db.balance == 0, (
            f"После полного погашения остаток долга должен быть 0"
        )

    def test_repay_amount_exceeds_debt(self, db_session: Session, credit_login_user_request,credit_account_with_repay_deposit,
                                       credit_request,
                                       repay_deposit_request,
                                       repay_request_exceeds_debt,
                                       api_manager: ApiManager):

        error_response = api_manager.user_steps.repay_credit(
            credit_login_user_request, repay_request_exceeds_debt, response_specs=ResponseSpecs.request_unprocessable()
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account_with_repay_deposit.id)
        credit_from_db = Credit.get_credit_by_id(db_session, repay_request_exceeds_debt.creditId)

        balance_after_credit = BalanceUtils.get_balance_after_credit(
            credit_account_with_repay_deposit.balance,
            credit_request.amount
        )

        expected_account_balance = BalanceUtils.get_balance_after_deposit(
            balance_after_credit,
            repay_deposit_request.amount
        )

        expected_credit_balance = BalanceUtils.get_credit_balance_after_request(
            credit_request.amount
        )
        assert "error" in error_response, (
            "Ожидался error response при попытке погасить сумму больше текущего долга"
        )
        assert account_from_db.balance == expected_account_balance, (
            "Account balance не должен измениться, если repayment больше долга отклонён."
        )
        assert credit_from_db.balance == expected_credit_balance, (
            "Остаток долга по credit не должен измениться, если repayment отклонён."
        )

    def test_repay_amount_less_than_debt(
            self, db_session: Session, credit_login_user_request,
            credit_account_with_repay_deposit,
            credit_request,
            repay_deposit_request,
            repay_request_less_than_debt,
            api_manager: ApiManager
    ):
        error_response = api_manager.user_steps.repay_credit(
            credit_login_user_request, repay_request_less_than_debt,
            response_specs=ResponseSpecs.request_unprocessable()
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account_with_repay_deposit.id)
        credit_from_db = Credit.get_credit_by_id(db_session, repay_request_less_than_debt.creditId)

        balance_after_credit = BalanceUtils.get_balance_after_credit(
            credit_account_with_repay_deposit.balance,
            credit_request.amount
        )

        expected_account_balance = BalanceUtils.get_balance_after_deposit(
            balance_after_credit,
            repay_deposit_request.amount
        )

        expected_credit_balance = BalanceUtils.get_credit_balance_after_request(
            credit_request.amount
        )

        assert "error" in error_response, (
            "Ожидался error response при попытке погасить сумму меньше текущего долга."
        )
        assert account_from_db.balance == expected_account_balance, (
            "Account balance не должен измениться, если частичное погашение отклонено."
        )
        assert credit_from_db.balance == expected_credit_balance, (
            "Остаток долга по credit не должен измениться, если частичное погашение отклонено."
        )

    def test_repay_nonexistent_credit(
            self, db_session: Session,
            credit_login_user_request,
            credit_account_with_repay_deposit,
            repay_deposit_request,
            repay_request_nonexistent_credit,
            api_manager: ApiManager
    ):
        error_response = api_manager.user_steps.repay_credit(
            credit_login_user_request,
            repay_request_nonexistent_credit,
            response_specs=ResponseSpecs.request_unprocessable()
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account_with_repay_deposit.id)

        expected_account_balance = BalanceUtils.get_balance_after_deposit(
            credit_account_with_repay_deposit.balance,
            repay_deposit_request.amount
        )

        assert "error" in error_response, (
            "Ожидался error response при попытке погасить несуществующий credit"
        )
        assert account_from_db.balance == expected_account_balance, (
            "Account balance не должен измениться, если указанный credit не существует"
        )
    def test_repay_wrong_password(self, db_session: Session, credit_account,credit_request,wrong_credit_login_user_request,
                                  repay_request_for_active_credit,
                                  api_manager: ApiManager):

        error_response = api_manager.user_steps.repay_credit(
            wrong_credit_login_user_request,
            repay_request_for_active_credit
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        expected_balance = BalanceUtils.get_balance_after_credit(
            credit_account.balance,
            credit_request.amount
        )

        assert account_from_db.balance == expected_balance, (
            "Баланс счёта не должен меняться при попытке погашения кредита "
            "с неверным паролем"
        )
        assert "Failed to Login" in error_response["error"], (
            "Ожидалась ошибка авторизации при попытке погасить кредит с неверным паролем"
        )

    def test_repay_insufficient_funds(self, db_session: Session, credit_login_user_request,credit_account,credit_request,
                                      repay_request_insufficient_funds,
                                      api_manager: ApiManager):
        error_response = api_manager.user_steps.repay_credit(
            credit_login_user_request, repay_request_insufficient_funds, response_specs=ResponseSpecs.request_unprocessable()
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        expected_balance = BalanceUtils.get_balance_after_credit(
            credit_account.balance,
            credit_request.amount
        )
        assert "Insufficient funds" in error_response["error"],(
            "В ответе должна быть ошибка Insufficient funds."
        )
        assert account_from_db.balance == expected_balance, (
            f"Баланс счёта не должен меняться, если погашение отклонено из-за недостатка средств."
        )

