import pytest

from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.generators.operation_data_generator import OperationDataGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest


@pytest.fixture
def sender_account(create_user_request, api_manager):
    return api_manager.user_steps.create_account(create_user_request)


@pytest.fixture
def receiver_account(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return api_manager.user_steps.create_account(user_request)

@pytest.fixture
def deposit_request(sender_account):
    return DepositRequest(
        accountId=sender_account.id,
        amount=OperationDataGenerator.get_deposit_amount()
    )


@pytest.fixture
def invalid_deposit_request(sender_account, request):
    return DepositRequest(
        accountId=sender_account.id,
        amount=request.param
    )
@pytest.fixture
def deposit_request_with_amount(sender_account, request):
    return DepositRequest(
        accountId=sender_account.id,
        amount=request.param
    )

@pytest.fixture
def overflow_deposit_request():
    return DepositRequest(
        accountId=OperationDataGenerator.get_overflow_account_id(),
        amount=OperationDataGenerator.get_deposit_amount()
    )


@pytest.fixture
def nonexistent_account_deposit_request():
    return DepositRequest(
        accountId=OperationDataGenerator.get_nonexistent_account_id(),
        amount=OperationDataGenerator.get_deposit_amount()
    )