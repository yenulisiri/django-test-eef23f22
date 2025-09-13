from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    """
    API endpoints for performing calculator operations.
    """

    def post(self, request):
        """
        Performs a calculation based on the data in the request.
        """
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({"error": "Missing parameters"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "Invalid number format"}, status=status.HTTP_400_BAD_REQUEST)

        result = None
        operator_symbol = ''

        try:
            if operation == 'add':
                result = num1 + num2
                operator_symbol = '+'
            elif operation == 'subtract':
                result = num1 - num2
                operator_symbol = '-'
            elif operation == 'multiply':
                result = num1 * num2
                operator_symbol = '*'
            elif operation == 'divide':
                if num2 == 0:
                    return Response({"error": "Division by zero"}, status=status.HTTP_400_BAD_REQUEST)
                result = num1 / num2
                operator_symbol = '/'
            else:
                return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

            calculation = Calculation(num1=num1, num2=num2, operation=operator_symbol, result=result)
            serializer = CalculationSerializer(calculation)
            calculation.save() # saves to the DB after creation

            return Response({"result": result, "calculation": serializer.data}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def get(self, request, pk=None):
        """
        Retrieves either all calculation records or a specific one if a primary key is provided.
        """
        if pk is None:
            calculations = Calculation.objects.all()
            serializer = CalculationSerializer(calculations, many=True)
            return Response(serializer.data)
        else:
            try:
                calculation = Calculation.objects.get(pk=pk)
                serializer = CalculationSerializer(calculation)
                return Response(serializer.data)
            except Calculation.DoesNotExist:
                return Response({"error": "Calculation not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, pk=None):
        """
        Deletes a calculation record by its primary key.
        """
        if pk is None:
            return Response({"error": "Must provide a Calculation ID to delete"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            calculation = Calculation.objects.get(pk=pk)
            calculation.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Calculation.DoesNotExist:
            return Response({"error": "Calculation not found"}, status=status.HTTP_404_NOT_FOUND)