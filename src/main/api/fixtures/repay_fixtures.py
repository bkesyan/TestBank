import pytest

from src.main.api.generators.operation_data_generator import OperationDataGenerator
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.repay_request import RepayRequest


@pytest.fixture
def repay_deposit_request(credit_account):
    return DepositRequest(accountId=credit_account.id, amount=OperationDataGenerator.get_deposit_amount())

@pytest.fixture
def credit_account_with_repay_deposit(
        credit_account,
        credit_login_user_request,
        repay_deposit_request,
        api_manager
):
    api_manager.user_steps.deposit_account(
        credit_login_user_request,
        repay_deposit_request
    )

    return credit_account

@pytest.fixture
def full_repay_request(active_credit,credit_account_with_repay_deposit,credit_request):
    return RepayRequest(creditId=active_credit.creditId,accountId=credit_account_with_repay_deposit.id,amount=credit_request.amount)

@pytest.fixture
def repay_request_for_active_credit(active_credit,credit_account,credit_request):
    return RepayRequest(creditId=active_credit.creditId,accountId=credit_account.id,amount=credit_request.amount)

@pytest.fixture
def repay_request_insufficient_funds(active_credit,credit_account,credit_request):
    return RepayRequest(creditId=active_credit.creditId,accountId=credit_account.id,amount=OperationDataGenerator.get_repay_amount_exceeding_balance(credit_request.amount))

@pytest.fixture
def repay_request_exceeds_debt(active_credit,credit_account_with_repay_deposit,credit_request):
    return RepayRequest(creditId=active_credit.creditId,accountId=credit_account_with_repay_deposit.id,amount=OperationDataGenerator.get_repay_amount_exceeding_debt(credit_request.amount))

@pytest.fixture
def repay_request_less_than_debt(active_credit,credit_account_with_repay_deposit,credit_request):
    return RepayRequest(creditId=active_credit.creditId, accountId=credit_account_with_repay_deposit.id,
                        amount=OperationDataGenerator.get_repay_amount_less_than_debt(credit_request.amount))

@pytest.fixture
def repay_request_nonexistent_credit(
        credit_account_with_repay_deposit,
        credit_request
):
    return RepayRequest(
        creditId=OperationDataGenerator.get_nonexistent_credit_id(),
        accountId=credit_account_with_repay_deposit.id,
        amount=credit_request.amount
    )