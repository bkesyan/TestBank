
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs
from sqlalchemy.orm import Session



class TestTransfer:
    def test_transfer_valid(self, db_session: Session, sender_account, receiver_account,
                            create_user_request: CreateUserRequest, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )
        deposit_request = DepositRequest(
            accountId=sender_account.id,
            amount=5000
        )
        api_manager.user_steps.deposit_account(login_user_request, deposit_request)

        transfer_req = TransferRequest(
            fromAccountId=sender_account.id,
            toAccountId=receiver_account.id,
            amount=5000
        )
        api_manager.user_steps.transfer_account(login_user_request, transfer_req)

        sender_from_db = Account.get_account_by_id(db_session, sender_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, receiver_account.id)

        assert sender_from_db.balance == (
                sender_account.balance
                + deposit_request.amount
                - transfer_req.amount
        )
        assert receiver_from_db.balance == (
                receiver_account.balance
                + transfer_req.amount
        )

    def test_transfer_from_foreign_account(self, db_session: Session, sender_account, receiver_account,
                                           create_user_request: CreateUserRequest, api_manager: ApiManager):
        login_user_request = LoginUserRequest(
            username=create_user_request.username,
            password=create_user_request.password
        )
        transfer_req = TransferRequest(
            fromAccountId=receiver_account.id,
            toAccountId=sender_account.id,
            amount=5000
        )
        error_response = api_manager.user_steps.transfer_account(
            login_user_request,
            transfer_req,
            response_specs=ResponseSpecs.request_not_found()
        )

        assert "not found" in error_response["error"]

        sender_from_db = Account.get_account_by_id(db_session, sender_account.id)
        receiver_from_db = Account.get_account_by_id(db_session, receiver_account.id)

        assert sender_from_db.balance == sender_account.balance
        assert receiver_from_db.balance == receiver_account.balance