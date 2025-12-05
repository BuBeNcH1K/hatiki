import json
from datetime import datetime


def mask_card_number(number: str) -> str:

    digits = ''.join(c for c in number if c.isdigit())
    if len(digits) >= 10:
        first6 = digits[:6]
        last4 = digits[-4:]
        middle = '*' * (len(digits) - 10)
        masked = first6 + middle + last4

        formatted = ' '.join([masked[i:i + 4] for i in range(0, len(masked), 4)])
        return formatted
    return number


def mask_account_number(number: str) -> str:

    digits = ''.join(c for c in number if c.isdigit())
    if len(digits) >= 4:
        return '**' + digits[-4:]
    return number


def format_date(date_str: str) -> str:

    try:

        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%d.%m.%Y')
    except ValueError:
        return date_str


def get_from_to(operation: dict) -> tuple[str, str]:

    from_field = operation.get('from', '')
    to_field = operation.get('to', '')

    if from_field:
        if from_field.startswith('Visa') or from_field.startswith('MasterCard'):
            from_masked = mask_card_number(from_field)
        else:
            from_masked = mask_account_number(from_field)
    else:
        from_masked = ''

    to_masked = mask_account_number(to_field)
    return from_masked, to_masked


def format_operation(operation: dict) -> str:

    date = format_date(operation['date'])
    description = operation['description']
    from_str, to_str = get_from_to(operation)

    amount = operation['operationAmount']
    sum_val = str(amount['amount'])
    currency = amount['currency']['name']

    result = f"{date} {description}\n"
    if from_str:
        result += f"{from_str} -> {to_str}\n"
    else:
        result += f"{to_str}\n"
    result += f"{sum_val} {currency}\n"

    return result


def main():

    try:
        with open('operations.json', 'r', encoding='utf-8') as f:
            operations = json.load(f)

        executed = [op for op in operations if op.get('state') == 'EXECUTED']
        executed.sort(key=lambda x: x['date'], reverse=True)


        last_5 = executed[:5]


        for op in last_5:
            print(format_operation(op))
            print()

    except FileNotFoundError:
        print("Файл operations.json не найден")
    except json.JSONDecodeError:
        print("Ошибка чтения JSON файла")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == '__main__':
    main()