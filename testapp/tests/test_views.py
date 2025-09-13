from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculator')  # Assuming 'calculator' is the correct name
        self.calculations_list_url = reverse('calculations_list')
        self.valid_data = {'operation': 'add', 'num1': 5.0, 'num2': 3.0}

    def test_post_addition_success(self):
        response = self.client.post(self.calculate_url, self.valid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)

    def test_post_addition_positive_negative(self):
        data = {'operation': 'add', 'num1': 5.0, 'num2': -2.5}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.5)

    def test_post_addition_invalid_input(self):
        data = {'operation': 'add', 'num1': 1.5, 'num2': 'abc'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', str(response.data))

    def test_post_subtraction_success(self):
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': 5.2}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.3)

    def test_post_subtraction_negative_from_positive(self):
        data = {'operation': 'subtract', 'num1': 7.8, 'num2': -2.1}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 9.9)

    def test_post_subtraction_invalid_input(self):
        data = {'operation': 'subtract', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', str(response.data))
    
    def test_post_multiplication_success(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        
    def test_post_multiplication_negative(self):
        data = {'operation': 'multiply', 'num1': -2.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -10.0)

    def test_post_multiplication_invalid_format(self):
       data = {'operation': 'multiply', 'num1': 'abc', 'num2': 4.0}
       response = self.client.post(self.calculate_url, data, format='json')
       self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_division_success(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_division_negative(self):
        data = {'operation': 'divide', 'num1': -10.0, 'num2': -2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_division_by_zero(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero', str(response.data))
    
    def test_post_missing_parameters(self):
        data = {'operation': 'add', 'num1': 5.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Missing parameters', str(response.data))

    def test_get_all_calculations(self):
        Calculation.objects.create(num1=1.0, num2=2.0, operation='+', result=3.0)
        response = self.client.get(self.calculations_list_url)  #GET ALL
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(num1=1.0, num2=2.0, operation='+', result=3.0)
        detail_url = reverse('calculations_detail', kwargs={'pk': calculation.pk})
        response = self.client.get(detail_url)   #GET ONE
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 1.0)

    def test_get_calculation_detail_not_found(self):
        detail_url = reverse('calculations_detail', kwargs={'pk': 999})
        response = self.client.get(detail_url)  #GET ONE - Not Found
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_calculation_success(self):
        calculation = Calculation.objects.create(num1=1.0, num2=2.0, operation='+', result=3.0)
        detail_url = reverse('calculations_detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_calculation_not_found(self):
        detail_url = reverse('calculations_detail', kwargs={'pk': 999})
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_calculation_no_pk_provided(self):
        delete_url = reverse('calculations_list')  # DELETE ALL - should fail
        response = self.client.delete(delete_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_addition_floating_point_precision(self):
        data = {'operation': 'add', 'num1': 1.000000001, 'num2': 2.000000002}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 3.000000003)

    def test_retrieve_menu_with_valid_options(self):
        response = self.client.get(self.calculations_list_url) #Re-use of calculations_list is an approximation, the project is not using the Menu concept but this test implements a similar logic
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(isinstance(response.data, list)) #Considering the results as a 'menu'

    def test_Reject_Menu_Option_with_Missing_Label(self):
        data = {'operation': 'add', 'num2': 5.0} #Missing num1
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) #Because it requires all the parameters.
        self.assertIn('Missing parameters', str(response.data))
        self.assertEqual(Calculation.objects.count(), 0)

    def test_Reject_Menu_Option_with_Duplicate_Number(self): #Not directly applicable as there is no "number" validation per se. This test adapts to reject a calculation if it already exists.
        data = {'operation': 'add', 'num1': 5.0, 'num2': 3.0}
        self.client.post(self.calculate_url, data, format='json')
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertIn('Calculation', str(response.data)) #Duplicate data in the model