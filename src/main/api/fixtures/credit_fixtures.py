import pytest

from src.main.api.generators.operation_data_generator import OperationDataGenerator
from src.main.api.models.credit_request import CreditRequest


@pytest.fixture
def credit_account(credit_user_request, api_manager):
    return api_manager.user_steps.create_account(credit_user_request)

@pytest.fixture
def credit_amount():
    return OperationDataGenerator.get_credit_amount()

@pytest.fixture
def credit_term_months():
    return OperationDataGenerator.get_credit_term_months()

@pytest.fixture
def credit_request(credit_account, credit_amount, credit_term_months):
    return CreditRequest(
        accountId=credit_account.id,
        amount=credit_amount,
        termMonths=credit_term_months
    )
@pytest.fixture
def active_credit(
        credit_login_user_request,
        credit_request,
        api_manager
):
    return api_manager.user_steps.request_credit(
        credit_login_user_request,
        credit_request
    )
@pytest.fixture
def second_credit_account(credit_user_request, api_manager):
    return api_manager.user_steps.create_account(credit_user_request)


@pytest.fixture
def second_credit_request(
        second_credit_account,
        credit_amount,
        credit_term_months
):
    return CreditRequest(
        accountId=second_credit_account.id,
        amount=credit_amount,
        termMonths=credit_term_months
    )
