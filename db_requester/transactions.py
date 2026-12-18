import allure
from sqlalchemy import select
from db_models.account import AccountTransactionTemplate as Account


def transfer_money(session, sender, recipient, amount, *, after_debit=None):
    if sender == recipient or amount <= 0:
        raise ValueError("Нужны разные счета и положительная сумма")
    try:
        with allure.step("Заблокировать оба учебных счёта в одинаковом порядке"):
            accounts = session.scalars(
                select(Account)
                .where(Account.user.in_([sender, recipient]))
                .order_by(Account.user)
                .with_for_update()
            ).all()
            by_name = {account.user: account for account in accounts}
            if len(by_name) != 2:
                raise ValueError("Счёт не найден")
        with allure.step("Проверить достаточность средств"):
            if by_name[sender].balance < amount:
                raise ValueError("Недостаточно средств на счете")
        with allure.step("Списать и зачислить средства атомарно"):
            by_name[sender].balance -= amount
            session.flush()
            if after_debit is not None:
                after_debit()
            by_name[recipient].balance += amount
            session.commit()
    except Exception:
        with allure.step("Откатить все изменения транзакции"):
            session.rollback()
        raise
