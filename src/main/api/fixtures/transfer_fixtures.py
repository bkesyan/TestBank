import pytest

from src.main.api.generators.operation_data_generator import OperationDataGenerator
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest

@pytest.fixture
def transfer_amount():
    return OperationDataGenerator.get_transfer_amount()


@pytest.fixture
def sender_account_with_deposit(
        sender_account,
        login_user_request,
        transfer_amount,
        api_manager
):
    deposit_request = DepositRequest(
        accountId=sender_account.id,
        amount=transfer_amount
    )

    api_manager.user_steps.deposit_account(
        login_user_request,
        deposit_request
    )

    return sender_account


@pytest.fixture
def transfer_request(
        sender_account_with_deposit,
        receiver_account,
        transfer_amount
):
    return TransferRequest(
        fromAccountId=sender_account_with_deposit.id,
        toAccountId=receiver_account.id,
        amount=transfer_amount
    )


@pytest.fixture
def foreign_account_transfer_request(
        sender_account,
        receiver_account,
        transfer_amount
):
    return TransferRequest(
        fromAccountId=receiver_account.id,
        toAccountId=sender_account.id,
        amount=transfer_amount
    )