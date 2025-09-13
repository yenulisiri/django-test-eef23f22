from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='+',
            result=15.0
        )
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, '+')
        self.assertEqual(calculation.result, 15.0)

    def test_model_string_representation(self):
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='+',
            result=15.0
        )
        expected_string = "10.0 + 5.0 = 15.0"
        self.assertEqual(str(calculation), expected_string)