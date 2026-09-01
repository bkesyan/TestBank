
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.utils.balance_utils import BalanceUtils



class TestTransfer:
    def test_transfer_valid(
            self,
            db_session: Session,
            sender_account_with_deposit,receiver_account,login_user_request,transfer_request: TransferRequest,api_manager: ApiManager
    ):
        api_manager.user_steps.transfer_account(
            login_user_request,
            transfer_request
        )

        sender_from_db = Account.get_account_by_id(
            db_session,
            sender_account_with_deposit.id
        )
        receiver_from_db = Account.get_account_by_id(
            db_session,
            receiver_account.id
        )

        expected_sender_balance = (
            BalanceUtils.get_balance_after_deposit_and_transfer(
                sender_account_with_deposit.balance,
                transfer_request.amount,
                transfer_request.amount
            )
        )
        expected_receiver_balance = (
            BalanceUtils.get_balance_after_transfer_receiver(
                receiver_account.balance,
                transfer_request.amount
            )
        )

        assert sender_from_db.balance == expected_sender_balance, (
            f"Ожидался баланс отправителя {expected_sender_balance} после transfer, "
            f"но в БД получен {sender_from_db.balance}"
        )

        assert receiver_from_db.balance == expected_receiver_balance, (
            f"Ожидался баланс получателя {expected_receiver_balance} после transfer, "
            f"но в БД получен {receiver_from_db.balance}"
        )

    def test_transfer_from_foreign_account(
            self,
            db_session: Session,
            sender_account,receiver_account,login_user_request,foreign_account_transfer_request: TransferRequest,api_manager: ApiManager
    ):
        error_response = api_manager.user_steps.transfer_account(
            login_user_request,
            foreign_account_transfer_request,
            response_specs=ResponseSpecs.request_not_found()
        )

        sender_from_db = Account.get_account_by_id(
            db_session,
            sender_account.id
        )
        receiver_from_db = Account.get_account_by_id(
            db_session,
            receiver_account.id
        )

        assert "not found" in error_response["error"], (
            "Ожидалась ошибка о том, что счёт отправителя не найден "
            "или не принадлежит авторизованному пользователю"
        )

        assert sender_from_db.balance == sender_account.balance, (
            "Баланс счёта текущего пользователя не должен измениться "
            "при попытке перевода с чужого счёта"
        )

        assert receiver_from_db.balance == receiver_account.balance, (
            "Баланс чужого счёта не должен измениться "
            "при попытке неавторизованного перевода"
        )