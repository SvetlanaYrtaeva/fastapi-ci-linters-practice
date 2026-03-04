from typing import Optional
from wtforms import ValidationError
from flask_wtf import FlaskForm
from wtforms import Field


def number_length(min: int, max: int, message: Optional[str] = None):
    def _number_length(form: FlaskForm, field: Field):
        if field.data is None:
            return
        number_str = str(field.data)
        length = len(number_str)

        if not (min <= length <= max):
            custom_message = message or f'Длина должна быть от {min} до {max} цифр'
            raise ValidationError(custom_message)

    return _number_length


class NumberLength:
    def __init__(self, min: int, max: int, message: Optional[str] = None):
        self.min = min
        self.max = max
        self.message = message

    def __call__(self, form: FlaskForm, field: Field):
        if field.data is None:
            return
        number_str = str(field.data)
        length = len(number_str)

        if not (self.min <= length <= self.max):
            custom_message = self.message or f'Длина должна быть от {self.min} до {self.max} цифр'
            raise ValidationError(custom_message)


if __name__ == "__main__":
    print("Валидаторы созданы!")
