from datetime import datetime

from django.urls import reverse
from parameterized import parameterized
from rest_framework import serializers, status
from rest_framework.test import APITestCase

from employees.models import Employee

from .models import Contact, NetworkElement, Product


class NetworkElementTestCase(APITestCase):
    """Тест кейс для проверки CRUD представлений модели 'NetworkElement'"""

    def setUp(self) -> None:
        """Инициализация тестовых данных"""

        self.employee = Employee.objects.create(
            email="testemployee@example.com",
            password="testpass123",
            first_name="Test",
            last_name="Employee",
            is_active=True,
        )

        self.superuser = Employee.objects.create(
            email="testsuperuser@example.com",
            password="testpass123",
            first_name="Super",
            last_name="User",
            is_staff=True,
            is_superuser=True,
            is_active=True,
        )

        self.contact_1 = Contact.objects.create(
            name="Element_1",
            email="element_1@example.com",
            country="Belarus",
            city="Minsk",
            street="Main street",
            house_number="1",
        )

        self.contact_2 = Contact.objects.create(
            name="Element_2",
            email="element_2@example.com",
            country="Russia",
            city="Moscow",
            street="Krasnaya street",
            house_number="7",
        )

        self.contact_3 = Contact.objects.create(
            name="Element_3",
            email="element_3@example.com",
            country="Georgia",
            city="Tbilisi",
            street="Unknown street",
            house_number="1",
        )

        self.product = Product.objects.create(
            name="Electrical product", model="EP 1", release_date=datetime(2025, 9, 1, 1, 0, 0)
        )

        self.network_element_1 = NetworkElement.objects.create(
            name="Test factory",
            element_type="factory",
            contacts=self.contact_1,
        )
        self.network_element_1.products.set([self.product])

        self.network_element_2 = NetworkElement.objects.create(
            name="Test retail",
            element_type="retail",
            contacts=self.contact_2,
            supplier=self.network_element_1,
            debt=100000.00,
        )
        self.network_element_2.products.set([self.product])

        self.client.force_authenticate(user=self.employee)
        self.client.force_authenticate(user=self.superuser)

    def test_network_element_retrieve(self) -> None:
        """Тест получения деталей элемента сети"""

        url = reverse("network:network-detail", kwargs={"pk": self.network_element_1.pk})
        self.client.force_authenticate(user=self.employee)
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(data.get("id"), self.network_element_1.pk)
        self.assertEqual(data.get("name"), self.network_element_1.name)
        self.assertEqual(data.get("contacts_info")["email"], self.contact_1.email)
        self.assertEqual(data["products_info"][0]["name"], self.product.name)
        self.assertEqual(data["products_info"][0]["model"], self.product.model)
        self.assertEqual(data.get("element_type"), "factory")
        self.assertIsNone(data.get("supplier"))
        self.assertIsNone(data.get("debt"))

    def test_network_element_create(self) -> None:
        """Тест создания элемента сети"""

        self.client.force_authenticate(user=self.employee)

        url = reverse("network:network-list")

        network_element_3 = {
            "name": "Test entrepreneur",
            "element_type": "entrepreneur",
            "contacts": "Element_3",
            "supplier": "Test retail",
            "products": ["EP 1"],
            "debt": 50000.00,
        }

        response = self.client.post(url, network_element_3, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(NetworkElement.objects.filter(name="Test entrepreneur").exists())
        self.assertEqual(response.data["contacts_info"]["email"], "element_3@example.com")
        self.assertEqual(response.data["products_info"][0]["name"], "Electrical product")
        self.assertEqual(response.data["products_info"][0]["model"], "EP 1")
        self.assertEqual(response.data["element_type"], "entrepreneur")
        self.assertIn(response.data["supplier_info"], "Поставщик: retail 'Test retail'")

    def test_network_element_update(self) -> None:
        """Тест обновления деталей элемента сети"""

        self.client.force_authenticate(user=self.employee)

        url = reverse("network:network-detail", args=(self.network_element_1.pk,))

        data = {
            "name": "Test network element factory",
        }
        response = self.client.patch(url, data, format="json")
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(data.get("name"), "Test network element factory")

    def test_network_element_list(self) -> None:
        """Тест списка элементов сети"""

        self.client.force_authenticate(user=self.employee)

        url = reverse("network:network-list")

        response = self.client.get(url)
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(NetworkElement.objects.all().count(), 2)
        self.assertEqual(len(data), 2)

        network_data_1 = data[0]
        self.assertEqual(network_data_1["id"], self.network_element_2.pk)
        self.assertEqual(network_data_1["name"], self.network_element_2.name)
        self.assertEqual(network_data_1["element_type"], "retail")
        self.assertEqual(network_data_1["supplier_info"], "Поставщик: factory 'Test factory'")
        self.assertEqual(network_data_1["debt"], "100000.00")
        self.assertEqual(network_data_1["level"], 1)

        network_data_2 = data[1]
        self.assertEqual(network_data_2["id"], self.network_element_1.pk)
        self.assertEqual(network_data_2["name"], self.network_element_1.name)
        self.assertEqual(network_data_2["element_type"], "factory")
        self.assertIsNone(network_data_2.get("supplier_info"))
        self.assertIsNone(network_data_2.get("debt"))
        self.assertEqual(network_data_2["level"], 0)

    def test_network_element_delete(self) -> None:
        """Тест удаления элемента сети"""

        self.client.force_authenticate(user=self.employee)

        url = reverse("network:network-detail", args=(self.network_element_2.pk,))

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        with self.assertRaises(NetworkElement.DoesNotExist):
            NetworkElement.objects.get(pk=self.network_element_2.pk)

    @parameterized.expand(
        [
            ("", {"contacts": ["Поле не может быть пустым!"]}),
            (
                "Unknown contact",
                {"contacts": ["Несуществующий контакт 'Unknown contact' - введите наименование контакта!"]},
            ),
        ]
    )
    def test_network_element_create_invalid_contacts(self, invalid_value, expected_error) -> None:
        """Тест создания элемента сети с невалидным полем 'contacts'"""

        self.client.force_authenticate(user=self.employee)
        url = reverse("network:network-list")

        invalid_data = {
            "name": "Test invalid factory",
            "element_type": "factory",
            "contacts": invalid_value,
            "products": ["EP 1"],
        }
        response = self.client.post(url, invalid_data)
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("contacts", data)
        self.assertEqual(response.data["contacts"][0], expected_error["contacts"][0])

    @parameterized.expand(
        [
            (None, ["Поле не может быть пустым!"]),
            (int(1), ['Ожидался list со значениями, но был получен "int".']),
            (["Unknown model"], ["Несуществующая модель 'Unknown model' - введите модель продукта!"]),
        ]
    )
    def test_network_element_create_invalid_products(self, invalid_value, expected_errors) -> None:
        """Тест создания элемента сети с невалидным полем 'products'"""

        self.client.force_authenticate(user=self.employee)
        url = reverse("network:network-list")

        invalid_data = {
            "name": "Test invalid factory",
            "element_type": "factory",
            "contacts": "Element_1",
            "products": invalid_value,
        }
        response = self.client.post(url, invalid_data, format="json")
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("products", data)

        self.assertEqual(data["products"], expected_errors)

    @parameterized.expand(
        [
            (None, "Данное поле не может иметь значение null!"),
            ("Unknown supplier", "Несуществующий поставщик 'Unknown supplier' - введите наименование поставщика!"),
        ]
    )
    def test_network_element_create_invalid_supplier(self, invalid_value, expected_errors) -> None:
        """Тест создания элемента сети с невалидным полем 'products'"""

        self.client.force_authenticate(user=self.employee)
        url = reverse("network:network-list")

        invalid_data = {
            "name": "Test invalid retail",
            "element_type": "retail",
            "contacts": "Element_2",
            "products": ["EP 1"],
            "supplier": invalid_value,
            "debt": 100.00,
        }
        response = self.client.post(url, invalid_data, format="json")
        data = response.json()

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("supplier", data)

        self.assertEqual(data["supplier"][0], expected_errors)

    def test_supplier_cannot_be_same_as_element(self):
        """Тест, проверяющий, что поставщик не может совпадать с элементом"""

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Test retail",
            "element_type": "retail",
            "contacts": "Element_2",
            "supplier": "Test retail",
            "products": ["EP 1"],
        }

        response = self.client.post(reverse("network:network-list"), data, format="json")
        error = response.json()["non_field_errors"][0]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("Поставщик не должен совпадать с элементом сети!", error)

    def test_cannot_be_same_supplier_and_network_element(self):
        """Тест на уникальность сочетания имени элемента сети и имени поставщика"""

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Test retail",
            "element_type": "retail",
            "contacts": "Element_2",
            "supplier": "Test factory",
            "products": ["EP 1"],
        }

        response = self.client.post(reverse("network:network-list"), data, format="json")
        error = response.json()["non_field_errors"][0]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("Элемент с такими названием и поставщиком уже существует!", error)

    def test_required_field_supplier_for_retail_and_entrepreneur(self):
        """Тест на обязательность поля 'supplier' для элементов типов 'retail' и 'entrepreneur'"""

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Test retail 2",
            "element_type": "retail",
            "contacts": "Element_2",
            "products": ["EP 1"],
        }

        response = self.client.post(reverse("network:network-list"), data, format="json")
        error = response.json()["non_field_errors"][0]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("'supplier': Данное поле обязательно для заполнения для ИП и розничной сети!", error)

    def test_factory_cannot_have_supplier(self):
        """Тест, что поле 'supplier' не должно заполняться для элементов 'factory'"""

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Test factory 2",
            "element_type": "factory",
            "contacts": "Element_1",
            "supplier": "Test retail",
            "products": ["EP 1"],
        }

        response = self.client.post(reverse("network:network-list"), data, format="json")
        error = response.json()["non_field_errors"][0]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("'supplier': Данное поле для завода не заполняется!", error)

    def test_factory_cannot_have_debt(self):
        """Тест, что поле 'debt' не должно заполняться для элементов 'factory'"""

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Test factory 2",
            "element_type": "factory",
            "contacts": "Element_1",
            "products": ["EP 1"],
            "debt": 100000.00,
        }

        response = self.client.post(reverse("network:network-list"), data, format="json")
        error = response.json()["debt"][0]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("Данное поле для завода не заполняется!", error)

    def test_required_field_debt_for_retail_and_entrepreneur(self):
        """Тест, что поле 'debt' обязательно для элементов 'retail' и 'entrepreneur'"""

        self.client.force_authenticate(user=self.employee)

        data = {
            "name": "Test retail 2",
            "element_type": "retail",
            "contacts": "Element_2",
            "products": ["EP 1"],
            "supplier": "Test factory",
        }

        response = self.client.post(reverse("network:network-list"), data, format="json")
        error = response.json()["debt"][0]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("Для ИП и розничной сети данное поле обязательно для заполнения!", error)

    def test_network_element_update_invalid(self) -> None:
        """Тест на запрет обновления поля 'debt' через API"""

        self.client.force_authenticate(user=self.employee)

        url = reverse("network:network-detail", args=(self.network_element_1.pk,))

        data = {
            "debt": 15000.00,
        }
        response = self.client.patch(url, data, format="json")
        error = response.json()["debt"]

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertIn("Обновление задолженности запрещено через API!", error)

    def test_country_filter(self) -> None:
        """Тест фильтрации объектов по стране"""

        self.client.force_authenticate(user=self.employee)

        # Тест 1: Фильтрация по России
        url = reverse("network:network-list") + "?contacts__country=Russia"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        # Должны получить только российские элементы
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "Test retail")
        self.assertEqual(data[0]["country"], "Russia")

        # Тест 2: Фильтрация по Беларуси
        url = reverse("network:network-list") + "?contacts__country=Belarus"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "Test factory")
        self.assertEqual(data[0]["country"], "Belarus")

        # Тест 3: Фильтрация по несуществующей стране
        url = reverse("network:network-list") + "?contacts__country=Unknown"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(len(data), 0)

        # Тест 4: Частичное совпадение (через SearchFilter)
        url = reverse("network:network-list") + "?search=Russ"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(len(data), 1)

    def test_active_employee_permission(self) -> None:
        """Тест, что только активные сотрудники имеют доступ к API"""

        inactive_employee = Employee.objects.create(
            email="inactive@example.com",
            password="testpass123",
            first_name="Inactive",
            last_name="Employee",
            is_active=False,
        )

        active_employee = self.employee

        superuser = self.superuser

        url = reverse("network:network-list")

        # Тест 1: Неактивный сотрудник - ДОСТУП ЗАПРЕЩЕН
        self.client.force_authenticate(user=inactive_employee)
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Тест 2: Активный сотрудник - ДОСТУП РАЗРЕШЕН
        self.client.force_authenticate(user=active_employee)
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Тест 3: Суперпользователь - ДОСТУП РАЗРЕШЕН
        self.client.force_authenticate(user=superuser)
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Тест 4: Неаутентифицированный пользователь - ДОСТУП ЗАПРЕЩЕН
        self.client.logout()
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_active_employee_permission_for_different_methods(self) -> None:
        """Тест прав доступа для разных HTTP методов"""

        inactive_employee = Employee.objects.create(
            email="inactive@example.com",
            password="testpass123",
            first_name="Inactive",
            last_name="Employee",
            is_active=False,
        )

        active_employee = self.employee

        element = NetworkElement.objects.create(
            name="Test Element",
            element_type="retail",
            contacts=self.contact_1,
            supplier=self.network_element_1,
            debt=0.00,
        )

        url_detail = reverse("network:network-detail", kwargs={"pk": element.pk})
        url_list = reverse("network:network-list")

        test_data = {"name": "New Element", "element_type": "retail", "contacts": "Element_1", "products": ["EP 1"]}

        self.client.force_authenticate(user=inactive_employee)

        methods = [
            ("GET", url_list, None),  # список
            ("GET", url_detail, None),  # детали
            ("POST", url_list, test_data),  # создание
            ("PUT", url_detail, test_data),  # обновление
            ("PATCH", url_detail, {"name": "Updated"}),  # частичное обновление
            ("DELETE", url_detail, None),  # удаление
        ]

        for method, url, data in methods:
            if method == "GET":
                current_response = self.client.get(url)
            elif method == "POST":
                current_response = self.client.post(url, data, format="json")
            elif method == "PUT":
                current_response = self.client.put(url, data, format="json")
            elif method == "PATCH":
                current_response = self.client.patch(url, data, format="json")
            elif method == "DELETE":
                current_response = self.client.delete(url)

            self.assertEqual(
                current_response.status_code,
                status.HTTP_403_FORBIDDEN,
                f"Method {method} should be forbidden for inactive employee",
            )

        self.client.force_authenticate(user=active_employee)

        for method, url, data in methods:
            if method == "GET":
                response = self.client.get(url)
                expected_status = status.HTTP_200_OK
            elif method == "POST":
                response = self.client.post(url, data, format="json")
                expected_status = status.HTTP_201_CREATED
            elif method == "PUT":
                response = self.client.put(url, data, format="json")
                expected_status = status.HTTP_200_OK
            elif method == "PATCH":
                response = self.client.patch(url, data, format="json")
                expected_status = status.HTTP_200_OK
            elif method == "DELETE":
                response = self.client.delete(url)
                expected_status = status.HTTP_204_NO_CONTENT
            else:
                expected_status = None

            if expected_status is not None:
                self.assertIn(
                    response.status_code,
                    [expected_status, status.HTTP_400_BAD_REQUEST],
                    f"Method {method} should be allowed for active employee. Got: {response.status_code}",
                )
