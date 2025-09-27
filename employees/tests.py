from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from drf_yasg.inspectors import view

from employees.models import Employee
from employees.serializers import EmployeeProfileSerializer


class EmployeeTestCase(APITestCase):
    """Тест кейс для проверки CRUD представлений модели 'Employee'"""

    def setUp(self) -> None:
        """Инициализация тестовых данных"""

        self.employee = Employee.objects.create(
            email="testemployee@example.com",
            password="123qwe",
            first_name="Test Employee",
            is_active=True,
        )

        self.client.force_authenticate(user=self.employee)

    def test_employee_retrieve(self) -> None:
        """Тест получения деталей информации о сотруднике"""

        url = reverse("employees:employee-detail", kwargs={"pk": self.employee.pk})
        response = self.client.get(url)
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data.get("email"), self.employee.email)
        self.assertEqual(data.get("first_name"), self.employee.first_name)
        self.assertEqual(True, self.employee.is_active)
        self.assertEqual(True, self.employee.is_authenticated)
        self.assertEqual(False, self.employee.is_superuser)

    def test_employee_create(self) -> None:
        """Тест создания нового пользователя"""

        url = reverse("employees:employee-list")
        data = {
            "email": "newtestemployee@example.com",
            "password": "123qqq",
            "first_name": "Simple Employee",
        }
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(data.get("first_name"), "Simple Employee")
        self.assertEqual(data.get("email"), "newtestemployee@example.com")
        self.assertEqual(Employee.objects.all().count(), 2)

    def test_employee_update(self) -> None:
        """Тест обновления деталей привычки"""

        url = reverse("employees:employee-detail", kwargs={"pk": self.employee.pk})
        data = {
            "first_name": "First Test Employee",
        }
        self.client.force_authenticate(user=self.employee)

        response = self.client.patch(url, data, format="json")
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employee.refresh_from_db()

        if hasattr(view, "get_serializer_class"):
            serializer_class = view.get_serializer_class()
            self.assertEqual(serializer_class.__name__, "EmployeeProfileSerializer")
            self.assertEqual(data.get("first_name"), "First Test Employee")
            self.assertEqual(data.get("id"), self.employee.pk)


    def test_employee_delete(self) -> None:
        """Тест удаления пользователя"""

        superuser = Employee.objects.create(
            email="newsuperuser@example.com", password="123www", is_superuser=True, is_staff=True
        )
        self.client.force_authenticate(user=superuser)
        employee_to_delete = Employee.objects.create(email="todelete@example.com", first_name="Employee to delete")

        url = reverse("employees:employee-detail", kwargs={"pk": employee_to_delete.pk})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        with self.assertRaises(Employee.DoesNotExist):
            Employee.objects.get(pk=employee_to_delete.pk)

        self.assertEqual(Employee.objects.all().count(), 2)
